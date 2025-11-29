# test_autofillForm.py
import io
import pytest
from unittest.mock import patch, MagicMock

from autofillForm import AutofillFormService


# ------------------------
# Fixtures
# ------------------------

@pytest.fixture
def service():
    return AutofillFormService()


@pytest.fixture
def sample_pdf_text():
    # First non-empty line is the name (used by _parse_personal_info)
    return (
        "John Doe\n"
        "john@example.com\n"
        "+1 555-123-4567\n\n"
        "EDUCATION\n"
        "B.Tech in Computer Science at IIT Delhi, 2020\n\n"
        "SKILLS\n"
        "Python, SQL, Machine Learning\n\n"
        "EXPERIENCE\n"
        "Software Engineer at Google - 2020 - 2023\n"
        "- Built scalable APIs\n\n"
        "PROJECTS\n"
        "Resume Parser: Built a PDF parser\n"
        "Chatbot\n"
    )


@pytest.fixture
def mock_pdfplumber(sample_pdf_text):
    """Return a mocked pdfplumber PDF object with one page."""
    mock_pdf = MagicMock()
    page = MagicMock()
    page.extract_text.return_value = sample_pdf_text
    mock_pdf.pages = [page]
    return mock_pdf


# ------------------------
# parse_resume_with_va_api tests
# ------------------------

def test_parse_resume_with_va_api_success(service, mock_pdfplumber):
    pdf_bytes = b"fakepdf"
    with patch("pdfplumber.open", return_value=mock_pdfplumber):
        result = service.parse_resume_with_va_api(pdf_bytes)

    assert result["success"] is True
    structured = result["structured_data"]
    # personal_info
    assert structured["personal_info"]["name"] == "John Doe"
    assert structured["personal_info"]["email"] == "john@example.com"
    assert "+1 555" in structured["personal_info"]["phone"]
    # education
    assert structured["education"], "Education should not be empty"
    assert any("B.Tech" in edu.get("program", "") for edu in structured["education"])
    # skills
    assert "Python" in structured["skills"]
    # experience
    assert structured["professional_experience"]
    assert any("Google" in exp.get("organization", "") for exp in structured["professional_experience"])
    # projects
    assert structured["projects"]
    assert any(p.get("name") == "Resume Parser" for p in structured["projects"])


def test_parse_resume_with_va_api_empty_text(service):
    # pdfplumber returns pages with empty text
    mock_pdf = MagicMock()
    page = MagicMock()
    page.extract_text.return_value = ""
    mock_pdf.pages = [page]

    with patch("pdfplumber.open", return_value=mock_pdf):
        result = service.parse_resume_with_va_api(b"fakepdf")

    assert result["success"] is False
    assert "Unable to extract text" in result["error"]


def test_parse_resume_with_va_api_exception(service):
    # pdfplumber.open itself raises an exception
    with patch("pdfplumber.open", side_effect=Exception("pdf error")):
        result = service.parse_resume_with_va_api(b"fakepdf")

    assert result["success"] is False
    assert "Failed to parse resume" in result["error"]


# ------------------------
# _split_sections tests
# ------------------------

def test_split_sections_basic(service):
    text = (
        "Header line\n"
        "EDUCATION\n"
        "B.Sc at Some University, 2018\n"
        "SKILLS\n"
        "Python, Java\n"
        "EXPERIENCE\n"
        "Developer at Company - 2019 - 2021\n"
        "PROJECTS\n"
        "Cool Project: Did things\n"
    )
    sections = service._split_sections(text)
    assert "education" in sections
    assert "skills" in sections
    assert "experience" in sections
    assert "projects" in sections
    assert any("B.Sc" in s for s in sections["education"])
    assert any("Python" in s for s in sections["skills"])


# ------------------------
# _parse_personal_info tests
# ------------------------

def test_parse_personal_info_minimal(service):
    text = "Alice Smith\nalice@company.com\n+91 98765 43210\n"
    info = service._parse_personal_info(text)
    assert info["name"] == "Alice Smith"
    assert info["email"] == "alice@company.com"
    assert "+91" in info["phone"]


def test_parse_personal_info_missing_phone_email(service):
    text = "Bob\nSome role\n"
    info = service._parse_personal_info(text)
    assert info["name"] == "Bob"
    assert info["email"] == ""
    assert info["phone"] == ""


# ------------------------
# _parse_education tests
# ------------------------

def test_parse_education_simple(service):
    lines = ["B.Tech in CSE at IIT Delhi, 2020"]
    edu = service._parse_education(lines)
    assert isinstance(edu, list)
    assert edu and edu[0]["program"].startswith("B.Tech")
    assert edu[0]["institution"] == "IIT Delhi"
    assert edu[0]["year"] == "2020"


def test_parse_education_ignores_empty(service):
    lines = ["", "M.Sc at Uni, 2019"]
    edu = service._parse_education(lines)
    assert len(edu) == 1
    assert "M.Sc" in edu[0]["program"]


# ------------------------
# _parse_skills tests
# ------------------------

def test_parse_skills_comma_and_lines(service):
    lines = ["Python, SQL, ML", "FastAPI"]
    skills = service._parse_skills(lines)
    assert skills == ["Python", "SQL", "ML", "FastAPI"]


def test_parse_skills_empty(service):
    assert service._parse_skills([]) == []


# ------------------------
# _parse_experience tests
# ------------------------

def test_parse_experience_basic(service):
    lines = [
        "Software Engineer at Google - 2020 - 2023",
        "- Built scalable systems"
    ]
    exp = service._parse_experience(lines)
    assert isinstance(exp, list) and exp
    first = exp[0]
    assert first["title"].startswith("Software Engineer")
    assert "Google" in first["organization"]
    assert "2020" in first["start_date"] or first["start_date"] == ""
    assert "2023" in first["end_date"] or first["end_date"] == ""


def test_parse_experience_bullets_only(service):
    lines = ["- Did X", "- Did Y"]
    exp = service._parse_experience(lines)
    # bullets aggregated into one entry because no header lines
    assert isinstance(exp, list)
    assert any("Did X" in e.get("summary", "") for e in exp)


# ------------------------
# _parse_projects tests
# ------------------------

def test_parse_projects_colon_and_plain(service):
    lines = ["Resume Parser: Built a parser", "Chatbot"]
    projects = service._parse_projects(lines)
    assert projects[0]["name"] == "Resume Parser"
    assert projects[0]["summary"] == "Built a parser"
    assert projects[1]["name"] == "Chatbot"
    assert projects[1]["summary"] == ""


# ------------------------
# _calculate_experience tests
# ------------------------

def test_calculate_experience_years_and_latest(service):
    experience = [
        {"title": "Dev", "organization": "Google", "start_date": "2020", "end_date": "2022"},
        {"title": "Intern", "organization": "Amazon", "start_date": "2019", "end_date": "2020"}
    ]
    years, role, company = service._calculate_experience(experience)
    # Should compute at least 2 years (2019-2022 aggregated)
    assert years is not None and years >= 2.0
    assert role == "Dev"
    assert company == "Google"


def test_calculate_experience_empty(service):
    years, role, company = service._calculate_experience([])
    assert years is None and role is None and company is None


# ------------------------
# formatting helpers tests
# ------------------------

def test_format_education_and_experience(service):
    education_list = [{"program": "B.Tech", "institution": "IIT", "year": "2020"}]
    formatted_edu = service._format_education(education_list)
    assert "B.Tech" in formatted_edu and "IIT" in formatted_edu

    experience_list = [{"title": "Dev", "organization": "Org", "start_date": "2020", "end_date": "2021"}]
    formatted_exp = service._format_experience(experience_list)
    assert "Dev" in formatted_exp and "Org" in formatted_exp and "2020 - 2021" in formatted_exp


# ------------------------
# autofill_form tests
# ------------------------

def test_autofill_form_success(service, mock_pdfplumber):
    with patch("pdfplumber.open", return_value=mock_pdfplumber):
        result = service.autofill_form(b"fakepdf")

    assert result["success"] is True
    fd = result["form_data"]
    assert fd["full_name"] == "John Doe"
    assert "Python" in fd["skills"]
    assert "IIT Delhi" in fd["education"] or fd["education"] != ""


def test_autofill_form_failure_parse(service):
    # Simulate parse failure
    with patch.object(service, "parse_resume_with_va_api", return_value={"success": False, "error": "bad"}):
        result = service.autofill_form(b"fakepdf")

    assert result["success"] is False
    assert "bad" in result["error"]
