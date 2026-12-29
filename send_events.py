"""Sends 20 orders to the API, breaking some of them at random."""
import json, random, urllib.request
import core

URL = "http://127.0.0.1:8000/events/"

def send(source, data):
    req = urllib.request.Request(URL + source, json.dumps(data).encode(),
                                 {"Content-Type": "application/json"})
    urllib.request.urlopen(req).close()

db = core.connect()                     # start clean
db.execute("DELETE FROM events"); db.execute("DELETE FROM audit"); db.commit()

for n in range(1, 21):
    oid, amount = f"B{n}", random.randint(100, 2000)
    fault = random.choice([None, None, "duplicate", "lost_order", "no_courier", "renamed"])
    payment = {"payment_id": f"P{n}", "order_id": oid, "amount": amount}
    if fault == "renamed":
        payment["orderId"] = payment.pop("order_id")
    if fault != "lost_order":
        send("order", {"order_id": oid, "amount": amount})
    send("payment", payment)
    if fault == "duplicate":
        send("payment", payment)
    if fault not in ("no_courier", "lost_order"):
        send("courier", {"order_id": oid})
    print(oid, fault or "ok")
