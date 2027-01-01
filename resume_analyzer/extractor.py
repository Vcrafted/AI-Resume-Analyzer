"""Extract readable text from uploaded PDF and DOCX resumes."""

from io import BytesIO
from pathlib import PurePath
from zipfile import BadZipFile

from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from lxml.etree import XMLSyntaxError
from pypdf import PdfReader
from pypdf.errors import PdfReadError


class ResumeExtractionError(Exception):
    """An expected problem while reading an uploaded resume."""


def extract_resume_text(file_name: str, file_bytes: bytes) -> str:
    """Return text from a PDF or DOCX held in memory."""
    extension = PurePath(file_name).suffix.lower()
    if extension not in {".pdf", ".docx"}:
        raise ResumeExtractionError("Please upload a PDF or DOCX file.")
    if not file_bytes:
        raise ResumeExtractionError("This file is empty. Choose a different resume.")

    if extension == ".pdf":
        text = _extract_pdf_text(file_bytes)
    else:
        text = _extract_docx_text(file_bytes)

    cleaned_text = text.strip()
    if not cleaned_text:
        raise ResumeExtractionError(
            "We couldn't find readable text in this file. "
            "If it is a scanned PDF, try a text-based PDF instead."
        )
    return cleaned_text


def _extract_pdf_text(file_bytes: bytes) -> str:
    try:
        reader = PdfReader(BytesIO(file_bytes))
        if reader.is_encrypted:
            raise ResumeExtractionError(
                "This PDF is password-protected. Please upload an unlocked copy."
            )
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except ResumeExtractionError:
        raise
    except (PdfReadError, OSError, ValueError) as error:
        raise ResumeExtractionError(
            "We couldn't read this PDF. Check that it is a valid, unprotected PDF."
        ) from error


def _extract_docx_text(file_bytes: bytes) -> str:
    try:
        document = Document(BytesIO(file_bytes))
        parts = [paragraph.text for paragraph in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                parts.append("\t".join(cell.text for cell in row.cells))
        return "\n".join(parts)
    except (
        BadZipFile,
        KeyError,
        PackageNotFoundError,
        OSError,
        ValueError,
        XMLSyntaxError,
    ) as error:
        raise ResumeExtractionError(
            "We couldn't read this DOCX file. Check that it is a valid Word document."
        ) from error
