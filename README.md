# 🚀 [Tips Hindawi](https://www.tipshindawi.com/) Challenge (June–July) 2026

> 🏆 This repository is my official submission for the [ **Tips Hindawi** ](https://www.tipshindawi.com/) **Challenge (June–July) 2026**.

## 👤 Participant

| Field            | Value                                |
| ---------------- | ------------------------------------ |
| Full Name        | Hussein Ahmed Hussein Abdelgalil     |
| Project Name     | [AI Resume Screening Assistant](https://github.com/huss0123/AI-Resume-Screening-Assistant)|
| GitHub Username  | [huss0123](https://github.com/huss0123)|
| Challenge Batch  | June–July 2026                       |
| Training Program | Large Language Models (LLMs) Program |
| Organization     | [**Edrak for Ai**](https://edrak4ai.com/en)|

---

# 📖 Project Overview

**AI Resume Screening Assistant** is an end-to-end Retrieval-Augmented Generation (RAG) system that helps HR
recruiters screen candidates faster. Recruiters upload resumes, the system extracts structured
candidate data with an LLM, indexes it in a vector database, and lets recruiters semantically search for the
best-matching candidates by job title and required skills. For recruiters who aren't sure what to look for, an
integrated AI chatbot suggests industry-standard skills and qualifications for a given role.

The backend runs as a FastAPI service on a Kaggle GPU notebook and is exposed to the outside world through an
ngrok tunnel; the frontend is a Streamlit dashboard that talks to that tunnel.

---

# ✨ Features

* **Document Ingestion & Structured Parsing** — extracts Contact Information, Work Experience, Technical/Soft
  Skills, and Education from resumes uploaded individually or in bulk (PDF/DOCX), using an LLM constrained to a
  strict JSON schema via a Pydantic Output Parser.
* **Chunking & Vector Indexing** — splits each parsed candidate profile into semantic chunks (skills, experience,
  education, summary) and embeds them into a FAISS vector store for high-accuracy retrieval.
* **Semantic Matching & Custom Filtering** — recruiters enter a job title and required skills; the system ranks
  candidates by vector similarity and returns a user-defined top-K list.
* **AI Requirement Assistant (Recruitment Chatbot)** — a conversational agent that helps recruiters who are
  unsure about job criteria by suggesting industry-standard skills and qualifications for a role.
* **Interactive Web UI & Endpoint Tunneling** — a Streamlit dashboard for uploading resumes, searching candidates,
  and chatting with the assistant, connected to the backend through a secure ngrok tunnel.
* **Resilient bulk uploads** — resume parsing runs as a background job with live progress polling, so large
  batches don't get killed by long-lived tunnel connections.

---

# 🛠️ Technologies Used

| Layer                     | Technology                                                                 |
| ------------------------- | --------------------------------------------------------------------------- |
| LLM                       | HuggingFace `transformers` (Mistral instruct model)                        |
| LLM Orchestration & RAG   | LangChain (`LLMChain`, `PromptTemplate`, RAG workflows)                    |
| Structured Data Extraction| LangChain `PydanticOutputParser` (strict JSON schema for candidate data)   |
| Vector Database           | FAISS                                                                      |
| Embeddings                | HuggingFace Sentence-Transformers (`all-MiniLM-L6-v2`)                     |
| Backend / API             | FastAPI                                                                    |
| Deployment & Tunneling    | Ngrok (`pyngrok`)                                                          |
| Frontend UI               | Streamlit                                                                  |
| Resume Parsing            | `pypdf` (PDF), `python-docx` (DOCX)                                        |
| Language                  | Python 3.11                                                                |

---

# ⚙️ Installation

The system has two parts: a **backend notebook** (runs on Kaggle) and a **frontend app** (runs on your machine).

### 1. Backend — `resume_screening_backend.ipynb` (Kaggle)

1. Upload the notebook to [Kaggle](https://www.kaggle.com/) and open it.
2. Enable a **GPU accelerator** (Settings → Accelerator → GPU) and **Internet access** (Settings → Internet → On).
3. Get a free ngrok auth token from [dashboard.ngrok.com](https://dashboard.ngrok.com/get-started/your-authtoken).
4. In the ngrok launch cell, set:
   ```python
   NGROK_TOKEN = "<your ngrok token>"
   API_KEY = "<any secret string you choose>"
   ```
5. Run all cells top to bottom. The last cells print a public ngrok URL — copy it. Keep the notebook running.

### 2. Frontend — `streamlit_app.py` (local)

  ```bash
  git clone https://github.com/huss0123/<your-repo-name>.git
  cd <your-repo-name>
  pip install -r requirements.txt
  streamlit run streamlit_app.py
  ```

---

# 🚀 Usage

1. Open the Streamlit app in your browser (it launches automatically at `http://localhost:8501`).
2. In the sidebar, paste the **ngrok URL** and **API key** from the running Kaggle notebook.
3. **Upload Resumes tab** — drag in PDF/DOCX resumes (one or many) and click **Parse & Index**. A progress bar
   tracks parsing as it happens in the background.
4. **Search Candidates tab** — enter a job title and comma-separated required skills, choose a top-K limit, and
   click **Search candidates** to get a ranked shortlist with match scores.
5. **AI Requirement Assistant tab** — set a job title and chat with the assistant to get suggested skills,
   seniority level, and qualifications when you're unsure what to require.

---

# 📸 Demo

### Upload Resumes
![Upload Resumes tab](Screenshots/11.png)

### Search Candidates
![Search Candidates tab](Screenshots/22.png)

### AI Requirement Assistant
![AI Requirement Assistant tab](Screenshots/33.JPG)

---

# 📈 Results

* Successfully parses resumes into a strict, validated JSON schema (Contact Info, Skills, Experience, Education)
  using a Pydantic Output Parser, reducing free-text noise into structured, searchable data.
* Semantic search over FAISS-indexed candidate chunks returns relevant, ranked matches based on job title and
  required skills rather than simple keyword matching.
* The AI Requirement Assistant gives recruiters a practical starting point for job criteria when they're unsure
  what to ask for.
* Moving bulk resume uploads to a background-job + polling pattern eliminated tunnel-timeout failures that
  occurred with large batches over a single long-lived request.

---

# 🔮 Future Improvements

* Candidate de-duplication (e.g. by email) so re-uploading an updated resume replaces the old entry instead of
  creating a duplicate.
* Persist the FAISS index and candidate store to disk so data survives a Kaggle kernel restart.
* Add authentication/roles for multiple recruiters and per-recruiter candidate pools.
* Support additional resume formats (e.g. plain text, scanned/OCR'd PDFs).
* Add a scoring breakdown per section (skills vs. experience vs. education) instead of a single match score.

---

# 📚 About the Challenge

This project was developed as part of the [**Tips Hindawi**](https://www.tipshindawi.com/) **Challenge (June–July) 2026**.

[Tips Hindawi](https://www.tipshindawi.com/) is the internships department of [**Edrak for Ai**](https://edrak4ai.com/en), and the challenge encourages participants to build real-world projects, apply practical skills, and showcase their work through GitHub.

For more information about the challenge, training programs, and upcoming batches, visit the official [Tips Hindawi](https://www.tipshindawi.com/) website.

---

# 📄 License

This project is shared for educational and portfolio purposes.
