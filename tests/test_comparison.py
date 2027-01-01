import unittest

from resume_analyzer.comparison import compare_resume_to_job


class CompareResumeToJobTests(unittest.TestCase):
    def test_returns_matching_and_missing_terms_without_common_words(self):
        matching, missing = compare_resume_to_job(
            "Python developer with cloud experience",
            "We need a Python engineer with SQL and cloud experience",
        )

        self.assertEqual(matching, ["python", "cloud", "experience"])
        self.assertEqual(missing, ["engineer", "sql"])

    def test_matching_is_case_insensitive_and_terms_are_not_repeated(self):
        matching, missing = compare_resume_to_job(
            "Python python PYTHON",
            "Python and Python skills",
        )

        self.assertEqual(matching, ["python"])
        self.assertEqual(missing, ["skills"])


if __name__ == "__main__":
    unittest.main()
