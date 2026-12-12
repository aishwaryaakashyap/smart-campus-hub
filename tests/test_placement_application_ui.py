from datetime import datetime, timezone, timedelta
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from routes.application import get_drive_availability_error


class PlacementDeadlineTests(unittest.TestCase):

    def setUp(self):
        self.now = datetime(
            2026, 12, 12, 12, 0,
            tzinfo=timezone(timedelta(hours=5, minutes=30))
        )
        self.today = self.now.date()

        patcher = patch("routes.application.datetime")
        clock = patcher.start()
        self.addCleanup(patcher.stop)
        clock.now.return_value = self.now

    def check_drive(self, status, deadline):
        drive = SimpleNamespace(
            status=status,
            application_deadline=deadline
        )
        return get_drive_availability_error(drive)

    def test_future_deadline(self):
        self.assertIsNone(
            self.check_drive(
                "Open", self.today + timedelta(days=1)
            )
        )

    def test_deadline_today(self):
        self.assertIsNone(
            self.check_drive("Open", self.today)
        )

    def test_expired_deadline(self):
        self.assertEqual(
            self.check_drive(
                "Open", self.today - timedelta(days=1)
            ),
            "The application deadline has passed"
        )

    def test_closed_drive(self):
        self.assertEqual(
            self.check_drive("Closed", None),
            "This placement drive is closed"
        )

    def test_open_drive_without_deadline(self):
        self.assertIsNone(
            self.check_drive("Open", None)
        )


class PlacementApplicationUITests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.template = (
            Path(__file__).resolve().parents[1]
            / "templates"
            / "student_dashboard.html"
        ).read_text()

    def test_application_actions_initialized(self):
        self.assertIn(
            "initializePlacementActions(grid);",
            self.template
        )

    def test_apply_button_exists(self):
        self.assertIn("Apply Now", self.template)

    def test_eligibility_endpoint(self):
        self.assertIn(
            "/api/applications/check-eligibility/",
            self.template
        )

    def test_application_submission(self):
        section = self.template.split(
            "async function initializePlacementActions(grid)"
        )[1].split(
            "function renderPlacementDrives("
        )[0]

        self.assertIn('"/api/applications/"', section)
        self.assertIn('method: "POST"', section)
        self.assertIn('"X-CSRFToken": csrfToken', section)

    def test_duplicate_application_protection(self):
        section = self.template.split(
            "async function initializePlacementActions(grid)"
        )[1].split(
            "function renderPlacementDrives("
        )[0]

        self.assertNotIn(
            'button.textContent = "Already Applied"',
            section
        )

        self.assertIn(
            "response.status === 409",
            section
        )

        self.assertIn(
            "applications.get(driveId)",
            section
        )

        self.assertIn(
            'button.textContent = "Apply Now"',
            section
        )

    def test_application_history_navigation(self):
        self.assertIn(
            'loadSection("applications")',
            self.template
        )
