import json
import pytest
import os
from unittest.mock import patch, MagicMock, mock_open
from datetime import datetime, timezone
from application.services.resume_parser import ResumeParserService


class TestResumeParserService:
    """Test suite for ResumeParserService"""

    # ---------------------------
    # Test Case 1: Initialization
    # ---------------------------

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_initialization_with_api_keys(self, mock_gemini):
        """Test that ResumeParserService initializes correctly with API keys"""
        mock_gemini.return_value = MagicMock()
        
        service = ResumeParserService()
        
        assert service is not None
        assert service.va_api_key == "test_va_key"
        assert service.api_key == "test_google_key"
        assert service.model is not None
        assert service._va_extraction_schema is not None
        mock_gemini.assert_called()

    @patch.dict(os.environ, {"GOOGLE_API_KEY": "test_google_key"}, clear=True)
    def test_initialization_without_va_api_key(self):
        """Test that ResumeParserService raises ValueError when VA_API_KEY is missing"""
        with pytest.raises(ValueError) as exc_info:
            ResumeParserService()
        
        assert "VA_API_KEY" in str(exc_info.value)

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key"}, clear=True)
    def test_initialization_without_google_api_key(self):
        """Test that ResumeParserService raises ValueError when GOOGLE_API_KEY is missing"""
        with pytest.raises(ValueError) as exc_info:
            ResumeParserService()
        
        assert "GOOGLE_API_KEY" in str(exc_info.value)

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_initialization_gemini_fallback(self, mock_gemini):
        """Test that ResumeParserService falls back to gemini-2.5-flash if lite fails"""
        # First call raises exception, second succeeds
        mock_gemini.side_effect = [
            Exception("Model not available"),
            MagicMock()
        ]
        
        service = ResumeParserService()
        
        assert service is not None
        assert service.model is not None
        assert mock_gemini.call_count == 2

    # ---------------------------
    # Test Case 2: extract_text_from_pdf
    # ---------------------------

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    @patch("application.services.resume_parser.PdfReader")
    def test_extract_text_from_pdf_success(self, mock_reader, mock_gemini):
        """Test extract_text_from_pdf successfully extracts text from PDF"""
        mock_gemini.return_value = MagicMock()
        
        # Mock PDF pages
        mock_page1 = MagicMock()
        mock_page1.extract_text.return_value = "Page 1 content"
        mock_page2 = MagicMock()
        mock_page2.extract_text.return_value = "Page 2 content"
        
        mock_reader_instance = MagicMock()
        mock_reader_instance.pages = [mock_page1, mock_page2]
        mock_reader.return_value = mock_reader_instance
        
        service = ResumeParserService()
        fake_pdf_bytes = b"%PDF FAKE"
        result = service.extract_text_from_pdf(fake_pdf_bytes)
        
        assert result == "Page 1 contentPage 2 content"
        mock_reader.assert_called_once()

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    @patch("application.services.resume_parser.PdfReader")
    def test_extract_text_from_pdf_empty_pages(self, mock_reader, mock_gemini):
        """Test extract_text_from_pdf handles empty pages"""
        mock_gemini.return_value = MagicMock()
        
        mock_page = MagicMock()
        mock_page.extract_text.return_value = None
        
        mock_reader_instance = MagicMock()
        mock_reader_instance.pages = [mock_page]
        mock_reader.return_value = mock_reader_instance
        
        service = ResumeParserService()
        result = service.extract_text_from_pdf(b"%PDF")
        
        assert result == ""

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    @patch("application.services.resume_parser.PdfReader")
    def test_extract_text_from_pdf_exception(self, mock_reader, mock_gemini):
        """Test extract_text_from_pdf handles exceptions gracefully"""
        mock_gemini.return_value = MagicMock()
        mock_reader.side_effect = Exception("PDF read error")
        
        service = ResumeParserService()
        result = service.extract_text_from_pdf(b"%PDF")
        
        assert result is None

    # ---------------------------
    # Test Case 3: parse_resume_with_va_api
    # ---------------------------

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    @patch("application.services.resume_parser.requests.post")
    def test_parse_resume_with_va_api_success(self, mock_post, mock_gemini):
        """Test parse_resume_with_va_api successful flow"""
        mock_gemini.return_value = MagicMock()
        
        # Mock parse response
        mock_parse_resp = MagicMock()
        mock_parse_resp.json.return_value = {"markdown": "## Sample Markdown\nContent here"}
        mock_parse_resp.raise_for_status.return_value = None
        
        # Mock extract response
        mock_extract_resp = MagicMock()
        mock_extract_resp.json.return_value = {
            "extraction": {
                "personal_info": {"name": "John Doe", "email": "john@example.com"},
                "education": [],
                "skills": ["Python"],
                "professional_experience": [],
                "projects": []
            }
        }
        mock_extract_resp.raise_for_status.return_value = None
        
        mock_post.side_effect = [mock_parse_resp, mock_extract_resp]
        
        service = ResumeParserService()
        pdf_bytes = b"DUMMY PDF"
        result = service.parse_resume_with_va_api(pdf_bytes)
        
        assert result["success"] is True
        assert result["markdown"] == "## Sample Markdown\nContent here"
        assert result["structured_data"]["personal_info"]["name"] == "John Doe"
        assert mock_post.call_count == 2

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    @patch("application.services.resume_parser.requests.post")
    def test_parse_resume_with_va_api_missing_markdown(self, mock_post, mock_gemini):
        """Test parse_resume_with_va_api handles missing markdown in response"""
        mock_gemini.return_value = MagicMock()
        
        mock_parse_resp = MagicMock()
        mock_parse_resp.json.return_value = {"error": "No markdown"}
        mock_parse_resp.raise_for_status.return_value = None
        
        mock_post.return_value = mock_parse_resp
        
        service = ResumeParserService()
        result = service.parse_resume_with_va_api(b"DUMMY")
        
        assert result["success"] is False
        assert "error" in result

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    @patch("application.services.resume_parser.requests.post")
    def test_parse_resume_with_va_api_network_error(self, mock_post, mock_gemini):
        """Test parse_resume_with_va_api handles network errors"""
        mock_gemini.return_value = MagicMock()
        mock_post.side_effect = Exception("Network error")
        
        service = ResumeParserService()
        result = service.parse_resume_with_va_api(b"DUMMY")
        
        assert result["success"] is False
        assert "error" in result
        assert "Network error" in result["error"]

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    @patch("application.services.resume_parser.requests.post")
    def test_parse_resume_with_va_api_extract_alternative_keys(self, mock_post, mock_gemini):
        """Test parse_resume_with_va_api handles different extract response keys"""
        mock_gemini.return_value = MagicMock()
        
        mock_parse_resp = MagicMock()
        mock_parse_resp.json.return_value = {"markdown": "## Markdown"}
        mock_parse_resp.raise_for_status.return_value = None
        
        # Test with "data" key instead of "extraction"
        mock_extract_resp = MagicMock()
        mock_extract_resp.json.return_value = {
            "data": {"personal_info": {"name": "Jane"}}
        }
        mock_extract_resp.raise_for_status.return_value = None
        
        mock_post.side_effect = [mock_parse_resp, mock_extract_resp]
        
        service = ResumeParserService()
        result = service.parse_resume_with_va_api(b"DUMMY")
        
        assert result["success"] is True
        assert result["structured_data"]["personal_info"]["name"] == "Jane"

    # ---------------------------
    # Test Case 4: _fetch_file_bytes
    # ---------------------------

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    @patch("application.services.resume_parser.requests.get")
    def test_fetch_file_bytes_url(self, mock_get, mock_gemini):
        """Test _fetch_file_bytes fetches from URL"""
        mock_gemini.return_value = MagicMock()
        
        mock_resp = MagicMock()
        mock_resp.content = b"12345"
        mock_resp.raise_for_status.return_value = None
        mock_get.return_value = mock_resp
        
        service = ResumeParserService()
        result = service._fetch_file_bytes("https://test.com/file.pdf")
        
        assert result == b"12345"
        mock_get.assert_called_once_with("https://test.com/file.pdf", timeout=30)

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_fetch_file_bytes_local(self, mock_gemini):
        """Test _fetch_file_bytes reads from local file"""
        mock_gemini.return_value = MagicMock()
        
        fake_bytes = b"localfile content"
        with patch("builtins.open", mock_open(read_data=fake_bytes)):
            service = ResumeParserService()
            result = service._fetch_file_bytes("/tmp/file.pdf")
            
            assert result == fake_bytes

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    @patch("application.services.resume_parser.requests.get")
    def test_fetch_file_bytes_url_error(self, mock_get, mock_gemini):
        """Test _fetch_file_bytes handles URL fetch errors"""
        mock_gemini.return_value = MagicMock()
        mock_get.side_effect = Exception("Connection error")
        
        service = ResumeParserService()
        result = service._fetch_file_bytes("https://test.com/file.pdf")
        
        assert result is None

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_fetch_file_bytes_empty_path(self, mock_gemini):
        """Test _fetch_file_bytes handles empty path"""
        mock_gemini.return_value = MagicMock()
        
        service = ResumeParserService()
        result = service._fetch_file_bytes("")
        
        assert result is None

    # ---------------------------
    # Test Case 5: _analyze_resume_with_gemini
    # ---------------------------

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_analyze_resume_with_gemini_success(self, mock_gemini):
        """Test _analyze_resume_with_gemini successful analysis"""
        mock_model = MagicMock()
        fake_response = MagicMock()
        fake_response.content = json.dumps({
            "Skills Match": 80,
            "Experience Match": "Good",
            "Education Match": "Strong",
            "Overall Impression": "Good candidate",
            "Red Flags": [],
            "Decision": "Eligible for Level 1 Screening"
        })
        mock_model.invoke.return_value = fake_response
        mock_gemini.return_value = mock_model
        
        service = ResumeParserService()
        result = service._analyze_resume_with_gemini("resume text", "job description")
        
        assert result["success"] is True
        assert result["decision"] == "Eligible for Level 1 Screening"
        assert result["analysis"]["Skills Match"] == 80

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_analyze_resume_with_gemini_bad_json(self, mock_gemini):
        """Test _analyze_resume_with_gemini handles invalid JSON"""
        mock_model = MagicMock()
        fake_response = MagicMock()
        fake_response.content = "NOT JSON"
        mock_model.invoke.return_value = fake_response
        mock_gemini.return_value = mock_model
        
        service = ResumeParserService()
        result = service._analyze_resume_with_gemini("resume", "job")
        
        assert result["success"] is False
        assert "Could not parse analysis" in result["analysis"]["error"]

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_analyze_resume_with_gemini_empty_job_description(self, mock_gemini):
        """Test _analyze_resume_with_gemini handles empty job description"""
        mock_gemini.return_value = MagicMock()
        
        service = ResumeParserService()
        result = service._analyze_resume_with_gemini("resume text", "")
        
        assert result["success"] is False
        assert "Job description is empty" in result["analysis"]["error"]

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_analyze_resume_with_gemini_empty_resume(self, mock_gemini):
        """Test _analyze_resume_with_gemini handles empty resume"""
        mock_gemini.return_value = MagicMock()
        
        service = ResumeParserService()
        result = service._analyze_resume_with_gemini("", "job description")
        
        assert result["success"] is False
        assert "Resume text is empty" in result["analysis"]["error"]

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_analyze_resume_with_gemini_json_with_fences(self, mock_gemini):
        """Test _analyze_resume_with_gemini handles JSON wrapped in markdown fences"""
        mock_model = MagicMock()
        fake_response = MagicMock()
        fake_response.content = "```json\n" + json.dumps({
            "Skills Match": 75,
            "Decision": "Eligible for Level 1 Screening"
        }) + "\n```"
        mock_model.invoke.return_value = fake_response
        mock_gemini.return_value = mock_model
        
        service = ResumeParserService()
        result = service._analyze_resume_with_gemini("resume", "job")
        
        assert result["success"] is True
        assert result["analysis"]["Skills Match"] == 75

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_analyze_resume_with_gemini_exception(self, mock_gemini):
        """Test _analyze_resume_with_gemini handles exceptions"""
        mock_model = MagicMock()
        mock_model.invoke.side_effect = Exception("API error")
        mock_gemini.return_value = mock_model
        
        service = ResumeParserService()
        result = service._analyze_resume_with_gemini("resume", "job")
        
        assert result["success"] is False
        assert "Gemini API error" in result["analysis"]["error"]

    # ---------------------------
    # Test Case 6: _extract_resume_text
    # ---------------------------

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_extract_resume_text_from_va_result(self, mock_gemini):
        """Test _extract_resume_text uses VA result markdown when available"""
        mock_gemini.return_value = MagicMock()
        
        service = ResumeParserService()
        va_result = {"success": True, "markdown": "## Resume Markdown"}
        result = service._extract_resume_text(b"PDF", va_result)
        
        assert result == "## Resume Markdown"

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    @patch.object(ResumeParserService, "extract_text_from_pdf")
    def test_extract_resume_text_fallback(self, mock_extract, mock_gemini):
        """Test _extract_resume_text falls back to PyPDF2 when VA fails"""
        mock_gemini.return_value = MagicMock()
        mock_extract.return_value = "pdf text"
        
        service = ResumeParserService()
        va_result = {"success": False, "markdown": None}
        result = service._extract_resume_text(b"PDF", va_result)
        
        assert result == "pdf text"
        mock_extract.assert_called_once_with(b"PDF")

    # ---------------------------
    # Test Case 7: _calculate_experience
    # ---------------------------

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_calculate_experience_success(self, mock_gemini):
        """Test _calculate_experience calculates years correctly"""
        mock_gemini.return_value = MagicMock()
        
        service = ResumeParserService()
        experiences = [
            {"title": "SDE", "organization": "Google", "start_date": "2021", "end_date": "2023"},
            {"title": "Intern", "organization": "Amazon", "start_date": "2020", "end_date": "2021"},
        ]
        
        years, latest_role, latest_company = service._calculate_experience(experiences)
        
        assert latest_role == "SDE"
        assert latest_company == "Google"
        assert years is not None
        assert years > 0

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_calculate_experience_present(self, mock_gemini):
        """Test _calculate_experience handles 'Present' end date"""
        mock_gemini.return_value = MagicMock()
        
        service = ResumeParserService()
        experiences = [
            {"title": "Engineer", "organization": "Tech", "start_date": "2022", "end_date": "Present"},
        ]
        
        years, latest_role, latest_company = service._calculate_experience(experiences)
        
        assert latest_role == "Engineer"
        assert years is not None

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_calculate_experience_empty_list(self, mock_gemini):
        """Test _calculate_experience handles empty list"""
        mock_gemini.return_value = MagicMock()
        
        service = ResumeParserService()
        years, latest_role, latest_company = service._calculate_experience([])
        
        assert years is None
        assert latest_role is None
        assert latest_company is None

    # ---------------------------
    # Test Case 8: _extract_red_flags
    # ---------------------------

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_extract_red_flags_from_list(self, mock_gemini):
        """Test _extract_red_flags extracts from list"""
        mock_gemini.return_value = MagicMock()
        
        service = ResumeParserService()
        analysis = {"Red Flags": ["Gap in employment", "Short tenure"]}
        result = service._extract_red_flags(analysis)
        
        assert len(result) == 2
        assert "Gap in employment" in result

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_extract_red_flags_from_string(self, mock_gemini):
        """Test _extract_red_flags extracts from string"""
        mock_gemini.return_value = MagicMock()
        
        service = ResumeParserService()
        analysis = {"Red Flags": "Gap in employment"}
        result = service._extract_red_flags(analysis)
        
        assert len(result) == 1
        assert result[0] == "Gap in employment"

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_extract_red_flags_none(self, mock_gemini):
        """Test _extract_red_flags handles 'none' values"""
        mock_gemini.return_value = MagicMock()
        
        service = ResumeParserService()
        analysis = {"Red Flags": "None"}
        result = service._extract_red_flags(analysis)
        
        assert len(result) == 0

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_extract_red_flags_missing(self, mock_gemini):
        """Test _extract_red_flags handles missing key"""
        mock_gemini.return_value = MagicMock()
        
        service = ResumeParserService()
        analysis = {}
        result = service._extract_red_flags(analysis)
        
        assert len(result) == 0

    # ---------------------------
    # Test Case 9: _calculate_match_scores
    # ---------------------------

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_calculate_match_scores_complete(self, mock_gemini):
        """Test _calculate_match_scores with complete data"""
        mock_gemini.return_value = MagicMock()
        
        class DummyJobPost:
            required_skills = "Python, SQL"
            description = "We need Python developers"
            education_level = "Bachelor"
            experience_years = "2-4 years"
        
        service = ResumeParserService()
        job = DummyJobPost()
        resume_skills = ["Python", "Machine Learning"]
        resume_education = [{"degree": "Bachelor", "field_of_study": "CS"}]
        
        scores = service._calculate_match_scores(
            job, resume_skills, resume_education, resume_experience_years=3
        )
        
        assert scores["skills_overlap_score"] >= 50
        assert scores["education_level_score"] == 100
        assert 80 <= scores["experience_relevance_score"] <= 100
        assert scores["overall_fit_score"] is not None
        assert scores["total_calculated_score"] is not None

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_calculate_match_scores_no_skills(self, mock_gemini):
        """Test _calculate_match_scores when no skills provided"""
        mock_gemini.return_value = MagicMock()
        
        class DummyJobPost:
            required_skills = ""
            description = ""
            education_level = "Bachelor"
            experience_years = ""
        
        service = ResumeParserService()
        job = DummyJobPost()
        
        scores = service._calculate_match_scores(
            job, [], [{"degree": "Bachelor"}], resume_experience_years=None
        )
        
        assert scores["skills_overlap_score"] == 50  # Neutral score
        assert scores["education_level_score"] == 100

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_calculate_match_scores_experience_range(self, mock_gemini):
        """Test _calculate_match_scores with experience range"""
        mock_gemini.return_value = MagicMock()
        
        class DummyJobPost:
            required_skills = "Python"
            description = ""
            education_level = ""
            experience_years = "3-5 years"
        
        service = ResumeParserService()
        job = DummyJobPost()
        
        # Test with experience in range
        scores = service._calculate_match_scores(
            job, ["Python"], [], resume_experience_years=4
        )
        
        assert scores["experience_relevance_score"] is not None
        assert scores["experience_relevance_score"] >= 80

    # ---------------------------
    # Test Case 10: _build_structured_output
    # ---------------------------

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    def test_build_structured_output_success(self, mock_gemini):
        """Test _build_structured_output creates correct structure"""
        mock_gemini.return_value = MagicMock()
        
        service = ResumeParserService()
        va_result = {"success": True}
        analysis_result = {
            "success": True,
            "analysis": {"Skills Match": 80, "Decision": "Eligible"}
        }
        personal_info = {"name": "John", "email": "john@test.com"}
        education_list = [{"program": "BS", "institution": "University"}]
        skills_list = ["Python", "SQL"]
        experience_list = [{"title": "Engineer", "organization": "Tech"}]
        projects_list = [{"name": "Project1", "summary": "Description"}]
        match_scores = {"overall_fit_score": 85}
        finished_at = datetime.now(timezone.utc)
        
        result = service._build_structured_output(
            va_result, analysis_result, personal_info, education_list,
            skills_list, experience_list, projects_list, 3.0, "Engineer",
            "Tech", match_scores, 1000, finished_at
        )
        
        assert result["parsing_audit"]["parsing_status"] == "Success"
        assert result["extraction_summary"]["total_experience_years"] == 3.0
        assert result["structured_data"]["contact_info"]["name"] == "John"
        assert len(result["structured_data"]["skills"]) == 2
        assert result["ai_assessment"]["overall_fit_score"] == 85

    # ---------------------------
    # Test Case 11: process_application (Integration)
    # ---------------------------

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    @patch("application.services.resume_parser.get_signed_resume_url")
    @patch("application.services.resume_parser.Application")
    @patch("application.services.resume_parser.JobPost")
    @patch("application.services.resume_parser.ResumeParsingData")
    @patch("application.services.resume_parser.db")
    def test_process_application_success(
        self, mock_db, mock_resume_parsing, mock_job_post, mock_application,
        mock_get_url, mock_gemini
    ):
        """Test process_application successful flow"""
        mock_gemini.return_value = MagicMock()
        
        # Mock application and job post
        mock_app = MagicMock()
        mock_app.id = "app-123"
        mock_app.job_id = "job-123"
        mock_app.resume_storage_path = "path/to/resume.pdf"
        
        mock_job = MagicMock()
        mock_job.description = "Job description"
        mock_job.required_skills = "Python"
        mock_job.education_level = "Bachelor"
        mock_job.experience_years = "2-4 years"
        
        mock_application.query.get.return_value = mock_app
        mock_job_post.query.get.return_value = mock_job
        mock_get_url.return_value = "https://signed-url.com/resume.pdf"
        
        # Mock VA API and Gemini
        with patch.object(ResumeParserService, "_fetch_file_bytes", return_value=b"PDF"):
            with patch.object(ResumeParserService, "parse_resume_with_va_api") as mock_va:
                with patch.object(ResumeParserService, "_extract_resume_text", return_value="Resume text"):
                    with patch.object(ResumeParserService, "_analyze_resume_with_gemini") as mock_gemini_analyze:
                        mock_va.return_value = {
                            "success": True,
                            "markdown": "Resume markdown",
                            "structured_data": {
                                "personal_info": {"name": "John"},
                                "education": [],
                                "skills": ["Python"],
                                "professional_experience": [],
                                "projects": []
                            }
                        }
                        mock_gemini_analyze.return_value = {
                            "success": True,
                            "analysis": {"Decision": "Eligible"},
                            "decision": "Eligible"
                        }
                        
                        mock_resume_parsing.query.filter_by.return_value.first.return_value = None
                        
                        service = ResumeParserService()
                        result = service.process_application("app-123")
                        
                        assert result["success"] is True
                        assert result["application_id"] == "app-123"
                        assert "ai_output_structured" in result

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    @patch("application.services.resume_parser.Application")
    def test_process_application_not_found(self, mock_application, mock_gemini):
        """Test process_application handles missing application"""
        mock_gemini.return_value = MagicMock()
        mock_application.query.get.return_value = None
        
        service = ResumeParserService()
        result = service.process_application("nonexistent")
        
        assert result["success"] is False
        assert result["status"] == 404
        assert "not found" in result["error"].lower()

    @patch.dict(os.environ, {"VA_API_KEY": "test_va_key", "GOOGLE_API_KEY": "test_google_key"})
    @patch("application.services.resume_parser.ChatGoogleGenerativeAI")
    @patch("application.services.resume_parser.Application")
    @patch("application.services.resume_parser.JobPost")
    def test_process_application_no_resume(self, mock_job_post, mock_application, mock_gemini):
        """Test process_application handles missing resume"""
        mock_gemini.return_value = MagicMock()
        
        mock_app = MagicMock()
        mock_app.resume_storage_path = None
        mock_application.query.get.return_value = mock_app
        mock_job_post.query.get.return_value = MagicMock()
        
        service = ResumeParserService()
        result = service.process_application("app-123")
        
        assert result["success"] is False
        assert result["status"] == 400
        assert "resume" in result["error"].lower()

