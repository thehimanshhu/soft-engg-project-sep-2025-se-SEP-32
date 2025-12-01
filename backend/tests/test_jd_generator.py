import json
import pytest
import os
from unittest.mock import patch, MagicMock
from application.services.jd_generator import JDGeneratorService


class TestJDGeneratorService:
    """Test suite for JDGeneratorService"""

    # ---------------------------
    # Test Case 1: Initialization
    # ---------------------------

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_initialization_with_api_key(self, mock_chat_hf, mock_hf_endpoint):
        """Test that JDGeneratorService initializes correctly with API key"""
        mock_hf_endpoint.return_value = MagicMock()
        mock_chat_hf.return_value = MagicMock()
        
        service = JDGeneratorService()
        
        assert service is not None
        assert service.llm is not None
        assert service.prompt is not None
        mock_hf_endpoint.assert_called_once()
        mock_chat_hf.assert_called_once()

    @patch.dict(os.environ, {}, clear=True)
    def test_initialization_without_api_key(self):
        """Test that JDGeneratorService raises ValueError when API key is missing"""
        with pytest.raises(ValueError) as exc_info:
            JDGeneratorService()
        
        assert "HUGGINGFACE_API_KEY" in str(exc_info.value) or "HF_API_TOKEN" in str(exc_info.value)

    @patch.dict(os.environ, {"HF_API_TOKEN": "test_token"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_initialization_with_hf_api_token(self, mock_chat_hf, mock_hf_endpoint):
        """Test that JDGeneratorService accepts HF_API_TOKEN as alternative"""
        mock_hf_endpoint.return_value = MagicMock()
        mock_chat_hf.return_value = MagicMock()
        
        service = JDGeneratorService()
        
        assert service is not None
        mock_hf_endpoint.assert_called_once()

    # ---------------------------
    # Test Case 2: _as_list Helper Method
    # ---------------------------

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_as_list_with_none(self, mock_chat_hf, mock_hf_endpoint):
        """Test _as_list returns empty list for None"""
        service = JDGeneratorService()
        result = service._as_list(None)
        assert result == []

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_as_list_with_list(self, mock_chat_hf, mock_hf_endpoint):
        """Test _as_list returns cleaned list for list input"""
        service = JDGeneratorService()
        result = service._as_list(["skill1", " skill2 ", "", "skill3"])
        assert result == ["skill1", "skill2", "skill3"]

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_as_list_with_comma_separated_string(self, mock_chat_hf, mock_hf_endpoint):
        """Test _as_list splits comma-separated string"""
        service = JDGeneratorService()
        result = service._as_list("skill1, skill2, skill3")
        assert result == ["skill1", "skill2", "skill3"]

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_as_list_with_single_string(self, mock_chat_hf, mock_hf_endpoint):
        """Test _as_list converts single string to list"""
        service = JDGeneratorService()
        result = service._as_list("single_skill")
        assert result == ["single_skill"]

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_as_list_with_empty_string(self, mock_chat_hf, mock_hf_endpoint):
        """Test _as_list returns empty list for empty string"""
        service = JDGeneratorService()
        result = service._as_list("")
        assert result == []

    # ---------------------------
    # Test Case 3: _fallback_structure Method
    # ---------------------------

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_fallback_structure_with_complete_params(self, mock_chat_hf, mock_hf_endpoint):
        """Test _fallback_structure creates correct structure with all params"""
        service = JDGeneratorService()
        params = {
            "title": "AI Engineer",
            "department": "Tech",
            "location": "Remote",
            "employment_type": "Full-time",
            "experience_years": "3-5",
            "education_level": "Bachelor's",
            "description": "AI role description",
            "responsibilities": ["task1", "task2"],
            "required_skills": "Python, ML",
            "benefits": "Health, Dental",
            "keywords": "AI, ML",
            "salary_range": "$100k-$150k"
        }
        result = service._fallback_structure(params)
        
        assert result["Position"]["Job_Title"] == "AI Engineer"
        assert result["Position"]["Department"] == "Tech"
        assert result["Location"] == "Remote"
        assert result["Employment_Type"] == "Full-time"
        assert result["Experience_Required"] == "3-5"
        assert result["Education_Level"] == "Bachelor's"
        assert result["Role_Overview"] == "AI role description"
        assert result["Description"] == "AI role description"
        assert len(result["Core_Responsibilities"]) == 2
        assert len(result["Skills_Required"]) == 2
        assert result["Compensation_and_Benefits"]["Salary_Range"] == "$100k-$150k"
        assert len(result["Compensation_and_Benefits"]["Benefits"]) == 2
        assert len(result["Keywords"]) == 2

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_fallback_structure_with_missing_params(self, mock_chat_hf, mock_hf_endpoint):
        """Test _fallback_structure handles missing params gracefully"""
        service = JDGeneratorService()
        params = {"title": "Engineer"}
        result = service._fallback_structure(params)
        
        assert result["Position"]["Job_Title"] == "Engineer"
        assert result["Position"]["Department"] == ""
        assert result["Location"] == ""
        assert result["Core_Responsibilities"] == []
        assert result["Skills_Required"] == []

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_fallback_structure_limits_array_length(self, mock_chat_hf, mock_hf_endpoint):
        """Test _fallback_structure limits array lengths to max values"""
        service = JDGeneratorService()
        params = {
            "responsibilities": [f"task{i}" for i in range(20)],
            "required_skills": [f"skill{i}" for i in range(20)],
            "benefits": [f"benefit{i}" for i in range(20)],
            "keywords": [f"keyword{i}" for i in range(20)]
        }
        result = service._fallback_structure(params)
        
        assert len(result["Core_Responsibilities"]) == 8
        assert len(result["Skills_Required"]) == 12
        assert len(result["Compensation_and_Benefits"]["Benefits"]) == 12
        assert len(result["Keywords"]) == 12

    # ---------------------------
    # Test Case 4: Generate Method - Successful API Call
    # ---------------------------

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_generate_successful_api_call(self, mock_chat_hf, mock_hf_endpoint):
        """Test generate method with successful API call returning valid JSON"""
        # Setup mocks
        mock_llm = MagicMock()
        mock_chain = MagicMock()
        mock_result = MagicMock()
        mock_result.content = json.dumps({
            "Position": {"Job_Title": "AI Engineer", "Department": "Tech"},
            "Role_Overview": "AI role overview",
            "Location": "Remote",
            "Employment_Type": "Full-time",
            "Experience_Required": "3-5 years",
            "Education_Level": "Bachelor's",
            "Core_Responsibilities": ["task1", "task2"],
            "Skills_Required": ["Python", "ML"],
            "Compensation_and_Benefits": {"Salary_Range": "$100k", "Benefits": ["Health"]},
            "Description": "Full description",
            "Keywords": ["AI", "ML"]
        })
        
        mock_chain.invoke.return_value = mock_result
        mock_chat_hf.return_value = mock_llm
        mock_hf_endpoint.return_value = MagicMock()
        
        service = JDGeneratorService()
        # Mock the chain operator
        mock_prompt = MagicMock()
        mock_prompt.__or__ = MagicMock(return_value=mock_chain)
        service.prompt = mock_prompt
        
        params = {
            "title": "AI Engineer",
            "description": "AI role",
            "department": "Tech",
            "location": "Remote"
        }
        
        result = service.generate(params)
        
        assert result["Position"]["Job_Title"] == "AI Engineer"
        assert result["Position"]["Department"] == "Tech"
        assert result["Location"] == "Remote"
        assert "Core_Responsibilities" in result
        assert "Skills_Required" in result

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_generate_with_markdown_fences(self, mock_chat_hf, mock_hf_endpoint):
        """Test generate method handles JSON wrapped in markdown code fences"""
        mock_llm = MagicMock()
        mock_chain = MagicMock()
        mock_result = MagicMock()
        
        valid_json = {
            "Position": {"Job_Title": "Engineer", "Department": "Tech"},
            "Role_Overview": "Overview",
            "Location": "Remote",
            "Employment_Type": "Full-time",
            "Experience_Required": "3 years",
            "Education_Level": "Bachelor's",
            "Core_Responsibilities": ["task1"],
            "Skills_Required": ["Python"],
            "Compensation_and_Benefits": {"Salary_Range": "$100k", "Benefits": []},
            "Description": "Description",
            "Keywords": []
        }
        
        mock_result.content = f"```json\n{json.dumps(valid_json)}\n```"
        mock_chain.invoke.return_value = mock_result
        mock_chat_hf.return_value = mock_llm
        mock_hf_endpoint.return_value = MagicMock()
        
        service = JDGeneratorService()
        # Mock the chain operator
        mock_prompt = MagicMock()
        mock_prompt.__or__ = MagicMock(return_value=mock_chain)
        service.prompt = mock_prompt
        
        params = {"title": "Engineer", "description": "Test"}
        result = service.generate(params)
        
        assert result["Position"]["Job_Title"] == "Engineer"
        assert result["Location"] == "Remote"

    # ---------------------------
    # Test Case 5: Generate Method - API Failure
    # ---------------------------

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_generate_api_exception_fallback(self, mock_chat_hf, mock_hf_endpoint):
        """Test generate method falls back to _fallback_structure on API exception"""
        mock_llm = MagicMock()
        mock_chain = MagicMock()
        mock_chain.invoke.side_effect = Exception("API failure")
        mock_chat_hf.return_value = mock_llm
        mock_hf_endpoint.return_value = MagicMock()
        
        service = JDGeneratorService()
        # Mock the chain operator
        mock_prompt = MagicMock()
        mock_prompt.__or__ = MagicMock(return_value=mock_chain)
        service.prompt = mock_prompt
        
        params = {
            "title": "Engineer",
            "description": "Test description",
            "department": "Tech"
        }
        
        result = service.generate(params)
        
        # Should return fallback structure
        assert result["Position"]["Job_Title"] == "Engineer"
        assert result["Position"]["Department"] == "Tech"
        assert result["Description"] == "Test description"

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_generate_invalid_json_fallback(self, mock_chat_hf, mock_hf_endpoint):
        """Test generate method falls back when API returns invalid JSON"""
        mock_llm = MagicMock()
        mock_chain = MagicMock()
        mock_result = MagicMock()
        mock_result.content = "This is not valid JSON {"
        mock_chain.invoke.return_value = mock_result
        mock_chat_hf.return_value = mock_llm
        mock_hf_endpoint.return_value = MagicMock()
        
        service = JDGeneratorService()
        # Mock the chain operator
        mock_prompt = MagicMock()
        mock_prompt.__or__ = MagicMock(return_value=mock_chain)
        service.prompt = mock_prompt
        
        params = {"title": "Engineer", "description": "Test"}
        result = service.generate(params)
        
        # Should return fallback structure
        assert result["Position"]["Job_Title"] == "Engineer"
        assert result["Description"] == "Test"

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_generate_missing_required_keys_fallback(self, mock_chat_hf, mock_hf_endpoint):
        """Test generate method falls back when JSON is missing required keys"""
        mock_llm = MagicMock()
        mock_chain = MagicMock()
        mock_result = MagicMock()
        # Missing required keys
        mock_result.content = json.dumps({"Position": {"Job_Title": "Engineer"}})
        mock_chain.invoke.return_value = mock_result
        mock_chat_hf.return_value = mock_llm
        mock_hf_endpoint.return_value = MagicMock()
        
        service = JDGeneratorService()
        # Mock the chain operator
        mock_prompt = MagicMock()
        mock_prompt.__or__ = MagicMock(return_value=mock_chain)
        service.prompt = mock_prompt
        
        params = {"title": "Engineer", "description": "Test"}
        result = service.generate(params)
        
        # Should return fallback structure
        assert result["Position"]["Job_Title"] == "Engineer"
        assert "Role_Overview" in result
        assert "Location" in result

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_generate_empty_content_fallback(self, mock_chat_hf, mock_hf_endpoint):
        """Test generate method handles empty content from API"""
        mock_llm = MagicMock()
        mock_chain = MagicMock()
        mock_result = MagicMock()
        mock_result.content = ""
        mock_chain.invoke.return_value = mock_result
        mock_chat_hf.return_value = mock_llm
        mock_hf_endpoint.return_value = MagicMock()
        
        service = JDGeneratorService()
        # Mock the chain operator
        mock_prompt = MagicMock()
        mock_prompt.__or__ = MagicMock(return_value=mock_chain)
        service.prompt = mock_prompt
        
        params = {"title": "Engineer", "description": "Test"}
        result = service.generate(params)
        
        # Should return fallback structure
        assert result["Position"]["Job_Title"] == "Engineer"

    # ---------------------------
    # Test Case 6: Generate Method - Edge Cases
    # ---------------------------

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_generate_with_list_inputs(self, mock_chat_hf, mock_hf_endpoint):
        """Test generate method handles list inputs correctly"""
        mock_llm = MagicMock()
        mock_chain = MagicMock()
        mock_result = MagicMock()
        mock_result.content = json.dumps({
            "Position": {"Job_Title": "Engineer", "Department": "Tech"},
            "Role_Overview": "Overview",
            "Location": "Remote",
            "Employment_Type": "Full-time",
            "Experience_Required": "3 years",
            "Education_Level": "Bachelor's",
            "Core_Responsibilities": ["task1"],
            "Skills_Required": ["Python"],
            "Compensation_and_Benefits": {"Salary_Range": "$100k", "Benefits": []},
            "Description": "Description",
            "Keywords": []
        })
        mock_chain.invoke.return_value = mock_result
        mock_chat_hf.return_value = mock_llm
        mock_hf_endpoint.return_value = MagicMock()
        
        service = JDGeneratorService()
        # Mock the chain operator
        mock_prompt = MagicMock()
        mock_prompt.__or__ = MagicMock(return_value=mock_chain)
        service.prompt = mock_prompt
        
        params = {
            "title": "Engineer",
            "description": "Test",
            "responsibilities": ["task1", "task2"],
            "required_skills": ["Python", "ML"],
            "benefits": ["Health", "Dental"],
            "keywords": ["AI", "ML"]
        }
        
        result = service.generate(params)
        assert result["Position"]["Job_Title"] == "Engineer"

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_generate_with_default_values(self, mock_chat_hf, mock_hf_endpoint):
        """Test generate method uses default values for missing optional params"""
        mock_llm = MagicMock()
        mock_chain = MagicMock()
        mock_result = MagicMock()
        mock_result.content = json.dumps({
            "Position": {"Job_Title": "Engineer", "Department": ""},
            "Role_Overview": "Overview",
            "Location": "Remote/Hybrid/Onsite",
            "Employment_Type": "Full-time",
            "Experience_Required": "",
            "Education_Level": "",
            "Core_Responsibilities": [],
            "Skills_Required": [],
            "Compensation_and_Benefits": {"Salary_Range": "Competitive", "Benefits": []},
            "Description": "",
            "Keywords": []
        })
        mock_chain.invoke.return_value = mock_result
        mock_chat_hf.return_value = mock_llm
        mock_hf_endpoint.return_value = MagicMock()
        
        service = JDGeneratorService()
        # Mock the chain operator
        mock_prompt = MagicMock()
        mock_prompt.__or__ = MagicMock(return_value=mock_chain)
        service.prompt = mock_prompt
        
        params = {"title": "Engineer", "description": "Test"}
        result = service.generate(params)
        
        # Verify default values are used in the prompt
        mock_chain.invoke.assert_called_once()
        call_args = mock_chain.invoke.call_args[0][0]
        assert call_args.get("location") == "Remote/Hybrid/Onsite"
        assert call_args.get("employment_type") == "Full-time"
        assert call_args.get("salary_range") == "Competitive"

    @patch.dict(os.environ, {"HUGGINGFACE_API_KEY": "test_api_key"})
    @patch("application.services.jd_generator.HuggingFaceEndpoint")
    @patch("application.services.jd_generator.ChatHuggingFace")
    def test_generate_with_json_with_language_identifier(self, mock_chat_hf, mock_hf_endpoint):
        """Test generate method handles JSON with language identifier in markdown"""
        mock_llm = MagicMock()
        mock_chain = MagicMock()
        mock_result = MagicMock()
        
        valid_json = {
            "Position": {"Job_Title": "Engineer", "Department": "Tech"},
            "Role_Overview": "Overview",
            "Location": "Remote",
            "Employment_Type": "Full-time",
            "Experience_Required": "3 years",
            "Education_Level": "Bachelor's",
            "Core_Responsibilities": ["task1"],
            "Skills_Required": ["Python"],
            "Compensation_and_Benefits": {"Salary_Range": "$100k", "Benefits": []},
            "Description": "Description",
            "Keywords": []
        }
        
        mock_result.content = f"```json\n{json.dumps(valid_json)}\n```"
        mock_chain.invoke.return_value = mock_result
        mock_chat_hf.return_value = mock_llm
        mock_hf_endpoint.return_value = MagicMock()
        
        service = JDGeneratorService()
        # Mock the chain operator
        mock_prompt = MagicMock()
        mock_prompt.__or__ = MagicMock(return_value=mock_chain)
        service.prompt = mock_prompt
        
        params = {"title": "Engineer", "description": "Test"}
        result = service.generate(params)
        
        assert result["Position"]["Job_Title"] == "Engineer"
        assert isinstance(result, dict)
        assert "Role_Overview" in result

