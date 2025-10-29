import json
import streamlit as st

# Ensure project root is on sys.path for 'app' imports
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.llm.llm_client import parse_intent, synthesize_answer
from app.engine.query_planner import plan_from_intent
from app.engine.pandas_executor import execute_plan
from app.db.init_db import initialize_database


st.set_page_config(page_title="Samarth (Local)")
st.title("Samarth – Agri-Climate Q&A (Local SQLite)")

with st.sidebar:
    st.caption("Run order: Init DB → Ingest → Normalize → Ask")
    if st.button("Initialize DB"):
        initialize_database()
        st.success("DB initialized.")

prompt = st.chat_input("Ask about crop production, rainfall, trends, comparisons...")

if prompt:
    with st.spinner("Planning query..."):
        intent = parse_intent(prompt)
        plan = plan_from_intent(intent)
        result = execute_plan(plan)
        answer = synthesize_answer(result.frames, result.citations, prompt)

    st.subheader("Answer")
    st.write(answer)

    st.subheader("Frames")
    for frame in result.frames:
        st.write(frame["name"]) 
        st.dataframe(frame["data"]) 

    st.subheader("Citations")
    st.code(json.dumps(result.citations, indent=2))

st.markdown("---")
st.caption("Tip: Use sidebar buttons for setup steps from the runbook.")
