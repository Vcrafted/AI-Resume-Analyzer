"""Streamlit entry point for resume and job description comparison."""

import streamlit as st

from resume_analyzer.comparison import compare_resume_to_job
from resume_analyzer.extractor import ResumeExtractionError, extract_resume_text


st.set_page_config(page_title="Resume Analyzer", page_icon="📄", layout="wide")

st.title("Resume Analyzer")
st.caption("Compare your resume with a job description.")

with st.container(border=True):
    st.subheader("1. Upload your resume")
    uploaded_file = st.file_uploader(
        "Choose a PDF or DOCX file",
        type=["pdf", "docx"],
        help="Your resume is processed in memory and is not saved by this app.",
        key="resume_upload",
    )

resume_text = None
if uploaded_file is not None:
    try:
        resume_text = extract_resume_text(
            uploaded_file.name,
            uploaded_file.getvalue(),
        )
    except ResumeExtractionError as error:
        st.error(str(error))
    else:
        st.success("Resume text extracted successfully.")
        st.text_area(
            "Extracted resume text",
            value=resume_text,
            height=260,
            disabled=True,
        )

st.subheader("2. Add a job description")
job_description_source = st.segmented_control(
    "Choose how to provide the job description",
    options=["Paste text", "Upload a file"],
    default="Paste text",
    key="job_description_source",
    width="stretch",
)

job_description_text = None
if job_description_source == "Paste text":
    pasted_job_description = st.text_area(
        "Paste the complete job description",
        height=280,
        placeholder="Paste the job description here...",
        key="job_description_text",
    )
    if pasted_job_description and pasted_job_description.strip():
        job_description_text = pasted_job_description.strip()
elif job_description_source == "Upload a file":
    job_file = st.file_uploader(
        "Choose a PDF or DOCX job description",
        type=["pdf", "docx"],
        help="The uploaded job description is processed in memory.",
        key="job_description_upload",
    )
    if job_file is not None:
        try:
            job_description_text = extract_resume_text(
                job_file.name,
                job_file.getvalue(),
            )
        except ResumeExtractionError as error:
            st.error(f"Could not read the job description: {error}")
        else:
            st.success("Job description text extracted successfully.")
            st.text_area(
                "Extracted job description text",
                value=job_description_text,
                height=220,
                disabled=True,
            )

if resume_text and job_description_text:
    st.subheader("3. Resume and job description comparison")
    st.caption(
        "This is a simple exact-word comparison. It does not use AI or calculate "
        "an ATS score."
    )
    matching_terms, missing_terms = compare_resume_to_job(
        resume_text,
        job_description_text,
    )

    matching_column, missing_column = st.columns(2)
    with matching_column:
        with st.container(border=True):
            st.markdown("**Terms found in both**")
            if matching_terms:
                st.write(", ".join(matching_terms))
            else:
                st.write("No matching terms found.")

    with missing_column:
        with st.container(border=True):
            st.markdown("**Job description terms not found in the resume**")
            if missing_terms:
                st.write(", ".join(missing_terms))
            else:
                st.write("All checked terms were found in the resume.")
