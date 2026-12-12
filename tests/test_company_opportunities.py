import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from app import app


class CompanyOpportunitiesTests(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()
        self.root = Path(__file__).resolve().parents[1]

    def test_company_listing_returns_website_and_description(self):
        company = SimpleNamespace(
            id=4,
            name="Dell",
            industry="Information Technology",
            description="Technology company",
            website="https://www.dell.com",
            location="Bengaluru"
        )

        with self.client.session_transaction() as session:
            session["user_id"] = 1
            session["role"] = "student"

        with patch("routes.company.Company") as model:
            model.query.all.return_value = [company]

            response = self.client.get("/api/companies/")

        self.assertEqual(response.status_code, 200)

        result = response.get_json()[0]

        self.assertEqual(result["name"], "Dell")
        self.assertEqual(
            result["website"],
            "https://www.dell.com"
        )
        self.assertEqual(
            result["description"],
            "Technology company"
        )

    def test_empty_company_listing(self):
        with self.client.session_transaction() as session:
            session["user_id"] = 1
            session["role"] = "student"

        with patch("routes.company.Company") as model:
            model.query.all.return_value = []

            response = self.client.get("/api/companies/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), [])

    def test_student_dashboard_company_section(self):
        template = (
            self.root / "templates" / "student_dashboard.html"
        ).read_text()

        self.assertIn("Company Opportunities", template)
        self.assertIn("loadSection('companies')", template)
        self.assertIn(
            'companies: "/api/companies/"',
            template
        )
        self.assertIn(
            "renderCompanies(content, data);",
            template
        )

    def test_external_link_safety_structure(self):
        template = (
            self.root / "templates" / "student_dashboard.html"
        ).read_text()

        self.assertIn("getSafeCompanyURL", template)
        self.assertIn(
            '["https:", "http:"]',
            template
        )
        self.assertIn(
            'link.rel = "noopener noreferrer"',
            template
        )
        self.assertIn("link.href = safeURL", template)

    def test_coordinator_refreshes_company_dropdown(self):
        template = (
            self.root
            / "templates"
            / "coordinator_dashboard.html"
        ).read_text()

        self.assertGreaterEqual(
            template.count(
                "await loadCompanies();"
                + chr(10)
                + "          await loadDriveCompanies();"
            ),
            2
        )


if __name__ == "__main__":
    unittest.main()
