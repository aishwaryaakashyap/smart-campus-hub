from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

STUDENT = (
    ROOT / "templates/student_dashboard.html"
).read_text()

ADVISOR = (
    ROOT / "templates/advisor_dashboard.html"
).read_text()


def test_student_skill_gap_navigation_and_card():
    assert STUDENT.count(
        "loadSection('skill_gap')"
    ) == 2


def test_student_skill_gap_section_loader():
    assert 'if (section === "skill_gap")' in STUDENT
    assert "await loadSkillGap(content);" in STUDENT


def test_student_skill_gap_interface():
    assert "async function loadSkillGap(" in STUDENT
    assert '"/api/skill-gap/"' in STUDENT
    assert 'request("/api/drives/")' in STUDENT


def test_student_skill_gap_result_fields():
    for field in [
        "required_skills",
        "matched_skills",
        "missing_skills",
        "match_percentage",
        "learning_priorities"
    ]:
        assert field in STUDENT


def test_advisor_logout_button():
    assert 'id="advisorLogoutButton"' in ADVISOR
    assert 'onclick="advisorLogout()"' in ADVISOR


def test_advisor_logout_api():
    assert "async function advisorLogout()" in ADVISOR
    assert '"/api/auth/logout"' in ADVISOR
    assert '"X-CSRFToken"' in ADVISOR
    assert '"/api/auth/login-page"' in ADVISOR
