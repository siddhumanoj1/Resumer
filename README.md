# resumer

AI Resume Screening Assistant with FastAPI, LangChain, PostgreSQL/pgvector, OpenAI or Anthropic, and Google Sheets automation.

## Features

- Upload PDF or DOCX resumes with `POST /upload-resume`
- Extract resume text with `pdfplumber` and `python-docx`
- Extract structured candidate JSON using an LLM, with a local regex fallback for development
- Store candidates, skills, projects, raw resume text, and vector chunks in PostgreSQL + pgvector
- Generate embeddings with LangChain `OpenAIEmbeddings`
- Rank candidates against a job description with weighted scoring
- Ask recruiter questions through a RAG pipeline at `POST /chat`
- Sync parsed candidates to Google Sheets with `gspread` and `google-auth`
- Bonus endpoints for interview questions, resume suggestions, candidate comparison, and shortlist email drafts

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

API docs:

```text
http://localhost:8000/docs
```

pgAdmin:

```text
http://localhost:5050
```

Default local database credentials:

```text
host: postgres
user: resumer
password: resumer
database: resumer
```

## Environment

```env
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
AI_PROVIDER=openai
CHAT_MODEL=gpt-4o
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIMENSIONS=1536
DATABASE_URL=postgresql+psycopg2://resumer:resumer@localhost:5432/resumer
GOOGLE_SHEET_ID=
GOOGLE_CREDENTIALS_PATH=google-credentials.json
GOOGLE_SHEET_NAME=Candidates
```

Use `AI_PROVIDER=anthropic` with a compatible Claude model if you prefer Anthropic for chat/extraction. Embeddings currently use OpenAI because pgvector retrieval needs numerical vectors and the requested stack specified `OpenAIEmbeddings`.

## API

### Upload Resume

```bash
curl -F "file=@resume.pdf" http://localhost:8000/upload-resume
```

Response:

```json
{
  "candidate_id": "uuid",
  "file_name": "resume.pdf",
  "upload_date": "2026-06-05T00:00:00Z"
}
```

### Upload Job Description and Rank

```bash
curl -X POST http://localhost:8000/upload-jd \
  -H "Content-Type: application/json" \
  -d "{\"job_description\":\"Senior Python engineer with FastAPI, AWS, Docker, PostgreSQL, and 3+ years experience\"}"
```

### Chat

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d "{\"question\":\"Find candidates with FastAPI and AWS experience\"}"
```

### Dashboard APIs

```text
GET /candidates
GET /candidate/{id}
GET /top-candidates
GET /search?skill=FastAPI
```

### Bonus APIs

```text
POST /candidate/{id}/score
POST /compare-candidates
GET /candidate/{id}/interview-questions
GET /candidate/{id}/resume-suggestions
GET /candidate/{id}/shortlist-email
```

## Google Sheets Setup

1. Create a Google Cloud service account.
2. Enable the Google Sheets API.
3. Download the service account JSON key.
4. Share the target Google Sheet with the service account email.
5. Set `GOOGLE_SHEET_ID` and `GOOGLE_CREDENTIALS_PATH`.

The sheet is automatically initialized with these columns:

```text
Candidate ID, Name, Email, Phone, City, Country, LinkedIn, GitHub,
Highest Degree, College, Graduation Year, Years Experience, Current Company,
Current Role, Skills, Certifications, Projects, Languages, Resume Score,
Resume Status, Recruiter Notes, Upload Date
```

## AWS Deployment Notes

- Run FastAPI on EC2 or ECS behind an Application Load Balancer.
- Use RDS PostgreSQL and enable the `vector` extension.
- Store secrets in AWS Secrets Manager or SSM Parameter Store.
- Set `DATABASE_URL`, `OPENAI_API_KEY`, `GOOGLE_SHEET_ID`, and `GOOGLE_CREDENTIALS_PATH` as runtime environment variables.
- Persist uploads in S3 for production rather than local disk.

## Project Structure

```text
app/
  api/          FastAPI routers and dependencies
  database/     SQLAlchemy session and pgvector schema
  models/       ORM and API schemas
  prompts/      LLM prompt templates
  rag/          Retrieval augmented generation pipeline
  services/     Parsing, LLM, embeddings, matching, Sheets, scoring
  utils/        JSON and text helpers
tests/
Dockerfile
docker-compose.yml
requirements.txt
```

## Development

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Run tests:

```bash
pytest
```
