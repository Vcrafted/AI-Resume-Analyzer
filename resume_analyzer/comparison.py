"""Compare resume and job description text using exact word matches."""

import re


_COMMON_WORDS = {
    "about",
    "across",
    "also",
    "and",
    "are",
    "as",
    "be",
    "by",
    "can",
    "do",
    "for",
    "from",
    "have",
    "in",
    "is",
    "it",
    "need",
    "of",
    "on",
    "or",
    "our",
    "that",
    "the",
    "their",
    "this",
    "to",
    "we",
    "with",
    "you",
    "your",
}


def _distinctive_terms(text: str) -> list[str]:
    terms = re.findall(r"[a-z0-9+#.]+", text.casefold())
    return list(
        dict.fromkeys(
            term
            for term in terms
            if (len(term) >= 3 or term in {"c#", "c++", "r"})
            and term not in _COMMON_WORDS
        )
    )


def compare_resume_to_job(
    resume_text: str,
    job_description_text: str,
) -> tuple[list[str], list[str]]:
    """Return matching terms and job-description terms absent from the resume."""
    resume_terms = set(_distinctive_terms(resume_text))
    job_terms = _distinctive_terms(job_description_text)

    matching_terms = [term for term in job_terms if term in resume_terms]
    missing_terms = [term for term in job_terms if term not in resume_terms]
    return matching_terms, missing_terms
