import os
import json
import io
import re
from typing import Dict, Any, Optional, Tuple
from datetime import datetime
import requests
from dotenv import load_dotenv

load_dotenv()


class AutofillFormService:
    """Service class for auto-filling application forms from PDF resumes using VA API."""
    
    def __init__(self):
        # Initialize VA API key
        self.va_api_key = os.environ.get("VA_API_KEY")
        if not self.va_api_key:
            raise ValueError(
                "VA_API_KEY not found in environment variables. "
                "Please set your VA API key in the .env file."
            )
        self.va_headers = {"Authorization": f"Basic {self.va_api_key}"}
        
        # Define VA API extraction schema
        self._va_extraction_schema = {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "title": "Markdown Field Extraction Schema",
            "description": "Schema for extracting high-value, structured information from a markdown document, focusing on tables and form-like fields.",
            "type": "object",
            "properties": {
                "personal_info": {
                    "title": "Personal Information",
                    "description": "Key personal details extracted from the document header.",
                    "type": "object",
                    "properties": {
                        "name": {
                            "title": "Full Name",
                            "description": "The individual's full name as presented in the document.",
                            "type": "string"
                        },
                        "phone": {
                            "title": "Phone Number",
                            "description": "Contact phone number.",
                            "type": "string"
                        },
                        "email": {
                            "title": "Email Address",
                            "description": "Primary email address.",
                            "type": "string"
                        }
                    },
                    "required": [
                        "name",
                        "phone",
                        "email"
                    ]
                },
                "education": {
                    "title": "Education History",
                    "description": "Structured table of educational qualifications.",
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "program": {
                                "title": "Program",
                                "description": "Name of the degree or qualification.",
                                "type": "string"
                            },
                            "institution": {
                                "title": "Institution",
                                "description": "Name of the institution where the program was completed.",
                                "type": "string"
                            },
                            "year": {
                                "title": "Year of Completion",
                                "description": "Year the program was completed.",
                                "type": "string"
                            }
                        },
                        "required": [
                            "program",
                            "institution",
                            "year"
                        ]
                    }
                },
                "skills": {
                    "title": "Technical Skills",
                    "description": "List of technical skills mentioned in the document.",
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "professional_experience": {
                    "title": "Professional Experience",
                    "description": "Summary of up to five most relevant professional experiences.",
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "title": {
                                "title": "Position Title",
                                "description": "Job or internship title.",
                                "type": "string"
                            },
                            "organization": {
                                "title": "Organization",
                                "description": "Name of the organization.",
                                "type": "string"
                            },
                            "start_date": {
                                "title": "Start Date",
                                "description": "Start date of the experience (month/year or year).",
                                "type": "string"
                            },
                            "end_date": {
                                "title": "End Date",
                                "description": "End date of the experience (month/year or year, or 'Present').",
                                "type": "string"
                            },
                            "summary": {
                                "title": "Summary",
                                "description": "Brief summary of responsibilities or achievements.",
                                "type": "string"
                            }
                        },
                        "required": [
                            "title",
                            "organization",
                            "start_date",
                            "end_date",
                            "summary"
                        ]
                    }
                },
                "projects": {
                    "title": "Projects",
                    "description": "List of up to five most relevant projects.",
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {
                                "title": "Project Name",
                                "description": "Title of the project.",
                                "type": "string"
                            },
                            "summary": {
                                "title": "Project Summary",
                                "description": "Brief description of the project.",
                                "type": "string"
                            }
                        },
                        "required": [
                            "name",
                            "summary"
                        ]
                    }
                }
            },
            "required": [
                "personal_info",
                "education",
                "skills",
                "professional_experience",
                "projects"
            ]
        }
    
    def parse_resume_with_va_api(self, pdf_file_content: bytes) -> Dict[str, Any]:
        """
        Parse resume PDF using VA API and extract structured data.
        
        Args:
            pdf_file_content: PDF file content as bytes
            
        Returns:
            Dictionary containing:
            - 'success': bool indicating if parsing was successful
            - 'structured_data': extracted structured data from VA API
            - 'markdown': markdown content from parsing step
            - 'error': error message if parsing failed
        """
        try:
            # Step 1: Parse the document to get markdown
            pdf_file = io.BytesIO(pdf_file_content)
            pdf_file.seek(0)  # Ensure file pointer is at the start
            parse_response = requests.post(
                url="https://api.va.landing.ai/v1/ade/parse",
                headers=self.va_headers,
                files=[("document", ("resume.pdf", pdf_file, "application/pdf"))],
                data={"model": "dpt-2-latest"},
                timeout=60
            )
            parse_response.raise_for_status()
            parse_result = parse_response.json()
            
            if "markdown" not in parse_result:
                raise ValueError("VA API parse response missing 'markdown' field")
            
            markdown_content = parse_result["markdown"]
            
            # Step 2: Extract structured fields using the schema
            markdown_file = io.BytesIO(markdown_content.encode('utf-8'))
            markdown_file.seek(0)  # Ensure file pointer is at the start
            extract_response = requests.post(
                url="https://api.va.landing.ai/v1/ade/extract",
                headers=self.va_headers,
                files=[("markdown", ("resume.md", markdown_file, "text/markdown"))],
                data={"schema": json.dumps(self._va_extraction_schema)},
                timeout=60
            )
            extract_response.raise_for_status()
            extract_result = extract_response.json()
            
            # Handle different response structures
            if isinstance(extract_result, dict):
                extracted_data = (
                    extract_result.get("extraction") or
                    extract_result.get("data") or
                    extract_result.get("result") or
                    extract_result.get("extracted") or
                    extract_result
                )
            else:
                extracted_data = extract_result
            
            return {
                "success": True,
                "structured_data": extracted_data,
                "markdown": markdown_content
            }
            
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": f"VA API request failed: {str(e)}",
                "structured_data": None,
                "markdown": None
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to parse resume: {str(e)}",
                "structured_data": None,
                "markdown": None
            }
    
    def _calculate_experience(self, experience_list: list) -> Tuple[Optional[float], Optional[str], Optional[str]]:
        """Calculate total experience years and extract latest role/company."""
        if not experience_list:
            return None, None, None
        
        latest_exp = experience_list[0]
        latest_role = latest_exp.get("title")
        latest_company = latest_exp.get("organization")
        
        try:
            total_months = 0
            now = datetime.now()
            
            for exp in experience_list:
                start_date = exp.get("start_date", "")
                end_date = exp.get("end_date", "Present")
                
                if start_date:
                    start_year_match = re.search(r'(\d{4})', start_date)
                    if start_year_match:
                        start_year = int(start_year_match.group(1))
                        
                        if end_date and end_date.lower() != "present":
                            end_year_match = re.search(r'(\d{4})', end_date)
                            if end_year_match:
                                end_year = int(end_year_match.group(1))
                                total_months += (end_year - start_year) * 12
                        else:
                            total_months += (now.year - start_year) * 12 + now.month
            
            total_years = round(total_months / 12, 1) if total_months > 0 else None
            return total_years, latest_role, latest_company
        except Exception:
            return None, latest_role, latest_company
    
    def _format_education(self, education_list: list) -> str:
        """Format education list into a readable string."""
        if not education_list:
            return ""
        
        formatted = []
        for edu in education_list:
            program = edu.get("program", "")
            institution = edu.get("institution", "")
            year = edu.get("year", "")
            
            parts = [p for p in [program, institution, year] if p]
            if parts:
                formatted.append(" - ".join(parts))
        
        return "; ".join(formatted)
    
    def _format_experience(self, experience_list: list) -> str:
        """Format professional experience list into a readable string."""
        if not experience_list:
            return ""
        
        formatted = []
        for exp in experience_list:
            title = exp.get("title", "")
            organization = exp.get("organization", "")
            start_date = exp.get("start_date", "")
            end_date = exp.get("end_date", "")
            
            parts = [p for p in [title, organization, f"{start_date} - {end_date}"] if p]
            if parts:
                formatted.append(" | ".join(parts))
        
        return "; ".join(formatted)
    
    def autofill_form(self, pdf_file_content: bytes) -> Dict[str, Any]:
        """
        Parse PDF resume and return auto-filled form data.
        
        Args:
            pdf_file_content: PDF file content as bytes
            
        Returns:
            Dictionary containing:
            - 'success': bool indicating if autofill was successful
            - 'form_data': dictionary with form fields and values
            - 'error': error message if autofill failed
        """
        try:
            # Parse resume using VA API
            va_result = self.parse_resume_with_va_api(pdf_file_content)
            
            if not va_result.get("success"):
                return {
                    "success": False,
                    "error": va_result.get("error", "Failed to parse resume"),
                    "form_data": None
                }
            
            extracted_data = va_result.get("structured_data", {})
            if not extracted_data:
                return {
                    "success": False,
                    "error": "No data extracted from resume",
                    "form_data": None
                }
            
            # Extract data from structured response
            personal_info = extracted_data.get("personal_info", {})
            education_list = extracted_data.get("education", [])
            skills_list = extracted_data.get("skills", [])
            experience_list = extracted_data.get("professional_experience", [])
            projects_list = extracted_data.get("projects", [])
            
            # Calculate years of experience
            years_of_experience, latest_role, latest_company = self._calculate_experience(experience_list)
            
            # Build form data
            form_data = {
                "full_name": personal_info.get("name", ""),
                "email_address": personal_info.get("email", ""),
                "phone_number": personal_info.get("phone", ""),
                "skills": ", ".join(skills_list) if skills_list else "",
                "education": self._format_education(education_list),
                "years_of_experience": str(years_of_experience) if years_of_experience else "",
                "professional_experience": self._format_experience(experience_list),
                "projects": "; ".join([f"{p.get('name', '')}: {p.get('summary', '')}" for p in projects_list]) if projects_list else ""
            }
            
            return {
                "success": True,
                "form_data": form_data,
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to autofill form: {str(e)}",
                "form_data": None
            }
