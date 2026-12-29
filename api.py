"""Receives order, payment and courier events over HTTP."""
import json
from typing import Literal
from fastapi import FastAPI, HTTPException
import core

app = FastAPI(title="API Failure Detective")

@app.post("/events/{source}", status_code=201)
def receive(source: Literal["order", "payment", "courier"], payload: dict):
    need = {"order": ["amount"], "payment": ["payment_id", "amount"], "courier": []}[source]
    missing = [k for k in need if k not in payload]
    if not (payload.get("order_id") or payload.get("orderId")):
        missing.append("order_id")
    if missing:
        raise HTTPException(422, f"Missing: {', '.join(missing)}")
    db = core.connect()
    db.execute("INSERT INTO events(source,payload) VALUES(?,?)", (source, json.dumps(payload)))
    db.commit(); db.close()
    return {"saved": True}

@app.get("/faults")
def faults():
    db = core.connect()
    found = core.detect(db)
    db.close()
    return found

from fastapi.responses import RedirectResponse

@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse("/docs")
