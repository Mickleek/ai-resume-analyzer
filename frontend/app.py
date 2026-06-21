from typing import Any

import pandas as pd
import streamlit as st

from services.api_client import APIClientError, ResumeAnalyzerClient


st.set_page_config(
    page_title="AI Resume Analyzer",
    layout="wide",
    initial_sidebar_state="expanded",
)


client = ResumeAnalyzerClient()


def render_header() -> None:
    st.title("AI Resume Analyzer")
    st.caption("Resume parsing, ML level prediction, job matching and AI feedback in one portfolio project.")


def render_sidebar() -> dict[str, str | None]:
    with st.sidebar:
        st.header("Candidate")
        candidate_name = st.text_input("Candidate name")
        user_email = st.text_input("User email")
        user_full_name = st.text_input("User full name")
        st.divider()
        st.caption("Backend URL")
        st.code(client.base_url)
    return {
        "candidate_name": candidate_name or None,
        "user_email": user_email or None,
        "user_full_name": user_full_name or None,
    }


def render_metrics(result: dict[str, Any]) -> None:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Level", result["level"])
    col2.metric("Profession", result["profession"])
    col3.metric("Score", f'{result["score"]:.1f}/100')
    col4.metric("Skills", len(result["skills"]))


def render_skills(result: dict[str, Any]) -> None:
    left, right = st.columns([1, 1])
    with left:
        st.subheader("Detected skills")
        if result["skills"]:
            st.dataframe(pd.DataFrame({"Skill": result["skills"]}), use_container_width=True, hide_index=True)
        else:
            st.info("No skills detected yet.")

    with right:
        st.subheader("Missing skills")
        if result["missing_skills"]:
            st.dataframe(
                pd.DataFrame({"Skill to add": result["missing_skills"]}),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.success("No critical missing skills detected.")


def render_jobs(result: dict[str, Any]) -> None:
    st.subheader("Recommended vacancies")
    jobs = pd.DataFrame(result["recommended_jobs"])
    if jobs.empty:
        st.info("No recommendations yet.")
        return

    st.bar_chart(jobs.set_index("title")["match_percent"])
    for job in result["recommended_jobs"]:
        with st.expander(f'{job["title"]} · {job["match_percent"]}% match', expanded=False):
            st.write(job["description"])
            st.write("Matched skills:", ", ".join(job["matched_skills"]) or "None")
            st.write("Missing skills:", ", ".join(job["missing_skills"]) or "None")


def render_llm_feedback(result: dict[str, Any]) -> None:
    feedback = result["llm_feedback"]
    st.subheader("AI feedback")
    tabs = st.tabs(["Strengths", "Weaknesses", "Recommendations", "Missing"])
    for tab, key in zip(tabs, ["strong_sides", "weak_sides", "recommendations", "missing_skills"], strict=True):
        with tab:
            items = feedback.get(key, [])
            if items:
                for item in items:
                    st.write(f"- {item}")
            else:
                st.write("No items returned.")


def render_result(result: dict[str, Any]) -> None:
    st.success("Resume analyzed successfully")
    st.write(result["summary"])
    render_metrics(result)
    st.divider()
    render_skills(result)
    st.divider()
    render_jobs(result)
    st.divider()
    render_llm_feedback(result)


def main() -> None:
    render_header()
    profile = render_sidebar()

    upload_tab, text_tab = st.tabs(["Upload PDF/DOCX", "Paste text"])

    with upload_tab:
        uploaded_file = st.file_uploader("Upload resume", type=["pdf", "docx"])
        if uploaded_file and st.button("Analyze uploaded file", type="primary", use_container_width=True):
            try:
                with st.spinner("Uploading and analyzing resume..."):
                    uploaded = client.upload_resume(
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type or "application/octet-stream",
                    )
                    result = client.analyze_resume(file_id=uploaded["id"], **profile)
                    st.session_state["last_result"] = result
            except APIClientError as exc:
                st.error(str(exc))

    with text_tab:
        resume_text = st.text_area("Resume text", height=280, placeholder="Paste resume text here...")
        if st.button("Analyze pasted text", use_container_width=True):
            try:
                with st.spinner("Analyzing resume text..."):
                    result = client.analyze_resume(text=resume_text, **profile)
                    st.session_state["last_result"] = result
            except APIClientError as exc:
                st.error(str(exc))

    if "last_result" in st.session_state:
        st.divider()
        render_result(st.session_state["last_result"])


if __name__ == "__main__":
    main()
