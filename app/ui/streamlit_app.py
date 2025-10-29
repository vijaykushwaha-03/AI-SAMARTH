import json
import streamlit as st

# Ensure project root is on sys.path for 'app' imports
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.llm.llm_client import parse_intent, synthesize_answer
from app.llm.query_validator import validate_query, QueryValidator
from app.engine.query_planner import plan_from_intent
from app.engine.pandas_executor import execute_plan
from app.db.init_db import initialize_database


st.set_page_config(page_title="Samarth (Local)")
st.title("Samarth – Agri-Climate Q&A (Local SQLite)")

# Initialize session state for error handling
if 'error_message' not in st.session_state:
    st.session_state.error_message = None

with st.sidebar:
    st.caption("Run order: Init DB → Ingest → Normalize → Ask")
    if st.button("Initialize DB"):
        try:
            initialize_database()
            st.success("DB initialized.")
        except Exception as e:
            st.error(f"Failed to initialize DB: {e}")
    
    # Show suggested queries
    st.subheader("Example Queries")
    validator = QueryValidator()
    for query in validator.get_suggested_queries()[:4]:
        if st.button(query, key=f"suggest_{hash(query)}"):
            st.session_state.suggested_query = query

prompt = st.chat_input("Ask about crop production, rainfall, trends, comparisons...")

# Handle suggested query
if 'suggested_query' in st.session_state:
    prompt = st.session_state.suggested_query
    del st.session_state.suggested_query

if prompt:
    try:
        # Validate query first
        is_valid, reason, suggestions = validate_query(prompt)
        
        if not is_valid:
            st.error(f"❌ {reason}")
            if suggestions:
                st.info("💡 Suggestions:")
                for suggestion in suggestions:
                    st.write(f"• {suggestion}")
            st.stop()
        
        # Process valid query
        with st.spinner("Planning query..."):
            try:
                intent = parse_intent(prompt)
                plan = plan_from_intent(intent)
                result = execute_plan(plan)
                answer = synthesize_answer(result.frames, result.citations, prompt)
            except Exception as e:
                st.error(f"Query processing failed: {e}")
                st.info("Please try rephrasing your question or check if the database has data.")
                st.stop()

        # Display results
        st.subheader("📊 Answer")
        st.write(answer)

        # Show data frames
        st.subheader("📈 Data")
        for frame in result.frames:
            if frame.get("row_count", 0) > 0:
                st.write(f"**{frame['name']}** ({frame['row_count']} rows)")
                st.dataframe(frame["data"], use_container_width=True)
            else:
                st.warning(f"No data found for {frame['name']}")

        # Show citations
        if result.citations:
            st.subheader("📚 Citations")
            st.code(json.dumps(result.citations, indent=2))
        else:
            st.info("No citations available for this query.")

    except Exception as e:
        st.error(f"Unexpected error: {e}")
        st.info("Please try again or contact support if the issue persists.")

# Clear any error messages
if st.session_state.error_message:
    st.error(st.session_state.error_message)
    st.session_state.error_message = None

st.markdown("---")
st.caption("💡 Tip: Ask about crop production, rainfall patterns, or agricultural trends. Use sidebar for setup steps.")
