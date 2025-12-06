import os
import json
import re
from typing import Dict, Any, Optional, Tuple
from datetime import datetime, timezone

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from ..models import db, Application, JobPost, ResumeParsingData, Profile
from sentence_transformers import SentenceTransformer, util
import json
import re

semantic_model = SentenceTransformer("all-MiniLM-L6-v2")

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
            print(f"[ERROR] Failed to initialize Gemini: {e}")
            import traceback

            print(f"[ERROR] Traceback:\n{traceback.format_exc()}")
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
            # Ensure all elements are converted to strings before joining
            skill_strings = []
            for skill in skills:
                if isinstance(skill, dict):
                    skill_strings.extend([str(v) for v in skill.values() if v])
                elif skill:
                    skill_strings.append(str(skill))    
            if skill_strings:
                sections.append("Skills:\n" + ", ".join(skill_strings))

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

        if isinstance(job_description, dict):
        # Convert dict to formatted string
            jd_text = self._format_job_description_dict(job_description)
        else:
            jd_text = job_description
        
        if not jd_text or not jd_text.strip():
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
1. Candidate should show relevant project or internship experience.
2. Educational background should align with the role.

--- Job Description ---
{job_description}

--- Candidate Resume (Structured JSON + narrative) ---
{resume_text}

--- Output Instructions ---
Respond ONLY with a single valid JSON object containing:
- "Experience Match": short summary of relevant professional experience.
- "Project Match": A score 0-100 (relevance of projects to the job) OR a short summary if score is not feasible.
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
            
            content = response.content.replace("```json", "").replace("```", "").replace("```JSON", "").replace("```", "").strip()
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

    def _format_job_description_dict(self, jd_dict: Dict[str, Any]) -> str:
        """
        Convert job description dictionary to a formatted string.
        """
        formatted = []
        
        if jd_dict.get('title'):
            formatted.append(f"Title: {jd_dict['title']}")
        
        if jd_dict.get('overview'):
            formatted.append(f"\nOverview:\n{jd_dict['overview']}")
        
        if jd_dict.get('location'):
            formatted.append(f"\nLocation: {jd_dict['location']}")
        
        if jd_dict.get('employment_type'):
            formatted.append(f"Employment Type: {jd_dict['employment_type']}")
        
        if jd_dict.get('salary_range'):
            formatted.append(f"Salary Range: {jd_dict['salary_range']}")
        
        if jd_dict.get('responsibilities'):
            formatted.append("\nResponsibilities:")
            for resp in jd_dict['responsibilities']:
                formatted.append(f"- {resp}")
        
        if jd_dict.get('core_qualifications'):
            formatted.append("\nCore Qualifications:")
            for qual in jd_dict['core_qualifications']:
                formatted.append(f"- {qual}")
        
        if jd_dict.get('tech_stack'):
            formatted.append(f"\nTech Stack: {', '.join(jd_dict['tech_stack'])}")
        
        if jd_dict.get('benefits'):
            formatted.append("\nBenefits:")
            for benefit in jd_dict['benefits']:
                formatted.append(f"- {benefit}")
        
        return "\n".join(formatted)

    def _calculate_match_scores(
        self,
        job_post: Any,
        resume_skills: list,
        resume_education: list,
        resume_experience_years: Optional[float],
        ai_project_match_raw: Any,
        projects_list_is_empty: bool
    ) -> Dict[str, Optional[int]]:

        scores = {
            "skills_overlap_score": None,
            "education_level_score": None,
            "experience_relevance_score": None,
            "projects_relevance_score": None,
            "total_calculated_score": None,
            "overall_fit_score": None
        }

        def normalize_ai_score(raw_value, default=0):
            if isinstance(raw_value, (int, float)):
                return min(100, max(0, int(raw_value)))
            if isinstance(raw_value, str):
                match = re.search(r'(\d+)', raw_value)
                if match:
                    return min(100, max(0, int(match.group(1))))
                # If it's a descriptive summary, assume a moderate base score if projects exist
                if len(raw_value.strip()) > 5:
                    return 70
            return default


        try:
            if resume_skills:
                
                raw_jd = job_post.generated_jd
                if isinstance(raw_jd, dict):
                    jd_text = " ".join([
                        raw_jd.get("title", ""),
                        raw_jd.get("overview", ""),
                        " ".join(raw_jd.get("responsibilities", [])),
                        " ".join(raw_jd.get("core_qualifications", [])),
                        " ".join(raw_jd.get("tech_stack", []))
                    ])
                elif isinstance(raw_jd, list):
                    jd_text = " ".join(raw_jd)
                else:
                    jd_text = str(raw_jd)

                jd_skills_extracted = re.findall(
                    r'\b([A-Za-z][A-Za-z0-9+.\- ]{1,30})\b', jd_text
                )

                jd_skills = list({
                    s.strip().lower() for s in jd_skills_extracted
                    if 2 < len(s.strip()) < 40
                })

                if not jd_skills:
                    scores["skills_overlap_score"] = 0
                else:
                    resume_skills_clean = [
                        (skill.strip().lower()
                        if isinstance(skill, str)
                        else (json.dumps(skill).lower() if isinstance(skill, dict) else str(skill).lower())
                        )
                        for skill in resume_skills
                    ]

                    # semantic embedding
                    jd_emb = semantic_model.encode(jd_skills, convert_to_tensor=True)
                    res_emb = semantic_model.encode(resume_skills_clean, convert_to_tensor=True)

                    sim_matrix = util.cos_sim(jd_emb, res_emb)

                    total_score = 0
                    for i in range(len(jd_skills)):
                        best_sim = sim_matrix[i].max().item()

                        if best_sim >= 0.75:
                            score = 100
                        elif best_sim >= 0.50:
                            score = 70
                        elif best_sim >= 0.30:
                            score = 40
                        else:
                            score = 0
                        total_score += score

                    final_skill_score = round(total_score / len(jd_skills))
                    scores["skills_overlap_score"] = final_skill_score
            else:
                scores["skills_overlap_score"] = 0

            
            if resume_education:
                jd_education = (job_post.education_level or "").lower()

                if jd_education:
                    education_hierarchy = {
                        "phd": 5, "doctorate": 5, "ph.d": 5,
                        "master": 4, "ms": 4, "mba": 4,
                        "bachelor": 3, "bs": 3,
                        "associate": 2, "diploma": 2,
                        "certificate": 1, "high school": 1
                    }

                    resume_education_text = " ".join([
                        (edu.get("degree") or "") + " " + (edu.get("field_of_study") or "")
                        for edu in resume_education if edu and isinstance(edu, dict)
                    ]).lower()

                    resume_level = max(
                        (level for key, level in education_hierarchy.items() if key in resume_education_text),
                        default=0
                    )

                    jd_level = max(
                        (level for key, level in education_hierarchy.items() if key in jd_education),
                        default=0
                    )

                    if jd_level > 0:
                        if resume_level >= jd_level:
                            scores["education_level_score"] = 100
                        else:
                            scores["education_level_score"] = int((resume_level / jd_level) * 100)
                    else:
                        scores["education_level_score"] = 50
                else:
                    scores["education_level_score"] = 50
            else:
                scores["education_level_score"] = 0 # No education listed

           
            if resume_experience_years is not None:
                jd_experience = job_post.experience_years or ""

                range_match = re.search(r'(\d+(?:\.\d+)?)\s*[-–—to]+\s*(\d+(?:\.\d+)?)', jd_experience, re.IGNORECASE)
                if range_match:
                    jd_min = float(range_match.group(1))
                    jd_max = float(range_match.group(2))
                else:
                    yr = re.search(r'(\d+(?:\.\d+)?)', jd_experience)
                    if yr:
                        jd_min = jd_max = float(yr.group(1))
                    else:
                        jd_min = None

                if jd_min is not None:
                    if resume_experience_years >= jd_max:
                        scores["experience_relevance_score"] = 100
                    elif resume_experience_years >= jd_min:
                        progress = (resume_experience_years - jd_min) / (jd_max - jd_min) if jd_max > jd_min else 1
                        scores["experience_relevance_score"] = 80 + int(progress * 20)
                    else:
                        ratio = resume_experience_years / jd_min
                        scores["experience_relevance_score"] = int(ratio * 80)
                else:
                    scores["experience_relevance_score"] = 50
            else:
                scores["experience_relevance_score"] = 0

           
            if not projects_list_is_empty:
                scores["projects_relevance_score"] = normalize_ai_score(
                    ai_project_match_raw,
                    default=0 
                )
            else:
                scores["projects_relevance_score"] = None
            
            
            valid_scores = [
                s for s in [
                    scores["skills_overlap_score"],
                    scores["education_level_score"],
                    scores["experience_relevance_score"],
                    scores["projects_relevance_score"], 
                ]
                if s is not None
            ]

            scores["total_calculated_score"] = int(sum(valid_scores) / len(valid_scores)) if valid_scores else None
            scores["overall_fit_score"] = scores["total_calculated_score"]

        except Exception as e:
            print(f"[ERROR] Score calculation failed: {e}")

        return scores


    def _calculate_experience(self, experience_list: list) -> Tuple[Optional[float], Optional[str], Optional[str]]:
        """Calculate total experience years and extract latest role/company."""
        if not experience_list:
            return None, None, None

        latest_exp = next((exp for exp in experience_list if isinstance(exp, dict)), {})
        latest_role = latest_exp.get("title")
        latest_company = latest_exp.get("organization")
        
        try:
            total_months = 0
            now = datetime.now()
            
            for exp in experience_list:
                if not isinstance(exp, dict): continue
                start_date = exp.get("start_date", "")
                end_date = exp.get("end_date", "Present")
                
                if start_date:
                    start_year_match = re.search(r'(\d{4})', start_date)
                    
                    if start_year_match:
                        start_year = int(start_year_match.group(1))
                        
                        current_end_year = now.year
                        if end_date and end_date.lower() != "present":
                            end_year_match = re.search(r'(\d{4})', end_date)
                            if end_year_match:
                                current_end_year = int(end_year_match.group(1))
                        
                        total_months += (current_end_year - start_year) * 12
            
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
        """Build the structured output dictionary, using calculated match scores for the breakdown."""
        now_iso = finished_at.replace(microsecond=0).isoformat().replace("+00:00", "Z")
        
        ai_assessment_summary = None
        if isinstance(analysis_result.get("analysis"), dict):
            try:
                ai_assessment_summary = json.dumps(analysis_result["analysis"], ensure_ascii=False)
            except Exception:
                ai_assessment_summary = str(analysis_result["analysis"])
        else:
            ai_assessment_summary = str(analysis_result.get("analysis"))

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
                    "skills_overlap_score": match_scores.get("skills_overlap_score"),
                    "education_level_score": match_scores.get("education_level_score"),
                    "experience_relevance_score": match_scores.get("experience_relevance_score"),
                    "projects_relevance_score": match_scores.get("projects_relevance_score"),
                    "total_calculated_score": match_scores.get("total_calculated_score"),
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

        # Determine if projects exist
        projects_list_is_empty = not bool(projects_list) 

        structured_profile = {
            "personal_info": personal_info,
            "education": education_list,
            "skills": skills_list,
            "professional_experience": experience_list,
            "projects": projects_list,
            "achievements": achievements_list,
            "professional_summary": professional_summary,
        }

        resume_text = self._profile_to_resume_text(structured_profile)
        resume_payload = f"Structured Resume JSON:\n{json.dumps(structured_profile, ensure_ascii=False)}\n\nReadable Resume:\n{resume_text}"

        if not resume_text.strip():
            return {"success": False, "error": "Profile data is insufficient to analyze.", "status": 400}

        # 3. AI Analysis
        started_at = datetime.now(timezone.utc)
        analysis_result = self._analyze_resume_with_gemini(resume_payload, job_post.generated_jd or "")
        finished_at = datetime.now(timezone.utc)
        processing_time_ms = int((finished_at - started_at).total_seconds() * 1000)
        
        # Extract the AI's raw project match score/summary for quantitative calculation
        ai_project_match_raw = analysis_result.get("analysis", {}).get("Project Match") 

        total_experience_years, latest_role, latest_company = self._calculate_experience(experience_list)

        # 4. Prepare Education for Score Calculation
        education_for_scoring = [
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

        # 5. Calculate Quantitative Scores
        match_scores = self._calculate_match_scores(
            job_post=job_post,
            resume_skills=skills_list,
            resume_education=education_for_scoring, 
            resume_experience_years=total_experience_years,
            ai_project_match_raw=ai_project_match_raw, 
            projects_list_is_empty=projects_list_is_empty, 
        )

        # 6. Build Final Structured Output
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

        # 7. Persist Results to Database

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

        # 8. Return Response
        return {
            "success": True,
            "application_id": str(application.id),
            "job_id": str(application.job_id),
            "ai_output_structured": structured_output,
        }