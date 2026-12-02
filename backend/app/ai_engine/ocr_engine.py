import os
import shutil
from pathlib import Path
from typing import Any, Optional

from app.core.config import settings


class ResumeExtractionError(Exception):
    """Raised when a resume file cannot be read or parsed."""
    pass


def _resolve_tesseract_cmd() -> Optional[str]:
    """Find Tesseract OCR executable from config, PATH, or common OS install paths."""
    if settings.TESSERACT_CMD and Path(settings.TESSERACT_CMD).exists():
        return settings.TESSERACT_CMD

    which_path = shutil.which("tesseract")
    if which_path:
        return which_path

    if os.name == "nt":
        common_windows_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Programs\Tesseract-OCR\tesseract.exe"),
        ]
        for candidate in common_windows_paths:
            if candidate and Path(candidate).exists():
                return candidate
    return None


def _load_pillow():
    try:
        from PIL import Image, ImageFilter, ImageOps, UnidentifiedImageError
        return Image, ImageOps, ImageFilter, UnidentifiedImageError
    except (ImportError, OSError) as exc:
        raise ResumeExtractionError(
            "Pillow image library could not be loaded on this system. "
            "Please upload your resume in PDF, DOCX, or TXT format."
        ) from exc


def preprocess_image_for_ocr(image: Any) -> Any:
    """Enhance image readability for OCR (RGB->L, upscale small images, autocontrast, sharpen)."""
    Image, ImageOps, ImageFilter, _ = _load_pillow()
    img = ImageOps.exif_transpose(image)
    if img.mode != "L":
        img = img.convert("L")

    width, height = img.size
    if width < 1000:
        scale = min(2.0, 1000.0 / max(width, 1))
        img = img.resize((int(width * scale), int(height * scale)), Image.Resampling.LANCZOS)
    elif max(width, height) > 1600:
        scale = 1600.0 / max(width, height)
        img = img.resize((int(width * scale), int(height * scale)), Image.Resampling.LANCZOS)

    img = ImageOps.autocontrast(img, cutoff=1)
    img = img.filter(ImageFilter.SHARPEN)
    return img


def extract_text_from_image_bytes(image_bytes: bytes) -> str:
    """Run Tesseract OCR on raw image bytes (JPG/JPEG/PNG)."""
    Image, _, _, UnidentifiedImageError = _load_pillow()
    try:
        from io import BytesIO
        with Image.open(BytesIO(image_bytes)) as img:
            img.verify()
        with Image.open(BytesIO(image_bytes)) as img:
            processed = preprocess_image_for_ocr(img)
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ResumeExtractionError(
            "Unable to read image file. The JPG/JPEG file may be corrupted or invalid."
        ) from exc

    return run_tesseract_on_image(processed)


def extract_text_from_image_path(file_path: Path) -> str:
    """Run Tesseract OCR on an image file on disk."""
    Image, _, _, UnidentifiedImageError = _load_pillow()
    try:
        with Image.open(file_path) as img:
            img.verify()
        with Image.open(file_path) as img:
            processed = preprocess_image_for_ocr(img)
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ResumeExtractionError(
            "Unable to read image file. The JPG/JPEG file may be corrupted or invalid."
        ) from exc

    return run_tesseract_on_image(processed)


_RAPIDOCR_ENGINE: Any = None


def _get_rapidocr_engine() -> Any:
    """Lazily initialize and cache the self-contained RapidOCR engine."""
    global _RAPIDOCR_ENGINE
    if _RAPIDOCR_ENGINE is None:
        from rapidocr_onnxruntime import RapidOCR

        _RAPIDOCR_ENGINE = RapidOCR()
    return _RAPIDOCR_ENGINE


def _run_rapidocr_on_image(image: Any) -> str:
    """Run built-in RapidOCR (ONNX) on a PIL Image without requiring Tesseract OS install."""
    try:
        import numpy as np

        engine = _get_rapidocr_engine()
        rgb_image = image.convert("RGB") if getattr(image, "mode", None) != "RGB" else image
        result, _ = engine(np.array(rgb_image))
    except Exception as exc:
        raise ResumeExtractionError(
            "OCR failed: Tesseract is not installed and built-in RapidOCR could not run "
            f"({exc}). Please upload your resume in PDF, DOCX, or TXT format."
        ) from exc

    if not result:
        return ""
    lines = [str(item[1]).strip() for item in result if len(item) >= 2 and str(item[1]).strip()]
    return "\n".join(lines).strip()


def run_tesseract_on_image(image: Any) -> str:
    """Execute pytesseract on a preprocessed PIL Image, falling back to built-in RapidOCR."""
    try:
        import pytesseract
    except (ImportError, OSError):
        return _run_rapidocr_on_image(image)

    tesseract_cmd = _resolve_tesseract_cmd()
    if tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    try:
        text = pytesseract.image_to_string(image, config="--psm 6")
        return (text or "").strip()
    except pytesseract.TesseractNotFoundError:
        return _run_rapidocr_on_image(image)
    except Exception as exc:
        raise ResumeExtractionError(f"OCR processing failed: {exc}") from exc
