import io
import re
from collections import defaultdict
from typing import Dict, Any, Optional, Tuple, List
from datetime import datetime
import pdfplumber


class AutofillFormService:
    """Service class for auto-filling application forms from PDF resumes."""
    
    def parse_resume_with_va_api(self, pdf_file_content: bytes) -> Dict[str, Any]:
        """Parse resume PDF locally using pdfplumber and extract structured data."""
        try:
            pdf_file = io.BytesIO(pdf_file_content)
            pdf_file.seek(0)
            with pdfplumber.open(pdf_file) as pdf:
                raw_text = "\n".join(page.extract_text() or "" for page in pdf.pages)

            if not raw_text.strip():
                raise ValueError("Unable to extract text from PDF")

            sections = self._split_sections(raw_text)

            structured_data = {
                "personal_info": self._parse_personal_info(raw_text),
                "education": self._parse_education(sections["education"]),
                "skills": self._parse_skills(sections["skills"]),
                "professional_experience": self._parse_experience(sections["experience"]),
                "projects": self._parse_projects(sections["projects"]),
            }

            return {
                "success": True,
                "structured_data": structured_data,
                "markdown": raw_text
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to parse resume: {str(e)}",
                "structured_data": None,
                "markdown": None
            }

    def _split_sections(self, text: str) -> Dict[str, List[str]]:
        """Split resume text into heuristic sections."""
        section_aliases = {
            "education": ["education", "academic background", "qualifications"],
            "skills": ["skills", "technical skills", "skill set", "core competencies"],
            "experience": ["experience", "professional experience", "work experience", "employment"],
            "projects": ["projects", "project work"],
        }
        canonical = {alias: key for key, aliases in section_aliases.items() for alias in aliases}

        sections: Dict[str, List[str]] = defaultdict(list)
        current_section = "general"
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            lower = line.lower().rstrip(":")
            if lower in canonical:
                current_section = canonical[lower]
                continue
            sections[current_section].append(line)
        return sections

    def _parse_personal_info(self, text: str) -> Dict[str, str]:
        email_match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
        phone_match = re.search(r"(\+\d{1,3}\s?)?(\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4})", text)
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        name = lines[0] if lines else ""
        return {
            "name": name,
            "phone": phone_match.group(0) if phone_match else "",
            "email": email_match.group(0) if email_match else ""
        }

    def _parse_education(self, lines: List[str]) -> List[Dict[str, str]]:
        education = []
        for line in lines:
            if not line:
                continue
            match = re.match(
                r"(?P<program>[^@|-]+?)\s*(?:at|@|-)?\s*(?P<institution>[^,|-]+)?[,|-]?\s*(?P<year>\d{4})?",
                line,
                re.IGNORECASE
            )
            if match:
                education.append({
                    "program": match.group("program").strip(),
                    "institution": (match.group("institution") or "").strip(),
                    "year": (match.group("year") or "").strip()
                })
        return education

    def _parse_skills(self, lines: List[str]) -> List[str]:
        skills = []
        for line in lines:
            if "," in line:
                skills.extend([skill.strip() for skill in line.split(",") if skill.strip()])
            else:
                cleaned = line.strip()
                if cleaned:
                    skills.append(cleaned)
        return skills

    def _parse_experience(self, lines: List[str]) -> List[Dict[str, str]]:
        experiences = []
        buffer = []
        for line in lines:
            if line.startswith("-") or line.startswith("•"):
                buffer.append(line.lstrip("-• ").strip())
            else:
                if buffer:
                    experiences.append(" ".join(buffer))
                    buffer = []
                buffer.append(line)
        if buffer:
            experiences.append(" ".join(buffer))

        parsed = []
        for entry in experiences:
            dates = re.findall(r"(?:\d{4}|Present)", entry)
            start_date = dates[0] if dates else ""
            end_date = dates[1] if len(dates) > 1 else ""
            parts = re.split(r" - | at | @ ", entry, maxsplit=2)
            title = parts[0].strip() if parts else ""
            organization = parts[1].strip() if len(parts) > 1 else ""
            summary = parts[2].strip() if len(parts) > 2 else entry.strip()
            parsed.append({
                "title": title,
                "organization": organization,
                "start_date": start_date,
                "end_date": end_date,
                "summary": summary
            })
        return parsed

    def _parse_projects(self, lines: List[str]) -> List[Dict[str, str]]:
        projects = []
        for line in lines:
            if ":" in line:
                name, summary = line.split(":", 1)
                projects.append({"name": name.strip(), "summary": summary.strip()})
            else:
                cleaned = line.strip()
                if cleaned:
                    projects.append({"name": cleaned, "summary": ""})
        return projects
    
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
