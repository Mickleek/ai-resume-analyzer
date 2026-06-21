# AI Resume Analyzer

Portfolio project with a separated FastAPI backend and Streamlit frontend. The app accepts PDF or DOCX resumes, extracts text, detects skills, predicts candidate level with a scikit-learn model, recommends vacancies, generates AI feedback, and stores analysis history in PostgreSQL.

## Features

- PDF/DOCX upload and text extraction.
- Async FastAPI REST API with dependency injection.
- SQLAlchemy ORM models, repository pattern and Alembic migration.
- PostgreSQL tables: `users`, `analyses`, `files`, `history`.
- ML pipeline: TF-IDF + Logistic Regression trained on `data/resume_dataset.csv`.
- LLM feedback service in `backend/app/services/llm_service.py`.
- Streamlit UI with upload flow, metrics, charts and history page.
- Docker Compose stack: frontend, backend and postgres.

## Project Structure

```text
project/
├── backend/
│   ├── alembic/
│   │   ├── versions/
│   │   │   └── 0001_initial.py
│   │   └── env.py
│   ├── app/
│   │   ├── api/
│   │   │   ├── deps.py
│   │   │   └── routes.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── logging.py
│   │   ├── database/
│   │   │   ├── base.py
│   │   │   ├── repositories.py
│   │   │   └── session.py
│   │   ├── ml/
│   │   │   ├── model.py
│   │   │   └── train_model.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── analysis_service.py
│   │   │   ├── llm_service.py
│   │   │   ├── parser_service.py
│   │   │   └── skills_service.py
│   │   └── main.py
│   ├── alembic.ini
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── pages/
│   │   └── 1_History.py
│   ├── services/
│   │   └── api_client.py
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── data/
│   └── resume_dataset.csv
├── notebooks/
│   └── README.md
├── docker-compose.yml
├── .env.example
└── README.md
```

## Quick Start

Create `.env` from the example:

```bash
cp .env.example .env
```

Run the full stack:

```bash
docker compose up --build
```

Open:

- Streamlit frontend: http://localhost:8501
- FastAPI Swagger: http://localhost:8000/docs
- Backend healthcheck: http://localhost:8000/health

The backend runs `alembic upgrade head` on container startup. The ML model is trained automatically from `data/resume_dataset.csv` if `backend/app/ml/model.joblib` does not exist.

## API Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/upload` | Upload PDF/DOCX and store extracted text |
| `POST` | `/analyze` | Analyze text or previously uploaded file |
| `GET` | `/history` | List saved analyses |
| `GET` | `/analysis/{id}` | Get one analysis |
| `DELETE` | `/analysis/{id}` | Delete one analysis |

## Swagger Examples

Upload a resume in Swagger:

1. Open http://localhost:8000/docs.
2. Expand `POST /upload`.
3. Click `Try it out`.
4. Choose a `.pdf` or `.docx` file.
5. Execute and copy returned `id`.

Analyze an uploaded file:

```json
{
  "file_id": 1,
  "candidate_name": "Alex Ivanov",
  "user_email": "alex@example.com",
  "user_full_name": "Alex Ivanov"
}
```

Analyze pasted text:

```json
{
  "text": "Alex Ivanov\nPython developer with FastAPI, PostgreSQL, Docker, pandas, numpy and scikit-learn experience. Built REST APIs, wrote tests and deployed services.",
  "candidate_name": "Alex Ivanov",
  "user_email": "alex@example.com"
}
```

Example `curl` request:

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text":"Python backend developer with FastAPI PostgreSQL Docker SQL pandas numpy and CI/CD experience building production APIs and tests.","candidate_name":"Demo Candidate"}'
```

## Local Backend Development

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

Use a local PostgreSQL database and set `DATABASE_URL` before running migrations.

## Local Frontend Development

```bash
cd frontend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set API_BASE_URL=http://localhost:8000
streamlit run app.py
```

## LLM Configuration

The project works without paid API keys.

Default free mode:

```env
LLM_PROVIDER=fallback
```

In this mode the backend returns deterministic resume recommendations without calling any external LLM. This is the easiest option for demos.

Free local LLM mode with Ollama:

1. Install Ollama from https://ollama.com.
2. Pull a local model:

```bash
ollama pull llama3.2
```

3. Update `.env`:

```env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://host.docker.internal:11434
OLLAMA_MODEL=llama3.2
```

4. Start the app:

```bash
docker compose up --build
```

OpenAI mode is still supported if you later add a key:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
```

## ML Training

Manual training:

```bash
cd backend
python -m app.ml.train_model
```

The training script uses `pandas`, `numpy`, `scikit-learn` and saves the model with `joblib`.
