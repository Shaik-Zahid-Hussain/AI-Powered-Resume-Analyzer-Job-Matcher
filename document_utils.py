from pathlib import Path


ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


class DocumentExtractionError(ValueError):
    pass


def is_allowed_file(filename):
    return Path(filename or "").suffix.lower() in ALLOWED_EXTENSIONS


def extract_text_from_upload(upload):
    filename = getattr(upload, "filename", "")
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise DocumentExtractionError("Please upload a PDF, DOCX, or TXT file.")

    if suffix == ".txt":
        data = upload.read()
        return data.decode("utf-8", errors="ignore")

    if suffix == ".pdf":
        return _extract_pdf(upload)

    if suffix == ".docx":
        return _extract_docx(upload)

    raise DocumentExtractionError("Unsupported file type.")


def _extract_pdf(upload):
    try:
        import fitz
    except ImportError as exc:
        raise DocumentExtractionError("PDF support requires PyMuPDF. Run pip install -r requirements.txt.") from exc

    try:
        data = upload.read()
        with fitz.open(stream=data, filetype="pdf") as document:
            return "\n".join(page.get_text() for page in document)
    except Exception as exc:
        raise DocumentExtractionError("Could not read this PDF file.") from exc


def _extract_docx(upload):
    try:
        from docx import Document
    except ImportError as exc:
        raise DocumentExtractionError("DOCX support requires python-docx. Run pip install -r requirements.txt.") from exc

    try:
        document = Document(upload)
        return "\n".join(paragraph.text for paragraph in document.paragraphs)
    except Exception as exc:
        raise DocumentExtractionError("Could not read this DOCX file.") from exc
