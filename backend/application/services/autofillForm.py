import io
import os
import json
import re
from collections import defaultdict
from typing import Dict, Any, Optional, Tuple, List
from datetime import datetime

import requests
import pdfplumber  # currently unused but kept for potential future PDF parsing enhancements


class AutofillFormService:
    """Service class for auto-filling application forms from PDF resumes using VA API."""
    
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
        va_api_key = os.environ.get("VA_API_KEY")
        if not va_api_key:
            return {
                "success": False,
                "error": "VA_API_KEY not found in environment variables.",
                "structured_data": None,
                "markdown": None,
            }
        
        headers = {"Authorization": f"Basic {va_api_key}"}
        
        # Schema provided in the user snippet
        schema: Dict[str, Any] = {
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
                            "type": "string",
                        },
                        "institution": {
                            "title": "Primary Institution",
                            "description": "The main academic institution associated with the individual.",
                            "type": "string",
                        },
                        "phone": {
                            "title": "Phone Number",
                            "description": "Contact phone number.",
                            "type": "string",
                        },
                        "email": {
                            "title": "Email Address",
                            "description": "Primary email address.",
                            "type": "string",
                        },
                    },
                    "required": ["name", "institution", "phone", "email"],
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
                                "type": "string",
                            },
                            "institution": {
                                "title": "Institution",
                                "description": "Name of the institution where the program was completed.",
                                "type": "string",
                            },
                            "year": {
                                "title": "Year of Completion",
                                "description": "Year the program was completed.",
                                "type": "string",
                            },
                        },
                        "required": ["program", "institution", "year"],
                    },
                },
                "skills": {
                    "title": "Technical Skills",
                    "description": "List of technical skills mentioned in the document.",
                    "type": "array",
                    "items": {"type": "string"},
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
                                "type": "string",
                            },
                            "organization": {
                                "title": "Organization",
                                "description": "Name of the organization.",
                                "type": "string",
                            },
                            "start_date": {
                                "title": "Start Date",
                                "description": "Start date of the experience (month/year or year).",
                                "type": "string",
                            },
                            "end_date": {
                                "title": "End Date",
                                "description": "End date of the experience (month/year or year, or 'Present').",
                                "type": "string",
                            },
                            "summary": {
                                "title": "Summary",
                                "description": "Brief summary of responsibilities or achievements.",
                                "type": "string",
                            },
                        },
                        "required": ["title", "organization", "start_date", "end_date", "summary"],
                    },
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
                                "type": "string",
                            },
                            "summary": {
                                "title": "Project Summary",
                                "description": "Brief description of the project.",
                                "type": "string",
                            },
                        },
                        "required": ["name", "summary"],
                    },
                },
                "professional_summary": {
                    "title": "Professional Summary",
                    "description": "Executive summary or overview of the candidate's profile.",
                    "type": "string",
                },
                "achievements": {
                    "title": "Achievements",
                    "description": "List of notable achievements or awards.",
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
            "required": [
                "personal_info",
                "education",
                "skills",
                "professional_experience",
                "projects",
            ],
        }
        
        try:
            # Step 1: Parse the document to get markdown
            pdf_file = io.BytesIO(pdf_file_content)
            pdf_file.seek(0)
            parse_response = requests.post(
                url="https://api.va.landing.ai/v1/ade/parse",
                headers=headers,
                files=[("document", ("resume.pdf", pdf_file, "application/pdf"))],
                data={"model": "dpt-2-latest"},
                timeout=60,
            )
            parse_response.raise_for_status()
            parse_result = parse_response.json()
            
            if "markdown" not in parse_result:
                raise ValueError("VA API parse response missing 'markdown' field")
            
            markdown_content = parse_result["markdown"]
            
            # Step 2: Extract structured fields using the schema
            markdown_file = io.BytesIO(markdown_content.encode("utf-8"))
            markdown_file.seek(0)
            extract_response = requests.post(
                url="https://api.va.landing.ai/v1/ade/extract",
                headers=headers,
                files=[("markdown", ("resume.md", markdown_file, "text/markdown"))],
                data={"schema": json.dumps(schema)},
                timeout=60,
            )
            extract_response.raise_for_status()
            extract_result = extract_response.json()
            
            if isinstance(extract_result, dict):
                structured_data = (
                    extract_result.get("extraction")
                    or extract_result.get("data")
                    or extract_result.get("result")
                    or extract_result.get("extracted")
                    or extract_result
                )
            else:
                structured_data = extract_result
            
            return {
                "success": True,
                "structured_data": structured_data if isinstance(structured_data, dict) else {},
                "markdown": markdown_content,
                "error": None,
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": f"VA API request failed: {str(e)}",
                "structured_data": None,
                "markdown": None,
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"VA API parsing failed: {str(e)}",
                "structured_data": None,
                "markdown": None,
            }
    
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
            professional_summary = (
                extracted_data.get("professional_summary")
                or extracted_data.get("professionalSummary")
                or ""
            )
            achievements_list = extracted_data.get("achievements", [])
            
            # Calculate years of experience
            years_of_experience, latest_role, latest_company = self._calculate_experience(experience_list)
            
            # Build form data (for UI autofill)
            form_data = {
                "full_name": personal_info.get("name", ""),
                "email_address": personal_info.get("email", ""),
                "phone_number": personal_info.get("phone", ""),
                "skills": ", ".join(skills_list) if skills_list else "",
                "education": self._format_education(education_list),
                "years_of_experience": str(years_of_experience) if years_of_experience else "",
                "professional_experience": self._format_experience(experience_list),
                "projects": "; ".join(
                    [f"{p.get('name', '')}: {p.get('summary', '')}" for p in projects_list]
                )
                if projects_list
                else "",
                "professional_summary": professional_summary,
                "achievements": "; ".join(achievements_list) if achievements_list else "",
            }
            
            # Structured data suitable for saving into Profile model
            structured_profile_data = {
                "personal_info": personal_info,
                "education": education_list,
                "skills": skills_list,
                "professional_experience": experience_list,
                "projects": projects_list,
                "professional_summary": professional_summary,
                "achievements": achievements_list,
            }
            
            return {
                "success": True,
                "form_data": form_data,
                "structured_data": structured_profile_data,
                "error": None,
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to autofill form: {str(e)}",
                "form_data": None,
                "structured_data": None,
            }


    def _calculate_experience(self, experience_list: List[Dict[str, Any]]) -> Tuple[Optional[float], Optional[str], Optional[str]]:
        """Calculate total experience in years and extract latest role/company."""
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
                    # Extract a 4-digit year from the start_date string
                    start_year_match = re.search(r"(\d{4})", start_date)
                    if start_year_match:
                        start_year = int(start_year_match.group(1))
                        
                        if end_date and str(end_date).lower() != "present":
                            # Extract a 4-digit year from the end_date string
                            end_year_match = re.search(r"(\d{4})", str(end_date))
                            if end_year_match:
                                end_year = int(end_year_match.group(1))
                                total_months += (end_year - start_year) * 12
                        else:
                            total_months += (now.year - start_year) * 12 + now.month
            
            total_years = round(total_months / 12, 1) if total_months > 0 else None
            return total_years, latest_role, latest_company
        except Exception:
            return None, latest_role, latest_company

    def _format_education(self, education_list: List[Dict[str, Any]]) -> str:
        """Format education entries into a single string for display."""
        if not education_list:
            return ""
        parts: List[str] = []
        for edu in education_list:
            if not isinstance(edu, dict):
                continue
            program = edu.get("program") or ""
            institution = edu.get("institution") or ""
            year = edu.get("year") or ""
            segment = ", ".join([x for x in [program, institution, year] if x])
            if segment:
                parts.append(segment)
        return " | ".join(parts)

    def _format_experience(self, experience_list: List[Dict[str, Any]]) -> str:
        """Format experience entries into a single string for display."""
        if not experience_list:
            return ""
        parts: List[str] = []
        for exp in experience_list:
            if not isinstance(exp, dict):
                continue
            title = exp.get("title") or ""
            org = exp.get("organization") or ""
            start = exp.get("start_date") or ""
            end = exp.get("end_date") or ""
            summary = exp.get("summary") or ""
            segment_main = ", ".join([x for x in [title, org] if x])
            dates = " - ".join([x for x in [start, end] if x])
            segment = " | ".join([x for x in [segment_main, dates, summary] if x])
            if segment:
                parts.append(segment)
        return " || ".join(parts)
