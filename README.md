# CareerPath AI — AI-Powered Resume Analyzer & Job Readiness Prediction System

CareerPath AI is a full-stack web application built with **React + Vite** on the frontend and **Python FastAPI + SQLAlchemy + NLP/Scikit-learn** on the backend. It helps job seekers evaluate their resumes against target job roles, analyze 14 standard resume sections, calculate a transparent weighted ATS compatibility score, assess job readiness, identify skill gaps, and download structured PDF reports.

---

## Key Features

- **JWT Authentication & Candidate Profiles**: Secure registration, login, bcrypt password hashing, and user-isolated resume storage.
- **Job Role Selection & Custom JD Matching**: Pre-seeded job roles (Python Developer, Java Developer, Full Stack Developer, Frontend Developer, Backend Developer, Data Analyst, Software Engineer, Machine Learning Engineer) plus custom job titles and pasted job descriptions.
- **Multi-Format Resume Upload & OCR**:
  - **PDF** (`PyMuPDF` + OCR fallback for scanned PDFs)
  - **DOCX** (`python-docx` + stdlib XML fallback)
  - **TXT** (UTF-8 / CP1252 / Latin-1)
  - **JPG / JPEG** (`Pillow` image preprocessing + `Tesseract OCR`)
- **14-Section Resume Evaluation**:
  1. Contact Information
  2. Professional Summary
  3. Career Objective
  4. Technical Skills
  5. Soft Skills
  6. Work Experience
  7. Internship Experience
  8. Projects
  9. Education
  10. Certifications
  11. Achievements
  12. Keywords
  13. Formatting
  14. Grammar and Readability
- **Transparent Weighted ATS Compatibility Score (0–100)**:
  - Job Description Keyword Match (25%)
  - Technical Skills Match (25%)
  - Project Relevance (15%)
  - Education Match (10%)
  - Experience Relevance (10%)
  - Resume Structure (10%)
  - Readability & Formatting (5%)
  - Uses TF-IDF + Cosine Similarity (`scikit-learn`) and explicitly labels scores as estimated compatibility metrics.
- **Job Readiness & Skill Gap Analysis**: Classifies candidates into *High Potential*, *Moderate Potential*, or *Low Potential* with matched, missing, and bonus recommended skills.
- **Downloadable PDF Reports**: Professional candidate reports generated dynamically with `ReportLab`.

---

## Project Architecture

```text
CarrerpathAI/
├── backend/                  # Python FastAPI Layered Backend
│   ├── alembic/              # Database migrations
│   ├── app/
│   │   ├── api/              # Presentation / REST API Layer
│   │   ├── core/             # Config, Security (JWT/bcrypt), Database
│   │   ├── models/           # SQLAlchemy ORM Entities
│   │   ├── schemas/          # Pydantic Request/Response Schemas
│   │   ├── repositories/     # Database CRUD & Queries
│   │   ├── services/         # Business Logic Layer
│   │   ├── ai_engine/        # Parsers, OCR, Skill Extractor, TF-IDF Matcher, ATS Scorer
│   │   ├── utils/            # File Validator & ReportLab PDF Generator
│   │   └── storage/resumes/  # User-scoped uploaded resume files
│   ├── tests/                # Pytest Integration & API Tests
│   └── requirements.txt
└── frontend/                 # React + Vite + Bootstrap 5 + Recharts Frontend
    └── src/
        ├── components/
        ├── context/
        ├── hooks/
        ├── pages/
        ├── routes/
        ├── services/
        ├── styles/
        └── utils/
```

---

## Local Setup & Run Instructions

### Quick Start on Any Device (Clone & Run)

Prerequisites on the target device: **Python 3.10+** and **Node.js (LTS)**.

1. Clone the repository:
   ```bash
   git clone <your-repo-url>
   cd CarrerpathAI
   ```
2. Run the project:
   - **Windows** (double-click `start.bat` or run in terminal):
     ```powershell
     .\start.bat
     ```
   - **Linux / macOS**:
     ```bash
     chmod +x start.sh && ./start.sh
     ```

The script automatically creates `.env` files, installs backend & frontend dependencies, runs database migrations, and starts both servers (`http://localhost:5173`).

### 1. Manual Backend Setup (FastAPI)

> **Important when moving to another laptop:** Do **not** copy the `.venv/` or `node_modules/` folders across computers. Always recreate `.venv` and reinstall dependencies on the target laptop.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

> **Fixing PowerShell `Activate.ps1 cannot be loaded / not digitally signed` error on Windows:**
> You can either run commands directly using `.\.venv\Scripts\python.exe -m ...` (no activation script needed), use Command Prompt (`cmd`) with `.venv\Scripts\activate.bat`, or allow local scripts in PowerShell once:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

Configure `backend/.env` (SQLite works out of the box; switch `DATABASE_URL` for MySQL):

```env
DATABASE_URL=sqlite:///./careerpath.db
# For MySQL:
# DATABASE_URL=mysql+pymysql://root:yourpassword@localhost:3306/careerpath_ai
```

Run migrations and start the API server:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Interactive Swagger docs: `http://127.0.0.1:8000/docs`

> **Note for JPG/JPEG OCR on Windows**: Install [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) and optionally set `TESSERACT_CMD` in `backend/.env`.

### 2. Frontend Setup (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: `http://localhost:5173`

### 3. Running Backend Tests

```bash
cd backend
python -m pytest -v
```

---

## Key REST API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/auth/register` | Register a new user |
| `POST` | `/api/v1/auth/login` | Login and obtain JWT token |
| `GET` | `/api/v1/auth/me` | Current authenticated user |
| `PUT` | `/api/v1/users/profile` | Update candidate profile |
| `GET` | `/api/v1/jobs/roles` | List target job roles |
| `POST` | `/api/v1/jobs/description` | Save custom job description |
| `POST` | `/api/v1/resumes/upload` | Upload & extract PDF/DOCX/TXT/JPG CV |
| `GET` | `/api/v1/resumes` | List user's uploaded resumes |
| `DELETE` | `/api/v1/resumes/{resume_id}` | Delete an uploaded resume |
| `POST` | `/api/v1/analysis/analyze` | Run full 14-section, ATS & readiness analysis |
| `GET` | `/api/v1/analysis/dashboard` | Dashboard metrics & score trend |
| `GET` | `/api/v1/analysis/history` | Analysis history list |
| `GET` | `/api/v1/analysis/{analysis_id}` | Full analysis report data |
| `GET` | `/api/v1/reports/{analysis_id}/download` | Download PDF report |
