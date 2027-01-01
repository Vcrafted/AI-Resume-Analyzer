import unittest
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile
from unittest.mock import patch

from docx import Document

from resume_analyzer.extractor import ResumeExtractionError, extract_resume_text


class ExtractResumeTextTests(unittest.TestCase):
    def test_extracts_docx_paragraphs_and_table_cells(self):
        document = Document()
        document.add_paragraph("Python developer")
        table = document.add_table(rows=1, cols=2)
        table.cell(0, 0).text = "Data analysis"
        table.cell(0, 1).text = "Teamwork"
        output = BytesIO()
        document.save(output)

        text = extract_resume_text("resume.docx", output.getvalue())

        self.assertIn("Python developer", text)
        self.assertIn("Data analysis\tTeamwork", text)

    @patch("resume_analyzer.extractor.PdfReader")
    def test_extracts_pdf_text_from_pages(self, pdf_reader):
        pdf_reader.return_value.is_encrypted = False
        pdf_reader.return_value.pages = [
            type("Page", (), {"extract_text": lambda self: "Page one"})(),
            type("Page", (), {"extract_text": lambda self: "Page two"})(),
        ]

        text = extract_resume_text("resume.PDF", b"pdf bytes")

        self.assertEqual(text, "Page one\nPage two")

    def test_rejects_unsupported_file_types(self):
        with self.assertRaisesRegex(ResumeExtractionError, "PDF or DOCX"):
            extract_resume_text("resume.txt", b"some text")

    def test_rejects_empty_file(self):
        with self.assertRaisesRegex(ResumeExtractionError, "file is empty"):
            extract_resume_text("resume.docx", b"")

    def test_rejects_files_with_no_extractable_text(self):
        with patch("resume_analyzer.extractor.PdfReader") as pdf_reader:
            pdf_reader.return_value.is_encrypted = False
            pdf_reader.return_value.pages = [
                type("Page", (), {"extract_text": lambda self: None})()
            ]

            with self.assertRaisesRegex(ResumeExtractionError, "readable text"):
                extract_resume_text("scan.pdf", b"pdf bytes")

    def test_rejects_password_protected_pdf(self):
        with patch("resume_analyzer.extractor.PdfReader") as pdf_reader:
            pdf_reader.return_value.is_encrypted = True

            with self.assertRaisesRegex(ResumeExtractionError, "password-protected"):
                extract_resume_text("locked.pdf", b"pdf bytes")

    def test_reports_invalid_docx_with_a_friendly_error(self):
        with self.assertRaisesRegex(ResumeExtractionError, "valid Word document"):
            extract_resume_text("broken.docx", b"not a docx")

    def test_reports_malformed_docx_xml_with_a_friendly_error(self):
        original = BytesIO()
        Document().save(original)
        broken = BytesIO()
        with ZipFile(BytesIO(original.getvalue())) as source:
            with ZipFile(broken, "w", ZIP_DEFLATED) as destination:
                for item in source.infolist():
                    content = (
                        b"<broken"
                        if item.filename == "word/document.xml"
                        else source.read(item.filename)
                    )
                    destination.writestr(item, content)

        with self.assertRaisesRegex(ResumeExtractionError, "valid Word document"):
            extract_resume_text("broken.docx", broken.getvalue())


if __name__ == "__main__":
    unittest.main()
