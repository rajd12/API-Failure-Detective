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

## Run locally
    pip install -r requirements.txt
    streamlit run app.py

## Limits
Uses simulated data. Real API endpoints are the next step.
