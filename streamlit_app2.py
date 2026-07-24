"""
AI Resume Screening & Recruitment Assistant — Streamlit Frontend

This talks to the FastAPI backend running on Kaggle and exposed via ngrok
(see resume_screening_backend.ipynb). Run this locally with:

    streamlit run streamlit_app.py

Then paste your ngrok URL + API key into the sidebar.
"""

import streamlit as st
import requests
import time

st.set_page_config(page_title="AI Resume Screening Assistant", layout="wide")

# ---------------------------------------------------------------------------
# Sidebar: backend connection
# ---------------------------------------------------------------------------
st.sidebar.header("Backend connection")
backend_url = st.sidebar.text_input(
    "Ngrok backend URL",
    placeholder="https://xxxx-xx-xx-xxx-xx.ngrok-free.app",
    help="Paste the public URL printed by the last cell of resume_screening_backend.ipynb",
)
api_key = st.sidebar.text_input("API key", value="secret123", type="password")
request_timeout = st.sidebar.number_input(
    "Request timeout (seconds)",
    min_value=30,
    max_value=3600,
    value=600,
    step=30,
    help="LLM-backed calls (especially resume parsing) can be slow, particularly on a cold Kaggle GPU. "
         "Raise this if you keep hitting read timeouts.",
)

headers = {"Authorization": f"Bearer {api_key}"}


def api_post(path, timeout=None, **kwargs):
    if not backend_url:
        st.error("Set the backend URL in the sidebar first.")
        return None
    try:
        res = requests.post(
            f"{backend_url.rstrip('/')}{path}",
            headers=headers,
            timeout=timeout or request_timeout,
            **kwargs,
        )
        if res.status_code == 401:
            st.error("Unauthorized — check that the API key matches the notebook's API_KEY.")
            return None
        res.raise_for_status()
        return res.json()
    except requests.exceptions.Timeout:
        st.error(
            f"Request timed out after {timeout or request_timeout}s. The backend may still be working "
            "(check the Kaggle notebook output) — try again in a bit, or raise the timeout in the sidebar."
        )
        return None
    except requests.exceptions.RequestException as e:
        st.error(f"Request failed: {e}")
        return None


def api_get(path, timeout=60):
    if not backend_url:
        st.error("Set the backend URL in the sidebar first.")
        return None
    try:
        res = requests.get(f"{backend_url.rstrip('/')}{path}", headers=headers, timeout=timeout)
        res.raise_for_status()
        return res.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Request failed: {e}")
        return None


st.title("AI Resume Screening & Recruitment Assistant")

tab_upload, tab_search, tab_chat = st.tabs(
    ["📄 Upload Resumes", "🔍 Search Candidates", "🤖 AI Requirement Assistant"]
)

# ---------------------------------------------------------------------------
# Tab 1: Upload & index resumes
# ---------------------------------------------------------------------------
with tab_upload:
    st.subheader("Upload resumes")
    st.caption("Accepted formats: PDF, DOCX. Each resume is parsed into a structured profile and indexed for search.")

    uploaded_files = st.file_uploader(
        "Drop resumes here", type=["pdf", "docx"], accept_multiple_files=True
    )

    if st.button("Parse & Index", type="primary", disabled=not uploaded_files):
        files_payload = [
            ("files", (f.name, f.getvalue(), f.type or "application/octet-stream"))
            for f in uploaded_files
        ]
        # This call just saves the files and kicks off background processing -- it returns almost
        # immediately, so it doesn't need a long timeout and won't get killed by ngrok mid-parse.
        kickoff = api_post("/upload_resumes", timeout=60, files=files_payload)

        if kickoff:
            job_id = kickoff["job_id"]
            total = kickoff["total"]
            progress_bar = st.progress(0, text=f"Parsing 0/{total} resumes...")
            status_area = st.empty()

            done = False
            misses = 0
            while not done:
                time.sleep(3)
                status = api_get(f"/upload_status/{job_id}", timeout=30)
                if status is None:
                    misses += 1
                    if misses >= 5:
                        status_area.error(
                            "Lost contact with the backend while polling for progress. The job may still be "
                            "running on Kaggle -- click 'Refresh candidate list' below in a bit to check."
                        )
                        break
                    continue
                misses = 0
                completed = status["completed"]
                progress_bar.progress(
                    min(completed / total, 1.0) if total else 1.0,
                    text=f"Parsing {completed}/{total} resumes...",
                )
                if status["status"] == "done":
                    done = True
                    st.success(f"Indexed. Total candidates in the system: {status['total_candidates']}")
                    st.table(status["results"])

    st.divider()
    st.subheader("Currently indexed candidates")
    if st.button("Refresh candidate list"):
        candidates = api_get("/candidates")
        if candidates:
            if candidates:
                st.table(
                    [{"candidate_id": k, **v} for k, v in candidates.items()]
                )
            else:
                st.info("No candidates indexed yet.")

# ---------------------------------------------------------------------------
# Tab 2: Semantic search / matching
# ---------------------------------------------------------------------------
with tab_search:
    st.subheader("Find the best-matching candidates")

    col1, col2 = st.columns([2, 1])
    with col1:
        job_title = st.text_input("Job title", placeholder="e.g. Senior Backend Engineer")
        skills_input = st.text_area(
            "Required skills (comma-separated)",
            placeholder="e.g. Python, FastAPI, PostgreSQL, AWS, system design",
        )
    with col2:
        top_k = st.number_input("Top K results", min_value=1, max_value=50, value=5)

    if st.button("Search candidates", type="primary"):
        skills_list = [s.strip() for s in skills_input.split(",") if s.strip()]
        with st.spinner("Running semantic search..."):
            result = api_post(
                "/search_candidates",
                json={"job_title": job_title, "required_skills": skills_list, "top_k": int(top_k)},
            )
        if result:
            results = result.get("results", [])
            if not results:
                st.info("No candidates found. Upload resumes first, or broaden the search.")
            for i, cand in enumerate(results, 1):
                with st.container(border=True):
                    st.markdown(f"**{i}. {cand['name']}**  —  match score `{cand['match_score']}`")
                    c1, c2 = st.columns(2)
                    with c1:
                        st.write("**Skills:**", ", ".join(cand["technical_skills"]) or "—")
                        st.write("**Years of experience:**", cand.get("total_years_experience") or "—")
                    with c2:
                        contact = cand.get("contact", {})
                        st.write("**Contact:**", contact.get("email") or "—", "/", contact.get("phone") or "—")
                        st.write("**File:**", cand["filename"])
                    if cand.get("summary"):
                        st.caption(cand["summary"])

# ---------------------------------------------------------------------------
# Tab 3: AI Requirement Assistant chatbot
# ---------------------------------------------------------------------------
with tab_chat:
    st.subheader("Not sure what to look for? Ask the assistant.")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []  # list of "Recruiter: ..." / "Assistant: ..." strings
    if "chat_job_title" not in st.session_state:
        st.session_state.chat_job_title = ""

    st.session_state.chat_job_title = st.text_input(
        "Job title (context for the assistant)", value=st.session_state.chat_job_title
    )

    for line in st.session_state.chat_history:
        role, _, text = line.partition(": ")
        with st.chat_message("user" if role == "Recruiter" else "assistant"):
            st.write(text)

    user_msg = st.chat_input("Ask about required skills, qualifications, seniority level, etc.")
    if user_msg:
        with st.chat_message("user"):
            st.write(user_msg)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                result = api_post(
                    "/chat_assistant",
                    json={
                        "job_title": st.session_state.chat_job_title,
                        "message": user_msg,
                        "history": st.session_state.chat_history,
                    },
                )
            # api_post() already st.error()'d on network/HTTP failures (including the backend's own
            # "empty completion" 502) — don't also render a blank/placeholder chat bubble on top of that.
            if result is None:
                st.stop()
            reply = result.get("reply", "")
            if not reply:
                st.warning(
                    "Backend returned an empty reply. This usually means the LLM produced a degenerate "
                    "(0-token) completion — check the Kaggle notebook's console output for a `[warn]` line."
                )
                st.stop()
            st.write(reply)

        st.session_state.chat_history.append(f"Recruiter: {user_msg}")
        st.session_state.chat_history.append(f"Assistant: {reply}")
