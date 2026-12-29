"""Simulated shop + fault detector + safe, approved replay."""
import json, sqlite3

SAMPLE = [  # (source, payload)
    ("order",    {"order_id": "A1", "amount": 500}),
    ("payment",  {"payment_id": "P1", "order_id": "A1", "amount": 500}),
    ("courier",  {"order_id": "A1"}),
    ("order",    {"order_id": "A2", "amount": 900}),
    ("payment",  {"payment_id": "P2", "order_id": "A2", "amount": 900}),
    ("payment",  {"payment_id": "P2", "order_id": "A2", "amount": 900}),  # duplicate alert
    ("courier",  {"order_id": "A2"}),
    ("order",    {"order_id": "A3", "amount": 300}),
    ("payment",  {"payment_id": "P3", "order_id": "A3", "amount": 300}),  # never shipped
    ("payment",  {"payment_id": "P4", "order_id": "A4", "amount": 700}),  # order lost
    ("order",    {"order_id": "A5", "amount": 200}),
    ("payment",  {"payment_id": "P5", "orderId": "A5", "amount": 200}),   # renamed field
    ("courier",  {"order_id": "A5"}),
]
ALIASES = {"orderId": "order_id"}

def connect(path="shop.db"):
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, source TEXT, payload TEXT, ignored INT DEFAULT 0)")
    db.execute("CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, action TEXT, at TEXT DEFAULT CURRENT_TIMESTAMP)")
    return db

def reset(db):
    db.execute("DELETE FROM events"); db.execute("DELETE FROM audit")
    db.executemany("INSERT INTO events(source,payload) VALUES(?,?)",
                   [(s, json.dumps(p)) for s, p in SAMPLE])
    db.commit()

def detect(db):
    faults, orders, paid, shipped, seen = [], set(), {}, set(), set()
    for eid, source, raw in db.execute("SELECT id,source,payload FROM events WHERE ignored=0 ORDER BY id").fetchall():
        p = json.loads(raw)
        old = next((k for k in ALIASES if k in p), None)
        if old:
            faults.append(dict(type="Renamed field", order=p[old], event=eid,
                cause=f"'{source}' sent '{old}' instead of '{ALIASES[old]}'", fix="Map the field name"))
        oid = p.get("order_id") or p.get(old)
        if source == "order":
            orders.add(oid)
        elif source == "courier":
            shipped.add(oid)
        elif p["payment_id"] in seen:
            faults.append(dict(type="Duplicate payment alert", order=oid, event=eid,
                cause=f"Payment {p['payment_id']} arrived twice", fix="Ignore the repeat"))
        else:
            seen.add(p["payment_id"]); paid[oid] = p["amount"]
    for oid, amount in paid.items():
        if oid not in orders:
            faults.append(dict(type="Lost order", order=oid, amount=amount,
                cause="Payment received but no order record", fix="Recreate the order"))
        elif oid not in shipped:
            faults.append(dict(type="Missing shipment", order=oid,
                cause="Paid order never reached the courier", fix="Send to courier"))
    return faults

def apply_fix(db, f):
    if f not in detect(db):      # already fixed: a second click does nothing
        return False
    add = lambda s, p: db.execute("INSERT INTO events(source,payload) VALUES(?,?)", (s, json.dumps(p)))
    if f["type"] == "Duplicate payment alert":
        db.execute("UPDATE events SET ignored=1 WHERE id=?", (f["event"],))
    elif f["type"] == "Renamed field":
        p = json.loads(db.execute("SELECT payload FROM events WHERE id=?", (f["event"],)).fetchone()[0])
        p = {ALIASES.get(k, k): v for k, v in p.items()}
        db.execute("UPDATE events SET payload=? WHERE id=?", (json.dumps(p), f["event"]))
    elif f["type"] == "Lost order":
        add("order", {"order_id": f["order"], "amount": f["amount"]})
    else:
        add("courier", {"order_id": f["order"]})
    db.execute("INSERT INTO audit(action) VALUES(?)", (f"{f['type']} on {f['order']}: {f['fix']}",))
    db.commit()
    return True
