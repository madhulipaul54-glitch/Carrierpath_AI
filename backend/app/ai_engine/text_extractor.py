from io import BytesIO
from pathlib import Path
from typing import Tuple
import xml.etree.ElementTree as ET
import zipfile

from app.ai_engine.ocr_engine import (
    ResumeExtractionError,
    extract_text_from_image_bytes,
    extract_text_from_image_path,
)


def extract_text_from_pdf(file_path: Path) -> Tuple[str, str]:
    """Extract text from PDF using PyMuPDF (with OCR fallback), or pure-Python pypdf."""
    pdf_bytes = file_path.read_bytes()

    try:
        import pymupdf  # type: ignore
    except (ImportError, OSError):
        pymupdf = None

    if pymupdf is not None:
        try:
            doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        except Exception as exc:
            raise ResumeExtractionError(
                "Unable to open PDF file. The file may be corrupted or password-protected."
            ) from exc

        try:
            if doc.needs_pass:
                raise ResumeExtractionError(
                    "This PDF is password-protected. Please upload an unlocked PDF."
                )

            pages_text = [page.get_text("text") or "" for page in doc]
            combined = "\n".join(pages_text).strip()
            if len(combined) >= 40:
                return combined, "pymupdf"

            # Fallback to OCR if PDF appears to be image-based / scanned
            ocr_pages = []
            for page in doc[:5]:
                pix = page.get_pixmap(dpi=200)
                img_bytes = pix.tobytes("png")
                ocr_pages.append(extract_text_from_image_bytes(img_bytes))
            ocr_combined = "\n".join(part for part in ocr_pages if part).strip()
            if ocr_combined:
                return ocr_combined, "pymupdf+tesseract-ocr"

            raise ResumeExtractionError(
                "No readable text was found inside the PDF file."
            )
        finally:
            doc.close()

    # Pure-Python fallback when PyMuPDF C-extension is blocked by OS policy
    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(BytesIO(pdf_bytes))
        if reader.is_encrypted:
            raise ResumeExtractionError(
                "This PDF is password-protected. Please upload an unlocked PDF."
            )
        combined = "\n".join((page.extract_text() or "") for page in reader.pages).strip()
        if not combined:
            raise ResumeExtractionError("No readable text was found inside the PDF file.")
        return combined, "pypdf"
    except ResumeExtractionError:
        raise
    except Exception as exc:
        raise ResumeExtractionError(
            "Unable to open PDF file. The file may be corrupted or unsupported."
        ) from exc


def extract_text_from_docx(file_path: Path) -> Tuple[str, str]:
    """Extract text from DOCX paragraphs and tables, with stdlib XML fallback."""
    try:
        import docx  # type: ignore

        try:
            document = docx.Document(str(file_path))
        except Exception as exc:
            raise ResumeExtractionError(
                "Unable to read DOCX file. The document may be corrupted or invalid."
            ) from exc

        chunks = []
        for paragraph in document.paragraphs:
            text = paragraph.text.strip()
            if text:
                chunks.append(text)

        for table in document.tables:
            for row in table.rows:
                row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_cells:
                    chunks.append(" | ".join(dict.fromkeys(row_cells)))

        combined = "\n".join(chunks).strip()
        if not combined:
            raise ResumeExtractionError("No readable text was found inside the DOCX file.")
        return combined, "python-docx"
    except ImportError:
        # Pure-Python stdlib fallback if lxml C-extension is unavailable
        try:
            with zipfile.ZipFile(file_path, "r") as zf:
                if "word/document.xml" not in zf.namelist():
                    raise ResumeExtractionError(
                        "Unable to read DOCX file. Missing word/document.xml."
                    )
                xml_bytes = zf.read("word/document.xml")
        except ResumeExtractionError:
            raise
        except Exception as exc:
            raise ResumeExtractionError(
                "Unable to read DOCX file. The document may be corrupted or invalid."
            ) from exc

        root = ET.fromstring(xml_bytes)
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        paragraphs = []
        for p in root.findall(".//w:p", ns):
            texts = [t.text for t in p.findall(".//w:t", ns) if t.text]
            line = "".join(texts).strip()
            if line:
                paragraphs.append(line)

        combined = "\n".join(paragraphs).strip()
        if not combined:
            raise ResumeExtractionError("No readable text was found inside the DOCX file.")
        return combined, "python-docx"


def extract_text_from_txt(file_path: Path) -> Tuple[str, str]:
    """Extract text from TXT file with encoding fallbacks."""
    raw = file_path.read_bytes()
    for encoding in ("utf-8", "utf-8-sig", "cp1252", "latin-1"):
        try:
            text = raw.decode(encoding).strip()
            if not text:
                raise ResumeExtractionError("The uploaded TXT file contains no text.")
            return text, "plain-text"
        except UnicodeDecodeError:
            continue

    raise ResumeExtractionError("Unable to decode TXT file with supported encodings.")


def extract_resume_text(file_path: Path, file_type: str) -> Tuple[str, str]:
    """Dispatch resume text extraction based on file extension."""
    fmt = file_type.lower().lstrip(".")
    if fmt == "pdf":
        return extract_text_from_pdf(file_path)
    if fmt == "docx":
        return extract_text_from_docx(file_path)
    if fmt == "txt":
        return extract_text_from_txt(file_path)
    if fmt in {"jpg", "jpeg"}:
        text = extract_text_from_image_path(file_path)
        if len(text.strip()) < 15:
            raise ResumeExtractionError(
                "OCR could not extract sufficient readable text from the uploaded image. "
                "Please upload a clearer, higher-resolution JPG/JPEG or a PDF/DOCX file."
            )
        return text, "tesseract-ocr"

    raise ResumeExtractionError(f"Unsupported file format: {file_type}")
