import streamlit as st
import core

db = core.connect()
if not db.execute("SELECT 1 FROM events LIMIT 1").fetchone():
    core.reset(db)

st.title("API Failure Detective")
if st.button("Reset demo data"):
    core.reset(db)

faults = core.detect(db)
st.metric("Open faults", len(faults))
for i, f in enumerate(faults):
    with st.container(border=True):
        st.subheader(f"{f['type']} – order {f['order']}")
        st.write(f"**Cause:** {f['cause']}")
        if st.button(f"Approve: {f['fix']}", key=f"{i}-{f['type']}-{f['order']}"):
            core.apply_fix(db, f)
            st.rerun()

st.subheader("Audit log")
st.table([{"action": a, "time (UTC)": t} for a, t in db.execute("SELECT action,at FROM audit")])
