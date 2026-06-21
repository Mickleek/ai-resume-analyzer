import pandas as pd
import streamlit as st

from services.api_client import APIClientError, ResumeAnalyzerClient


st.set_page_config(page_title="Analysis history", layout="wide")

client = ResumeAnalyzerClient()

st.title("Analysis history")
st.caption("Saved resume analyses from the PostgreSQL database.")

try:
    history = client.get_history()
except APIClientError as exc:
    st.error(str(exc))
    st.stop()

if not history:
    st.info("No analyses yet. Upload a resume on the main page.")
    st.stop()

table = pd.DataFrame(history)
table["created_at"] = pd.to_datetime(table["created_at"]).dt.strftime("%Y-%m-%d %H:%M")

st.dataframe(
    table[["id", "candidate_name", "profession", "level", "score", "created_at"]],
    use_container_width=True,
    hide_index=True,
)

analysis_id = st.number_input("Analysis ID", min_value=1, step=1)
left, right = st.columns([1, 1])

with left:
    if st.button("Open analysis", use_container_width=True):
        try:
            analysis = client.get_analysis(int(analysis_id))
            st.subheader(f'Analysis #{analysis["id"]}')
            st.json(analysis)
        except APIClientError as exc:
            st.error(str(exc))

with right:
    if st.button("Delete analysis", use_container_width=True):
        try:
            client.delete_analysis(int(analysis_id))
            st.success("Analysis deleted. Refresh the page to update the table.")
        except APIClientError as exc:
            st.error(str(exc))
