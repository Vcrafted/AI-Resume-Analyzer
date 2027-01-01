import unittest
from io import BytesIO
from pathlib import Path

from docx import Document
from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def create_docx(text: str) -> bytes:
    document = Document()
    document.add_paragraph(text)
    output = BytesIO()
    document.save(output)
    return output.getvalue()


class ResumeAnalyzerAppTests(unittest.TestCase):
    def test_pasted_job_description_is_compared_with_uploaded_resume(self):
        app = AppTest.from_file(str(APP_PATH)).run(timeout=10)
        app.file_uploader(key="resume_upload").upload(
            "resume.docx",
            create_docx("Python developer with cloud experience"),
        ).run()
        app.text_area(key="job_description_text").set_value(
            "Looking for Python and SQL experience"
        ).run()

        self.assertFalse(app.exception)
        self.assertTrue(
            any("python" in element.value for element in app.markdown)
        )
        self.assertTrue(any("sql" in element.value for element in app.markdown))

    def test_uploaded_job_description_is_compared_with_uploaded_resume(self):
        app = AppTest.from_file(str(APP_PATH)).run(timeout=10)
        app.file_uploader(key="resume_upload").upload(
            "resume.docx",
            create_docx("Python developer"),
        ).run()
        app.segmented_control(key="job_description_source").set_value(
            "Upload a file"
        ).run()
        app.file_uploader(key="job_description_upload").upload(
            "job.docx",
            create_docx("Python and SQL developer"),
        ).run()

        self.assertFalse(app.exception)
        self.assertTrue(any("python" in element.value for element in app.markdown))
        self.assertTrue(any("sql" in element.value for element in app.markdown))


if __name__ == "__main__":
    unittest.main()
