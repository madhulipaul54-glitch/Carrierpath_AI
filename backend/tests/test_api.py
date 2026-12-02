from io import BytesIO
import zipfile
from xml.sax.saxutils import escape
import pymupdf
from PIL import Image
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app


SAMPLE_RESUME_TEXT = """
Jane Doe
jane.doe@example.com | +1 555-234-5678 | https://linkedin.com/in/janedoe | https://github.com/janedoe

Professional Summary
Motivated Python Developer with hands-on experience building REST APIs using FastAPI, Django, and MySQL.

Technical Skills
Python, FastAPI, Django, SQL, MySQL, REST APIs, Git, Docker, HTML, CSS, Problem Solving, Teamwork

Work Experience
Software Engineering Intern - TechNova Labs (2024)
- Developed backend REST APIs in FastAPI and SQLAlchemy, improving response latency by 30%.
- Built automated unit tests with Pytest and collaborated via Git.

Projects
Career Tracker Web App
- Built a full stack application using Python, FastAPI, MySQL, and React with JWT authentication.

Education
B.Tech in Computer Science, State University (2021 - 2025) - CGPA 8.7

Certifications
AWS Cloud Practitioner Essentials

Achievements
Winner of University Hackathon 2024 among 40 teams.
""".strip()


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_careerpath.db"
    engine = create_engine(
        f"sqlite:///{db_file.as_posix()}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    from app.core import config
    monkeypatch.setattr(config.settings, "UPLOAD_DIR", str(tmp_path / "uploads"))

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def _register_and_login(client: TestClient, email: str, name: str = "Jane Doe") -> str:
    res = client.post(
        "/api/v1/auth/register",
        json={"full_name": name, "email": email, "password": "StrongPassword123!"},
    )
    assert res.status_code == 201, res.text
    return res.json()["access_token"]


def _build_pdf_bytes(text: str) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((50, 50), text, fontsize=10)
    data = doc.tobytes()
    doc.close()
    return data


def _build_docx_bytes(text: str) -> bytes:
    try:
        import docx  # type: ignore
        document = docx.Document()
        for line in text.splitlines():
            if line.strip():
                document.add_paragraph(line)
        buf = BytesIO()
        document.save(buf)
        return buf.getvalue()
    except ImportError:
        paragraphs = "".join(
            f"<w:p><w:r><w:t>{escape(line)}</w:t></w:r></w:p>"
            for line in text.splitlines()
            if line.strip()
        )
        doc_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            f"<w:body>{paragraphs}</w:body></w:document>"
        )
        content_types = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/word/document.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
            "</Types>"
        )
        rels = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
            'Target="word/document.xml"/>'
            "</Relationships>"
        )
        buf = BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", content_types)
            zf.writestr("_rels/.rels", rels)
            zf.writestr("word/document.xml", doc_xml)
        return buf.getvalue()


def _build_jpg_bytes() -> bytes:
    img = Image.new("RGB", (600, 400), color="white")
    buf = BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def test_health_and_roles(client: TestClient):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    roles_res = client.get("/api/v1/jobs/roles")
    assert roles_res.status_code == 200
    roles = roles_res.json()
    assert len(roles) >= 7
    assert any(r["title"] == "Python Developer" for r in roles)


def test_auth_and_profile_flow(client: TestClient):
    token = _register_and_login(client, "alice@example.com", "Alice Smith")
    headers = {"Authorization": f"Bearer {token}"}

    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "alice@example.com"

    upd = client.put(
        "/api/v1/users/profile",
        headers=headers,
        json={"target_role": "Python Developer", "location": "Bengaluru"},
    )
    assert upd.status_code == 200
    assert upd.json()["profile"]["target_role"] == "Python Developer"


def test_resume_uploads_all_formats_and_validation(client: TestClient, monkeypatch):
    token = _register_and_login(client, "uploader@example.com")
    headers = {"Authorization": f"Bearer {token}"}

    # 1. TXT upload
    txt_res = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("resume.txt", SAMPLE_RESUME_TEXT.encode("utf-8"), "text/plain")},
    )
    assert txt_res.status_code == 201, txt_res.text
    assert txt_res.json()["file_type"] == "txt"

    # 2. PDF upload
    pdf_res = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("resume.pdf", _build_pdf_bytes(SAMPLE_RESUME_TEXT), "application/pdf")},
    )
    assert pdf_res.status_code == 201, pdf_res.text
    assert pdf_res.json()["extraction_method"] == "pymupdf"

    # 3. DOCX upload
    docx_res = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={
            "file": (
                "resume.docx",
                _build_docx_bytes(SAMPLE_RESUME_TEXT),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert docx_res.status_code == 201, docx_res.text
    assert docx_res.json()["extraction_method"] == "python-docx"

    # 4. JPG OCR upload (mocking pytesseract binary invocation while exercising Pillow preprocessing)
    import pytesseract
    monkeypatch.setattr(pytesseract, "image_to_string", lambda *args, **kwargs: SAMPLE_RESUME_TEXT)
    jpg_res = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("resume.jpg", _build_jpg_bytes(), "image/jpeg")},
    )
    assert jpg_res.status_code == 201, jpg_res.text
    assert jpg_res.json()["extraction_method"] == "tesseract-ocr"

    # 5. Unsupported extension rejected
    bad_ext = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("script.exe", b"MZ...", "application/octet-stream")},
    )
    assert bad_ext.status_code == 400

    # 6. Corrupted PDF rejected cleanly
    bad_pdf = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("broken.pdf", b"not-a-real-pdf", "application/pdf")},
    )
    assert bad_pdf.status_code == 422


def test_full_analysis_dashboard_history_and_pdf_report(client: TestClient):
    token = _register_and_login(client, "analyst@example.com")
    headers = {"Authorization": f"Bearer {token}"}

    upload = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("jane_cv.txt", SAMPLE_RESUME_TEXT.encode("utf-8"), "text/plain")},
    )
    assert upload.status_code == 201
    resume_id = upload.json()["id"]

    roles = client.get("/api/v1/jobs/roles").json()
    python_role = next(r for r in roles if r["title"] == "Python Developer")

    analysis_res = client.post(
        "/api/v1/analysis/analyze",
        headers=headers,
        json={
            "resume_id": resume_id,
            "job_role_id": python_role["id"],
            "job_description_text": (
                "Looking for a Python Developer skilled in Python, FastAPI, Django, MySQL, "
                "REST APIs, Docker, Pytest, and Git for building backend microservices."
            ),
        },
    )
    assert analysis_res.status_code == 201, analysis_res.text
    data = analysis_res.json()

    assert 0 <= data["ats_score"] <= 100
    assert data["ats_score"] >= 65
    assert data["readiness_category"] in {"High Potential", "Moderate Potential", "Low Potential"}
    assert len(data["section_analysis"]) == 14
    assert len(data["skills"]) > 0
    assert len(data["recommendations"]) > 0

    # Verify history & dashboard
    history = client.get("/api/v1/analysis/history", headers=headers)
    assert history.status_code == 200
    assert len(history.json()) == 1

    dashboard = client.get("/api/v1/analysis/dashboard", headers=headers)
    assert dashboard.status_code == 200
    assert dashboard.json()["total_resumes_analyzed"] == 1
    assert dashboard.json()["latest_ats_score"] == data["ats_score"]

    # Verify PDF report download
    report = client.get(f"/api/v1/reports/{data['id']}/download", headers=headers)
    assert report.status_code == 200
    assert report.headers["content-type"] == "application/pdf"
    assert report.content.startswith(b"%PDF")

    # Verify authorization isolation (user 2 cannot access user 1's analysis or resume)
    token2 = _register_and_login(client, "other@example.com", "Other User")
    headers2 = {"Authorization": f"Bearer {token2}"}
    assert client.get(f"/api/v1/analysis/{data['id']}", headers=headers2).status_code == 404
    assert client.get(f"/api/v1/resumes/{resume_id}", headers=headers2).status_code == 404


def test_security_jwt_and_pbkdf2_fallback(monkeypatch):
    from app.core import security

    token = security.create_access_token("42")
    decoded = security.decode_access_token(token)
    assert decoded is not None
    assert decoded["sub"] == "42"
    assert security.decode_access_token(token + "tampered") is None

    monkeypatch.setattr(security, "_bcrypt", None)
    pw_hash = security.hash_password("MySecretPass123!")
    assert pw_hash.startswith("pbkdf2_sha256$")
    assert security.verify_password("MySecretPass123!", pw_hash) is True
    assert security.verify_password("WrongPass", pw_hash) is False


def test_pure_python_tfidf_fallback(monkeypatch):
    from app.ai_engine import job_matcher

    monkeypatch.setattr(job_matcher, "_HAS_SKLEARN", False)
    score = job_matcher.compute_tfidf_similarity(
        "Python developer skilled in FastAPI, MySQL, REST APIs, and Docker",
        "Looking for a Python developer with FastAPI and MySQL experience",
    )
    assert score > 20.0
    assert job_matcher.compute_tfidf_similarity("", "Python") == 0.0


def test_portable_relative_paths_and_resume_cleanup(client: TestClient, tmp_path):
    from pathlib import Path
    from app.core import config
    from app.models.resume import Resume
    from app.services.resume_service import ResumeService

    # Relative SQLite URL resolves against BASE_DIR regardless of working directory
    resolved_db = config.Settings._normalize_database_url("sqlite:///./careerpath.db")
    assert resolved_db == f"sqlite:///{(config.BASE_DIR / 'careerpath.db').as_posix()}"
    assert config.Settings._normalize_database_url("postgresql://u:p@host:5432/db") == "postgresql+psycopg://u:p@host:5432/db"

    token = _register_and_login(client, "portable@example.com")
    headers = {"Authorization": f"Bearer {token}"}

    upload = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("cv.txt", SAMPLE_RESUME_TEXT.encode("utf-8"), "text/plain")},
    )
    assert upload.status_code == 201
    resume_id = upload.json()["id"]

    # Check stored file exists inside tmp_path/uploads and relative path has no absolute prefix
    uploaded_files = list((tmp_path / "uploads").rglob("*.txt"))
    assert len(uploaded_files) == 1
    rel_stored = ResumeService._to_portable_storage_path(uploaded_files[0])
    assert not Path(rel_stored).is_absolute()
    assert "\\" not in rel_stored

    # Legacy absolute path from another device still resolves cleanly to current upload_path
    legacy_resume = Resume(
        user_id=upload.json()["user_id"],
        stored_filename=uploaded_files[0].name,
        file_path=f"C:\\OldDevice\\backend\\app\\storage\\resumes\\{upload.json()['user_id']}\\{uploaded_files[0].name}",
    )
    assert ResumeService._resolve_resume_file_path(legacy_resume) == uploaded_files[0]

    del_res = client.delete(f"/api/v1/resumes/{resume_id}", headers=headers)
    assert del_res.status_code == 204
    assert not uploaded_files[0].exists()
