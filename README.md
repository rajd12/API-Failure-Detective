# API Failure Detective
**Live demo:** https://api-failure-detective-eapnsuk3sykotmn4jwusxm.streamlit.app/

Finds order, payment and courier faults in a simulated online shop, and fixes them after a person approves.

## What it catches
- Duplicate payment alerts
- Renamed API fields
- Lost orders
- Missing shipments

## Built with
Python, SQLite, Streamlit, pytest

## Run the API locally
    python -m uvicorn api:app --reload
    python send_events.py

## Limits
Traffic is simulated by a script. The live demo shows sample data only.
