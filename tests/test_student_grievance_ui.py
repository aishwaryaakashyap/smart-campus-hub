from pathlib import Path
import unittest


class StudentGrievanceUITests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.template = (
            Path(__file__).resolve().parents[1]
            / "templates"
            / "student_dashboard.html"
        ).read_text()

    def test_submission_form_exists(self):
        self.assertIn(
            "function renderGrievanceSubmissionForm(",
            self.template
        )
        self.assertIn(
            "Submit a New Grievance",
            self.template
        )

    def test_submission_form_is_rendered(self):
        self.assertIn(
            "renderGrievanceSubmissionForm(content);",
            self.template
        )

    def test_category_endpoint_exists(self):
        self.assertIn(
            '"/api/grievances/categories"',
            self.template
        )

    def test_submission_uses_post_and_csrf(self):
        section = self.template.split(
            "async function renderGrievanceSubmissionForm("
        )[1].split(
            "async function renderStudentGrievances("
        )[0]

        self.assertIn('fetch("/api/grievances/"', section)
        self.assertIn('method: "POST"', section)
        self.assertIn('"X-CSRFToken": csrfToken', section)

    def test_grievance_history_is_preserved(self):
        self.assertIn("Grievance History", self.template)
        self.assertIn(
            '"/api/grievances/mine"',
            self.template
        )

    def test_history_refreshes_after_submission(self):
        section = self.template.split(
            "async function renderGrievanceSubmissionForm("
        )[1].split(
            "async function renderStudentGrievances("
        )[0]

        self.assertIn(
            'await loadSection("grievances")',
            section
        )
