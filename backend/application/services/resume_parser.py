import os
import json
import re
from typing import Dict, Any, Optional, Tuple
from datetime import datetime, timezone

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from ..models import db, Application, JobPost, ResumeParsingData, Profile

load_dotenv()


class ResumeParserService:
    """Service class for AI-powered resume analysis using Gemini and stored profile data."""

    def __init__(self):
        self.api_key = os.environ.get("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables.")

        try:
            try:
                self.model = ChatGoogleGenerativeAI(
                    model="gemini-2.5-flash-lite",
                    google_api_key=self.api_key,
                    temperature=0.1,
                    top_p=0.95,
                    top_k=40,
                    max_output_tokens=8192,
                )
            except Exception:
                self.model = ChatGoogleGenerativeAI(
                    model="gemini-2.5-flash",
                    google_api_key=self.api_key,
                    temperature=0.1,
                    top_p=0.95,
                    top_k=40,
                    max_output_tokens=8192,
                )
        except Exception as e:
            raise

    def _profile_to_resume_text(self, profile_data: Dict[str, Any]) -> str:
        """Convert structured profile JSON into a readable resume-like text."""
        sections = []

        personal_info = profile_data.get("personal_info") or {}
        pi_lines = []
        if personal_info.get("name"):
            pi_lines.append(f"Name: {personal_info['name']}")
        if personal_info.get("email"):
            pi_lines.append(f"Email: {personal_info['email']}")
        if personal_info.get("phone"):
            pi_lines.append(f"Phone: {personal_info['phone']}")
        if personal_info.get("location"):
            pi_lines.append(f"Location: {personal_info['location']}")
        if pi_lines:
            sections.append("Personal Information:\n" + "\n".join(pi_lines))

        education_lines = []
        for edu in profile_data.get("education") or []:
            if not isinstance(edu, dict):
                continue
            line = ", ".join(
                [
                    val
                    for val in [
                        edu.get("degree") or edu.get("program"),
                        edu.get("institution"),
                        edu.get("field_of_study"),
                        edu.get("year"),
                    ]
                    if val
                ]
            )
            if line:
                education_lines.append(line)
        if education_lines:
            sections.append("Education:\n" + "\n".join(education_lines))

        experience_lines = []
        for exp in profile_data.get("professional_experience") or []:
            if not isinstance(exp, dict):
                continue
            header = ", ".join(
                [val for val in [exp.get("title"), exp.get("organization"), exp.get("location")] if val]
            )
            dates = " - ".join([val for val in [exp.get("start_date"), exp.get("end_date")] if val])
            summary = exp.get("summary") or ""
            line = " | ".join([val for val in [header, dates, summary] if val])
            if line:
                experience_lines.append(line)
        if experience_lines:
            sections.append("Professional Experience:\n" + "\n".join(experience_lines))

        project_lines = []
        for proj in profile_data.get("projects") or []:
            if not isinstance(proj, dict):
                continue
            line = ": ".join([val for val in [proj.get("name"), proj.get("summary")] if val])
            if line:
                project_lines.append(line)
        if project_lines:
            sections.append("Projects:\n" + "\n".join(project_lines))

        skills = profile_data.get("skills") or []
        if skills:
            sections.append("Skills:\n" + ", ".join(skills))

        achievements = profile_data.get("achievements") or []
        if achievements:
            sections.append("Achievements:\n" + "\n".join(achievements))

        professional_summary = profile_data.get("professional_summary")
        if professional_summary:
            sections.append("Professional Summary:\n" + professional_summary)

        return "\n\n".join([section for section in sections if section.strip()])

    @staticmethod
    def _ensure_list(value: Any) -> list:
        """Ensure the provided value is a list."""
        if isinstance(value, list):
            return value
        if value is None:
            return []
        return [value]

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
        
        prompt = f"""You are an expert HR analyst. Review the structured resume information and the job description, then decide if the candidate qualifies for Level 1 screening.

--- Decision Criteria ---
1. Skills Match should be above roughly 60%.
2. Candidate should show relevant project or internship experience.
3. Educational background should align with the role.

--- Job Description ---
{job_description}

--- Candidate Resume (Structured JSON + narrative) ---
{resume_text}

--- Output Instructions ---
Respond ONLY with a single valid JSON object containing:
- "Skills Match": number 0-100 (percent overlap).
- "Experience Match": short summary of relevant experience.
- "Education Match": short summary of educational alignment.
- "Overall Impression": concise summary of strengths/weaknesses.
- "Red Flags": array of concerning items (use [] if none).
- "Decision": either "Eligible for Level 1 Screening" or "Not Eligible".

Do not include prose outside of the JSON object."""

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
            # Return scores with None values if calculation fails
            pass
        
        return scores

    def _calculate_experience(self, experience_list: list) -> Tuple[Optional[float], Optional[str], Optional[str]]:
        """Calculate total experience years and extract latest role/company."""
        if not experience_list:
            return None, None, None
        
        # Find the first valid dictionary in the experience list
        latest_exp = None
        for exp in experience_list:
            if isinstance(exp, dict):
                latest_exp = exp
                break
        
        if not latest_exp:
            return None, None, None
        
        latest_role = latest_exp.get("title")
        latest_company = latest_exp.get("organization")
        
        try:
            total_months = 0
            now = datetime.now()
            
            for exp in experience_list:
                # Skip non-dictionary entries
                if not isinstance(exp, dict):
                    continue
                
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
        analysis_result: Dict[str, Any],
        personal_info: Dict,
        education_list: list,
        skills_list: list,
        experience_list: list,
        projects_list: list,
        achievements_list: list,
        professional_summary: Optional[str],
        total_experience_years: Optional[float],
        latest_role: Optional[str],
        latest_company: Optional[str],
        match_scores: Dict[str, Optional[int]],
        processing_time_ms: int,
        finished_at: datetime,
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

        success = bool(analysis_result.get("success"))

        return {
            "parsing_audit": {
                "model_version": "profile-json + gemini-2.5-flash",
                "parsing_status": "Success" if success else "Failed",
                "parsed_at": now_iso,
                "error_log": None if success else {
                    "analysis_error": analysis_result.get("analysis", {}) if not success else None
                },
                "processing_time_ms": processing_time_ms,
            },
            "extraction_summary": {
                "total_experience_years": total_experience_years,
                "latest_role": latest_role,
                "latest_company": latest_company,
                "is_prefill_successful": True,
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
                "achievements": achievements_list if achievements_list else [],
                "professional_summary": professional_summary,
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
        Load Application, fetch the applicant's Profile JSON, analyze against its JobPost,
        persist structured output into ResumeParsingData.ai_output_structured,
        and update the Application's ai_score.
        """
        application: Optional[Application] = Application.query.get(application_id)
        if not application:
            return {"success": False, "error": "Application not found", "status": 404}

        # 1. Fetch Related Data
        job_post: Optional[JobPost] = JobPost.query.get(application.job_id)
        if not job_post:
            return {"success": False, "error": "Related job post not found", "status": 404}

        profile: Optional[Profile] = Profile.query.filter_by(user_id=application.applicant_id).first()
        if not profile:
            return {"success": False, "error": "Profile not found for applicant", "status": 404}

        # 2. Extract and Structure Profile Data
        personal_info = profile.personal_info or {}
        education_list = self._ensure_list(profile.education)
        skills_list = self._ensure_list(profile.skills)
        experience_list = self._ensure_list(profile.professional_experience)
        projects_list = self._ensure_list(profile.projects)
        achievements_list = self._ensure_list(profile.achievements)
        professional_summary = profile.professional_summary or ""

        structured_profile = {
            "personal_info": personal_info,
            "education": education_list,
            "skills": skills_list,
            "professional_experience": experience_list,
            "projects": projects_list,
            "achievements": achievements_list,
            "professional_summary": professional_summary,
        }

        # Convert structured profile into a text payload for Gemini
        resume_text = self._profile_to_resume_text(structured_profile)
        resume_payload = f"Structured Resume JSON:\n{json.dumps(structured_profile, ensure_ascii=False)}\n\nReadable Resume:\n{resume_text}"

        if not resume_text.strip():
            return {"success": False, "error": "Profile data is insufficient to analyze.", "status": 400}

        # 3. AI Analysis and Timing
        started_at = datetime.now(timezone.utc)
        # Pass the detailed resume payload and the job description (generated JD) to Gemini
        analysis_result = self._analyze_resume_with_gemini(resume_payload, job_post.description or "")
        finished_at = datetime.now(timezone.utc)
        processing_time_ms = int((finished_at - started_at).total_seconds() * 1000)

        # 4. Calculate Derived Metrics (Experience and Match Scores)
        total_experience_years, latest_role, latest_company = self._calculate_experience(experience_list)

        education_history = [
            {
                "degree": edu.get("degree") or edu.get("program") or "",
                "institution": edu.get("institution") or edu.get("school") or "",
                "year": edu.get("year") or edu.get("end_date") or "",
                "field_of_study": edu.get("field_of_study") or edu.get("field") or None,
                "gpa": edu.get("gpa") or None,
            }
            for edu in education_list
            if edu and isinstance(edu, dict)
        ]

        match_scores = self._calculate_match_scores(
            job_post=job_post,
            resume_skills=skills_list,
            resume_education=education_history,
            resume_experience_years=total_experience_years,
        )

        # 5. Build Final Structured Output
        structured_output = self._build_structured_output(
            analysis_result,
            personal_info,
            education_list,
            skills_list,
            experience_list,
            projects_list,
            achievements_list,
            professional_summary,
            total_experience_years,
            latest_role,
            latest_company,
            match_scores,
            processing_time_ms,
            finished_at,
        )

        # 6. Persist Results to Database
        try:
            # Update or create ResumeParsingData
            parsing_row: Optional[ResumeParsingData] = ResumeParsingData.query.filter_by(application_id=application.id).first()
            if parsing_row is None:
                parsing_row = ResumeParsingData(
                    application_id=application.id,
                    ai_output_structured=structured_output,
                )
                db.session.add(parsing_row)
            else:
                parsing_row.ai_output_structured = structured_output

            # Update Application.ai_score with the "overall_score"
            overall_score = match_scores.get("overall_fit_score")
            if overall_score is not None:
                # Store the calculated overall fit score (0-100)
                application.ai_score = float(overall_score)
            
            db.session.commit()

        except Exception as db_error:
            db.session.rollback()
            raise

        # 7. Return Response
        
        return {
            "success": True,
            "application_id": str(application.id),
            "job_id": str(application.job_id),
            "ai_output_structured": structured_output,
        }