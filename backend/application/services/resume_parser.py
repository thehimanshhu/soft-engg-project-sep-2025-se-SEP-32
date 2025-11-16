import os
import json
import io
import re
from typing import Dict, Any, Optional, Tuple
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from PyPDF2 import PdfReader

from ..models import db, Application, JobPost, ResumeParsingData
from ..storage import get_signed_resume_url

load_dotenv()


class ResumeParserService:
    """Service class for AI-powered resume parsing and analysis using VA API and Gemini."""
    
    def __init__(self):
        # Initialize VA API key
        self.va_api_key = os.environ.get("VA_API_KEY")
        if not self.va_api_key:
            raise ValueError(
                "VA_API_KEY not found in environment variables. "
                "Please set your VA API key in the .env file."
            )
        self.va_headers = {"Authorization": f"Basic {self.va_api_key}"}

        # Initialize Gemini API key
        self.api_key = os.environ.get("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables.")
        
        try:
            # Try to initialize with gemini-2.5-flash-lite first, fallback to gemini-2.5-flash
            try:
                self.model = ChatGoogleGenerativeAI(
                    model='gemini-2.5-flash-lite',
                    google_api_key=self.api_key,
                    temperature=0.1,
                    top_p=0.95,
                    top_k=40,
                    max_output_tokens=8192,
                )
            except Exception:
                self.model = ChatGoogleGenerativeAI(
                    model='gemini-2.5-flash',
                    google_api_key=self.api_key,
                    temperature=0.1,
                    top_p=0.95,
                    top_k=40,
                    max_output_tokens=8192,
                )
        except Exception as e:
            print(f"[ERROR] Failed to initialize Gemini: {e}")
            import traceback
            print(f"[ERROR] Traceback:\n{traceback.format_exc()}")
            raise
        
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
                        "institution": {
                            "title": "Primary Institution",
                            "description": "The main academic institution associated with the individual.",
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
                        "institution",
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
    
    def extract_text_from_pdf(self, pdf_file_content: bytes) -> Optional[str]:
        """Fallback method to extract text from PDF using PyPDF2."""
        try:
            pdf_file = io.BytesIO(pdf_file_content)
            reader = PdfReader(pdf_file)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""
            return text.strip()
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return None
    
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
                "structured_data": extracted_data if isinstance(extracted_data, dict) else {},
                "markdown": markdown_content
            }
            
        except requests.exceptions.RequestException as e:
            error_msg = f"VA API request failed: {str(e)}"
            print(f"[ERROR] {error_msg}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    print(f"[ERROR] VA API error response: {e.response.json()}")
                except:
                    print(f"[ERROR] VA API error response text: {e.response.text[:500]}")
            return {"success": False, "error": error_msg, "structured_data": None, "markdown": None}
        except Exception as e:
            error_msg = f"VA API parsing failed: {str(e)}"
            print(f"[ERROR] {error_msg}")
            import traceback
            print(f"[ERROR] Traceback:\n{traceback.format_exc()}")
            return {"success": False, "error": error_msg, "structured_data": None, "markdown": None}

    def _fetch_file_bytes(self, file_url_or_path: str) -> Optional[bytes]:
        """Fetch bytes from an HTTP(S) URL or read from a local filesystem path."""
        if not file_url_or_path:
            return None
        try:
            if file_url_or_path.lower().startswith(("http://", "https://")):
                resp = requests.get(file_url_or_path, timeout=30)
                resp.raise_for_status()
                return resp.content
            with open(file_url_or_path, "rb") as f:
                return f.read()
        except Exception as e:
            print(f"Error fetching file '{file_url_or_path}': {e}")
            return None
    
    def _analyze_resume_with_gemini(self, resume_text: str, job_description: str) -> Dict[str, Any]:
        """
        Analyze the resume and make a screening decision using Gemini.
        
        Args:
            resume_text: Extracted resume text
            job_description: Job description text
            
        Returns:
            Dictionary with analysis and decision
        """
        if not job_description or not job_description.strip():
            return {
                "analysis": {"error": "Job description is empty or missing"},
                "decision": "Error in Analysis",
                "success": False
            }
        if not resume_text or not resume_text.strip():
            return {
                "analysis": {"error": "Resume text is empty or missing"},
                "decision": "Error in Analysis",
                "success": False
            }
        
        prompt = f"""You are an expert HR analyst. Your task is to analyze a resume against a job description and decide if the candidate is eligible for a Level 1 screening.

**Decision Criteria:**
A candidate is "Eligible for Level 1 Screening" if they meet most of these criteria:
- Skills Match is above 60%.
- They have some relevant project or internship experience.
- Their educational background is relevant.
Otherwise, they are "Not Eligible".

**Job Description:**
{job_description}

**Resume:**
{resume_text}

**Instructions for Output:**
Provide your output ONLY as a single, valid JSON object. Do not include any other text, explanations, or markdown formatting like ```json.
The JSON object must have the following keys:
- "Skills Match": A percentage (0-100) of how well skills match.
- "Experience Match": A summary of relevant experience.
- "Education Match": A summary of their educational background alignment.
- "Overall Impression": A brief summary of strengths and weaknesses.
- "Red Flags": Any potential concerns.
- "Decision": Your final verdict, either "Eligible for Level 1 Screening" or "Not Eligible".

Your entire response must be a single JSON object."""

        response = None
        try:
            response = self.model.invoke(prompt)
            
            # langchain returns AIMessage with .content attribute
            if not hasattr(response, 'content') or not response.content:
                raise ValueError("Gemini response is empty or invalid")
            
            content = response.content.replace("```json", "").replace("```", "").strip()
            if not content:
                raise ValueError("Response content is empty after cleaning")
            
            analysis_dict = json.loads(content)
            decision = analysis_dict.get("Decision", "Error: Decision not found in analysis")
            
            return {"analysis": analysis_dict, "decision": decision, "success": True}
            
        except json.JSONDecodeError as je:
            raw_content = response.content[:1000] if (response and hasattr(response, 'content') and response.content) else "No response"
            return {
                "analysis": {"error": f"Could not parse analysis as JSON: {str(je)}", "raw_content": raw_content},
                "decision": "Error in Analysis",
                "success": False
            }
        except Exception as e:
            raw_content = "N/A"
            if response and hasattr(response, 'content') and response.content:
                raw_content = response.content[:1000]
            elif response and hasattr(response, 'response_metadata'):
                raw_content = str(response.response_metadata)
            
            return {
                "analysis": {
                    "error": f"Gemini API error: {type(e).__name__}: {str(e)}",
                    "raw_content": raw_content
                },
                "decision": "Error in Analysis",
                "success": False
            }
    
    def _extract_resume_text(self, pdf_file_content: bytes, va_result: Dict[str, Any]) -> Optional[str]:
        """Extract resume text from VA API result or fallback to PyPDF2."""
        if va_result.get("success") and va_result.get("markdown"):
            return va_result["markdown"]
        
        print("[WARNING] VA API parsing failed or empty markdown, falling back to PyPDF2")
        return self.extract_text_from_pdf(pdf_file_content)

    def _calculate_match_scores(
        self,
        job_post: Any,
        resume_skills: list,
        resume_education: list,
        resume_experience_years: Optional[float]
    ) -> Dict[str, Optional[int]]:
        """
        Calculate match scores by comparing resume data with job description requirements.
        
        Returns:
            Dictionary with scores: skills_overlap_score, education_level_score,
            experience_relevance_score, total_calculated_score, overall_fit_score
        """
        scores = {
            "skills_overlap_score": None,
            "education_level_score": None,
            "experience_relevance_score": None,
            "total_calculated_score": None,
            "overall_fit_score": None
        }
        
        try:
            # 1. Calculate Skills Overlap Score
            if resume_skills:
                # Extract required skills from JD
                jd_skills_text = job_post.required_skills or ""
                jd_description = job_post.description or ""
                
                # Parse skills from required_skills field (could be comma-separated, newline-separated, etc.)
                jd_skills = []
                if jd_skills_text:
                    # Split by common delimiters
                    jd_skills = [
                        skill.strip().lower()
                        for skill in re.split(r'[,;\n\r|]', jd_skills_text)
                        if skill.strip()
                    ]
                
                # Also extract skills from description if needed (look for common patterns)
                if jd_description and not jd_skills:
                    # Try to find skills mentioned in description
                    skill_patterns = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b', jd_description)
                    jd_skills.extend([s.lower() for s in skill_patterns if len(s) > 2])
                
                # Normalize resume skills
                resume_skills_normalized = [str(skill).strip().lower() for skill in resume_skills if skill]
                
                # Calculate overlap with fuzzy matching
                if jd_skills:
                    matched_skills = set()
                    jd_skills_set = set(jd_skills)
                    
                    # Exact matches
                    matched_skills.update(set(resume_skills_normalized) & jd_skills_set)
                    
                    # Partial/substring matching for similar skills
                    for jd_skill in jd_skills:
                        for resume_skill in resume_skills_normalized:
                            # Check if one contains the other (case-insensitive)
                            if jd_skill in resume_skill or resume_skill in jd_skill:
                                matched_skills.add(jd_skill)
                                matched_skills.add(resume_skill)
                            # Check for word-level matches (e.g., "Python" matches "Python Programming")
                            jd_words = set(jd_skill.split())
                            resume_words = set(resume_skill.split())
                            if jd_words and resume_words and (jd_words & resume_words):
                                matched_skills.add(jd_skill)
                                matched_skills.add(resume_skill)
                    
                    # Calculate overlap ratio
                    unique_jd_skills = len(jd_skills_set)
                    if unique_jd_skills > 0:
                        # Count how many JD skills were matched
                        matched_jd_skills = len([s for s in jd_skills_set if s in matched_skills])
                        overlap_ratio = matched_jd_skills / unique_jd_skills
                        scores["skills_overlap_score"] = min(100, int(overlap_ratio * 100))
                    else:
                        scores["skills_overlap_score"] = 50
                else:
                    # If no JD skills specified, give a neutral score
                    scores["skills_overlap_score"] = 50
            
            # 2. Calculate Education Level Score
            if resume_education:
                jd_education = (job_post.education_level or "").lower()
                
                if jd_education:
                    # Education hierarchy (higher is better)
                    education_hierarchy = {
                        "phd": 5, "doctorate": 5, "ph.d": 5, "ph.d.": 5,
                        "master": 4, "masters": 4, "ms": 4, "m.sc": 4, "mba": 4, "m.a": 4, "m.a.": 4,
                        "bachelor": 3, "bachelors": 3, "bs": 3, "b.sc": 3, "ba": 3, "b.a": 3, "b.a.": 3,
                        "associate": 2, "diploma": 2, "certificate": 1, "high school": 1
                    }
                    
                    # Find highest education level in resume
                    resume_education_text = " ".join([
                        (edu.get("degree") or "") + " " + (edu.get("field_of_study") or "")
                        for edu in resume_education
                        if edu and isinstance(edu, dict)
                    ]).lower()
                    
                    resume_level = 0
                    for edu_key, level in education_hierarchy.items():
                        if edu_key in resume_education_text:
                            resume_level = max(resume_level, level)
                    
                    # Find required education level
                    jd_level = 0
                    for edu_key, level in education_hierarchy.items():
                        if edu_key in jd_education:
                            jd_level = max(jd_level, level)
                    
                    if jd_level > 0:
                        if resume_level >= jd_level:
                            # Candidate meets or exceeds requirement
                            scores["education_level_score"] = 100
                        else:
                            # Partial credit based on how close they are
                            scores["education_level_score"] = max(0, int((resume_level / jd_level) * 100))
                    else:
                        scores["education_level_score"] = 50  # Neutral if JD doesn't specify
                else:
                    scores["education_level_score"] = 50  # Neutral if JD doesn't specify
            
            # 3. Calculate Experience Relevance Score
            if resume_experience_years is not None:
                jd_experience = job_post.experience_years or ""
                
                if jd_experience:
                    # Extract years from JD (e.g., "3-5 years", "5+ years", "3 years minimum", "3 to 5 years")
                    # Try to find a range first (e.g., "3-5" or "3 to 5")
                    range_match = re.search(r'(\d+(?:\.\d+)?)\s*[-–—to]+\s*(\d+(?:\.\d+)?)', jd_experience, re.IGNORECASE)
                    if range_match:
                        # Use the minimum requirement from the range
                        jd_years = float(range_match.group(1))
                        jd_years_max = float(range_match.group(2))
                    else:
                        # Try to find a single number
                        jd_years_match = re.search(r'(\d+(?:\.\d+)?)', jd_experience)
                        if jd_years_match:
                            jd_years = float(jd_years_match.group(1))
                            jd_years_max = jd_years
                        else:
                            jd_years = None
                    
                    if jd_years is not None:
                        if resume_experience_years >= jd_years_max:
                            # Candidate exceeds maximum requirement
                            scores["experience_relevance_score"] = 100
                        elif resume_experience_years >= jd_years:
                            # Candidate meets minimum requirement
                            # Score between 80-100 based on how close to max
                            if jd_years_max > jd_years:
                                progress = (resume_experience_years - jd_years) / (jd_years_max - jd_years)
                                scores["experience_relevance_score"] = 80 + int(progress * 20)
                            else:
                                scores["experience_relevance_score"] = 100
                        else:
                            # Partial credit based on how close they are to minimum
                            ratio = resume_experience_years / jd_years
                            scores["experience_relevance_score"] = max(0, min(79, int(ratio * 80)))
                    else:
                        # Couldn't parse JD experience, give neutral score
                        scores["experience_relevance_score"] = 50
                else:
                    scores["experience_relevance_score"] = 50  # Neutral if JD doesn't specify
            
            # 4. Calculate Total Calculated Score (average of the three scores)
            score_values = [
                scores["skills_overlap_score"],
                scores["education_level_score"],
                scores["experience_relevance_score"]
            ]
            valid_scores = [s for s in score_values if s is not None]
            
            if valid_scores:
                scores["total_calculated_score"] = int(sum(valid_scores) / len(valid_scores))
            else:
                scores["total_calculated_score"] = None
            
            # 5. Overall Fit Score (same as total calculated score, or could be weighted differently)
            scores["overall_fit_score"] = scores["total_calculated_score"]
        
        except Exception as e:
            print(f"[ERROR] Error calculating match scores: {e}")
            import traceback
            print(f"[ERROR] Traceback:\n{traceback.format_exc()}")
            # Return scores with None values if calculation fails
            pass
        
        return scores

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

    def _extract_red_flags(self, analysis: Dict[str, Any]) -> list:
        """Extract red flags from analysis result."""
        red_flags_value = analysis.get("Red Flags")
        if not red_flags_value:
            return []
        
        if isinstance(red_flags_value, list):
            return [str(flag).strip() for flag in red_flags_value if flag and str(flag).strip()]
        
        if isinstance(red_flags_value, str) and red_flags_value.strip():
            if red_flags_value.strip().lower() not in ["none", "none identified.", "none identified", "n/a", "na"]:
                return [red_flags_value.strip()]
        
        return []

    def _build_structured_output(
        self,
        va_result: Dict[str, Any],
        analysis_result: Dict[str, Any],
        personal_info: Dict,
        education_list: list,
        skills_list: list,
        experience_list: list,
        projects_list: list,
        total_experience_years: Optional[float],
        latest_role: Optional[str],
        latest_company: Optional[str],
        match_scores: Dict[str, Optional[int]],
        processing_time_ms: int,
        finished_at: datetime
    ) -> Dict[str, Any]:
        """Build the structured output dictionary."""
        now_iso = finished_at.replace(microsecond=0).isoformat().replace("+00:00", "Z")
        
        ai_assessment_summary = None
        if isinstance(analysis_result.get("analysis"), dict):
            try:
                ai_assessment_summary = json.dumps(analysis_result["analysis"], ensure_ascii=False)
            except Exception:
                ai_assessment_summary = str(analysis_result["analysis"])
        else:
            ai_assessment_summary = str(analysis_result.get("analysis"))

        # Map education and experience to expected format
        education_history = [
            {
                "degree": edu.get("program") or edu.get("degree") or "",
                "institution": edu.get("institution") or edu.get("school") or "",
                "year": edu.get("year") or edu.get("end_date") or "",
                "field_of_study": edu.get("field_of_study") or edu.get("field") or None,
                "gpa": edu.get("gpa") or None
            }
            for edu in education_list
            if edu and isinstance(edu, dict)
        ]
        
        work_experience = [
            {
                "title": exp.get("title") or exp.get("position") or "",
                "company": exp.get("organization") or exp.get("company") or "",
                "start_date": exp.get("start_date") or exp.get("startDate") or "",
                "end_date": exp.get("end_date") or exp.get("endDate") or "",
                "description": exp.get("summary") or exp.get("description") or "",
                "location": exp.get("location") or None
            }
            for exp in experience_list
            if exp and isinstance(exp, dict)
        ]
        
        red_flags = self._extract_red_flags(analysis_result.get("analysis", {}))

        return {
            "parsing_audit": {
                "model_version": "dpt-2-latest (VA API) + gemini-2.0-flash",
                "parsing_status": "Success" if (va_result.get("success") and analysis_result.get("success")) else "Failed",
                "parsed_at": now_iso,
                "error_log": None if (va_result.get("success") and analysis_result.get("success")) else {
                    "va_api_error": va_result.get("error") if not va_result.get("success") else None,
                    "analysis_error": analysis_result.get("analysis", {}) if not analysis_result.get("success") else None
                },
                "processing_time_ms": processing_time_ms,
            },
            "extraction_summary": {
                "total_experience_years": total_experience_years,
                "latest_role": latest_role,
                "latest_company": latest_company,
                "is_prefill_successful": bool(va_result.get("success") and analysis_result.get("success")),
                "red_flags": red_flags,
                "ai_tags": skills_list[:10] if skills_list else [],
            },
            "structured_data": {
                "contact_info": {
                    "name": personal_info.get("name") if personal_info else None,
                    "email": personal_info.get("email") if personal_info else None,
                    "phone": personal_info.get("phone") if personal_info else None,
                    "linkedin_url": None,
                    "portfolio_url": None,
                },
                "skills": [skill for skill in skills_list if skill] if skills_list else [],
                "education_history": education_history,
                "work_experience": work_experience,
                "projects": [
                    {
                        "name": proj.get("name") or proj.get("title") or "",
                        "description": proj.get("summary") or proj.get("description") or "",
                        "technologies": proj.get("technologies", []) if isinstance(proj.get("technologies"), list) else []
                    }
                    for proj in projects_list
                    if proj and isinstance(proj, dict)
                ],
            },
            "ai_assessment": {
                "ai_summary": ai_assessment_summary,
                "overall_fit_score": match_scores.get("overall_fit_score"),
                "match_breakdown": {
                    "personal_info_score": bool(personal_info),
                    "education_score": len(education_list),
                    "skills_score": len(skills_list),
                    "experience_score": len(experience_list),
                    "projects_score": len(projects_list),
                },
            },
        }

    def process_application(self, application_id: str) -> Dict[str, Any]:
        """
        Load Application, fetch resume from resume_storage_path (via signed URL), analyze against its JobPost,
        and persist structured output into ResumeParsingData.ai_output_structured.
        """
        # 1) Load application and job
        application: Optional[Application] = Application.query.get(application_id)
        if not application:
            return {"success": False, "error": "Application not found", "status": 404}

        job_post: Optional[JobPost] = JobPost.query.get(application.job_id)
        if not job_post:
            return {"success": False, "error": "Related job post not found", "status": 404}

        # 2) Get resume file URL from storage path and fetch resume bytes
        if not application.resume_storage_path:
            return {"success": False, "error": "Resume file not uploaded for this application", "status": 400}
        
        signed_url = get_signed_resume_url(application.resume_storage_path, expiry_seconds=300)
        if not signed_url:
            return {"success": False, "error": "Failed to generate resume file URL", "status": 500}
        
        resume_bytes = self._fetch_file_bytes(signed_url)
        if not resume_bytes:
            return {"success": False, "error": "Failed to fetch resume file bytes", "status": 400}

        # 3) Parse resume using VA API and analyze
        va_result = self.parse_resume_with_va_api(resume_bytes)
        resume_text = self._extract_resume_text(resume_bytes, va_result)
        
        if not resume_text:
            return {"success": False, "error": "Failed to extract text from resume PDF", "status": 400}

        started_at = datetime.now(timezone.utc)
        analysis_result = self._analyze_resume_with_gemini(resume_text, job_post.description or "")
        finished_at = datetime.now(timezone.utc)
        processing_time_ms = int((finished_at - started_at).total_seconds() * 1000)

        # 4) Extract structured data and build output
        va_structured = va_result.get("structured_data", {}) if va_result.get("success") else {}
        
        personal_info = (va_structured.get("personal_info") or va_structured.get("personalInfo") or {}) if va_structured else {}
        education_list = (va_structured.get("education") or va_structured.get("educationHistory") or []) if va_structured else []
        skills_list = (va_structured.get("skills") or va_structured.get("technicalSkills") or []) if va_structured else []
        experience_list = (va_structured.get("professional_experience") or va_structured.get("professionalExperience") or va_structured.get("work_experience") or []) if va_structured else []
        projects_list = va_structured.get("projects", []) if va_structured else []
        
        # Ensure correct types
        personal_info = personal_info if isinstance(personal_info, dict) else {}
        education_list = education_list if isinstance(education_list, list) else []
        skills_list = skills_list if isinstance(skills_list, list) else []
        experience_list = experience_list if isinstance(experience_list, list) else []
        projects_list = projects_list if isinstance(projects_list, list) else []
        
        total_experience_years, latest_role, latest_company = self._calculate_experience(experience_list)
        
        # Map education to expected format for match score calculation
        education_history = [
            {
                "degree": edu.get("program") or edu.get("degree") or "",
                "institution": edu.get("institution") or edu.get("school") or "",
                "year": edu.get("year") or edu.get("end_date") or "",
                "field_of_study": edu.get("field_of_study") or edu.get("field") or None,
                "gpa": edu.get("gpa") or None
            }
            for edu in education_list
            if edu and isinstance(edu, dict)
        ]
        
        match_scores = self._calculate_match_scores(
            job_post=job_post,
            resume_skills=skills_list,
            resume_education=education_history,
            resume_experience_years=total_experience_years
        )

        structured_output = self._build_structured_output(
            va_result, analysis_result, personal_info, education_list, skills_list,
            experience_list, projects_list, total_experience_years, latest_role,
            latest_company, match_scores, processing_time_ms, finished_at
        )

        # 5) Upsert ResumeParsingData
        parsing_row: Optional[ResumeParsingData] = ResumeParsingData.query.filter_by(application_id=application.id).first()
        if parsing_row is None:
            parsing_row = ResumeParsingData(
                application_id=application.id,
                ai_output_structured=structured_output,
            )
            db.session.add(parsing_row)
        else:
            parsing_row.ai_output_structured = structured_output

        db.session.commit()

        return {
            "success": True,
            "application_id": str(application.id),
            "job_id": str(application.job_id),
            "ai_output_structured": structured_output,
        }