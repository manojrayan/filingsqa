"""Streamlit demo. Run: streamlit run app.py"""
import streamlit as st
from src.retrieve import get_query_engine

st.set_page_config(page_title="FilingsQA", page_icon="📊")
st.title("📊 FilingsQA")
st.caption("Grounded Q&A over SEC & Indian equity filings — answers cited from source.")


@st.cache_resource
def load_engine():
    return get_query_engine()


engine = load_engine()

question = st.text_input(
    "Ask about a filing",
    placeholder="What are SBIN's key risk factors?",
)

if question:
    with st.spinner("Retrieving from filings..."):
        response = engine.query(question)
    st.markdown("### Answer")
    st.write(str(response))
    st.markdown("### Sources")
    for node in response.source_nodes:
        m = node.metadata
        with st.expander(f"{m.get('company')} {m.get('fiscal_year')} — score {node.score:.3f}"):
            st.write(node.text[:1000] + "...")
