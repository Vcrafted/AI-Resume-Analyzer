# AI Resume Analyzer

[Open the live app](https://ai-resume-analyzer-no9nuosi8uhemv3auaxsvh.streamlit.app/)

This project is being built one feature at a time. It uploads a PDF or DOCX
resume and lets you provide a job description either by pasting text or
uploading a PDF or DOCX. It extracts the text and shows an exact-word
comparison: terms found in both documents and terms in the job description
that were not found in the resume.

The comparison is local and simple. It does not use AI or calculate an ATS
score.

## Project files

- `app.py` is the Streamlit page for uploading a resume, entering a job description, and viewing the comparison.
- `resume_analyzer/extractor.py` contains the PDF and DOCX text extraction code.
- `resume_analyzer/comparison.py` compares distinctive words in the two texts.
- `tests/` checks extraction, comparison, and the upload flows.
- `requirements.txt` lists the Python packages used by this milestone.

## Set up and run

1. Install Python 3.10 or newer.
2. Open a terminal in the project folder.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install the packages:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Start the app:

   ```powershell
   streamlit run app.py
   ```

Streamlit opens the page in your browser. The app reads both uploaded files
from memory and does not write resumes or job descriptions to disk or send them
to an external service.

## Test this milestone

Run the automated extraction tests with:

```powershell
python -m unittest discover -s tests
```

Manual checks:

1. Upload a PDF that contains selectable text and confirm the text appears.
2. Paste a job description and confirm matching and missing terms appear.
3. Switch to file upload, upload a DOCX or PDF job description, and confirm the
   extracted text and comparison appear.
4. Try an empty, damaged, password-protected, or scanned PDF and check the
   message explains what to do.
5. Try a file that is not PDF or DOCX and confirm it is rejected.
