import os
import logging
from typing import Dict, Any, List
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

logger = logging.getLogger(__name__)

load_dotenv()


class JDGeneratorService:
    """
    Generates a professional Job Description using the Gemini API via LangChain.
    """

    def __init__(self):
        api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY or GOOGLE_API_KEY not found in environment variables. "
                "Please set your Gemini API key in the .env file."
            )

        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-pro", 
            temperature=0.3,
            max_tokens=2000, 
        )

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", 
             "You are an expert HR writer. Your task is to create professional, "
             "well-formatted job descriptions based on the provided inputs. "
             "Your entire output MUST be a plain text job description, with no markdown, "
             "no code fences, no JSON, and no introductory or concluding conversational phrases."
            ),
            ("user", (
                "Using ONLY the inputs given below, produce a professional, well-formatted "
                "Job Description as plain text. Format it similar to this structure:\n\n"
                "Job Description – [Job Title] ([Duration/Experience])\n\n"
                "Location: [Location]\n\n"
                "Mode: [Work From Office/Remote/Hybrid]\n\n"
                "Reporting To: [If applicable]\n\n"
                "Stipend/Salary: [Salary Range or Stipend]\n\n"
                "PPO: [If applicable]\n\n"
                "Batch: [If applicable]\n\n"
                "About [Company Name]\n"
                "[Company description if provided]\n\n"
                "Joining: [Immediate/As per notice period]\n\n"
                "Structure: [Individual Contributor/Manager/etc.]\n\n"
                "Responsibilities\n"
                "[List responsibilities as bullet points, one per line]\n\n"
                "Required Qualifications\n"
                "[List qualifications as bullet points, one per line]\n\n"
                "Tech Stack\n"
                "[List technologies as comma-separated or bullet points]\n\n"
                "Application Process\n"
                "[Describe the application process]\n\n"
                "Why Join [Company]?\n"
                "[List benefits and reasons to join]\n\n"
                "Application Deadline: [If applicable]\n\n"
                "Rules:\n"
                "- Output must be plain, well-formatted text only (no markdown syntax, no JSON, no code blocks).\n"
                "- Use clear section headers and proper spacing.\n"
                "- Format lists as simple bullet points or numbered items.\n"
                "- Where inputs are missing, infer responsibly or omit that section.\n"
                "- Keep the description professional, concise, and engaging.\n"
                "- Use proper capitalization and formatting.\n\n"
                "Inputs:\n"
                "- Title: {title}\n"
                "- Department: {department}\n"
                "- Location: {location}\n"
                "- Employment Type: {employment_type}\n"
                "- Experience (years): {experience_years}\n"
                "- Salary Range: {salary_range}\n"
                "- Responsibilities (free-form): {responsibilities}\n"
                "- Required Skills (comma-separated): {required_skills}\n"
                "- Education Level: {education_level}\n"
                "- Description: {description}\n"
                "- Benefits (free-form or comma-separated): {benefits}\n"
                "- Keywords/Focus Areas (comma-separated): {keywords}\n"
            ))
        ])

    def _as_list(self, value: Any) -> List[str]:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(v).strip() for v in value if str(v).strip()]
        if isinstance(value, str):
            parts = [p.strip() for p in value.split(",")]
            return [p for p in parts if p]
        return [str(value).strip()]

    def _fallback_structure(self, params: Dict[str, Any]) -> str:
        title = params.get("title", "") or "Job Position"
        experience_years = params.get("experience_years", "") or ""
        location = params.get("location", "") or "Not specified"
        employment_type = params.get("employment_type", "") or "Full-time"
        salary_range = params.get("salary_range", "") or "Competitive"
        description = params.get("description", "") or ""
        education_level = params.get("education_level", "") or ""
        
        responsibilities_list = self._as_list(params.get("responsibilities", ""))
        skills_list = self._as_list(params.get("required_skills", ""))
        benefits_list = self._as_list(params.get("benefits", ""))
        
        lines = []
        lines.append(f"Job Description – {title}")
        if experience_years:
            lines.append(f"({experience_years})")
        lines.append("")
        
        lines.append(f"Location: {location}")
        lines.append("")
        
        lines.append(f"Mode: {employment_type}")
        lines.append("")
        
        if salary_range:
            lines.append(f"Salary: {salary_range}")
            lines.append("")
        
        if description:
            lines.append("About the Role")
            lines.append(description)
            lines.append("")
        
        if responsibilities_list:
            lines.append("Responsibilities")
            for resp in responsibilities_list[:10]:
                lines.append(f"• {resp}")
            lines.append("")
        
        if skills_list:
            lines.append("Required Qualifications")
            for skill in skills_list[:12]:
                lines.append(f"• {skill}")
            lines.append("")
        
        if education_level:
            lines.append(f"Education: {education_level}")
            lines.append("")
        
        if benefits_list:
            lines.append("Benefits")
            for benefit in benefits_list[:10]:
                lines.append(f"• {benefit}")
            lines.append("")
        
        return "\n".join(lines)


    def generate(self, params: Dict[str, Any]) -> str:
        values = {
            "title": params.get("title", ""),
            "department": params.get("department", ""),
            "location": params.get("location", "Remote/Hybrid/Onsite"),
            "employment_type": params.get("employment_type", "Full-time"),
            "experience_years": params.get("experience_years", ""),
            "salary_range": params.get("salary_range", "Competitive"),
            "responsibilities": (
                ", ".join(params.get("responsibilities", []))
                if isinstance(params.get("responsibilities"), list)
                else params.get("responsibilities", "")
            ),
            "required_skills": (
                ", ".join(params.get("required_skills", []))
                if isinstance(params.get("required_skills"), list)
                else params.get("required_skills", "")
            ),
            "education_level": params.get("education_level", ""),
            "description": params.get("description", ""),
            "benefits": (
                ", ".join(params.get("benefits", []))
                if isinstance(params.get("benefits"), list)
                else params.get("benefits", "")
            ),
            "keywords": (
                ", ".join(params.get("keywords", []))
                if isinstance(params.get("keywords"), list)
                else params.get("keywords", "")
            ),
        }

        try:
            logger.info("Calling Gemini API via LangChain to generate job description...")
            
            chain = self.prompt | self.llm
            result = chain.invoke(values)
            
            raw_content = result.content.strip()
            
            logger.info(f"Received response from Gemini API (length: {len(raw_content)})")
            
            cleaned = raw_content
            if cleaned.startswith("```"):
                cleaned = cleaned.strip("`")
                if "\n" in cleaned:
                    cleaned = cleaned.split("\n", 1)[1]
                cleaned = cleaned.strip()
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3].strip()
            
            if cleaned and len(cleaned) > 50:
                logger.info("Successfully generated job description.")
                return cleaned
            else:
                logger.warning(f"API returned insufficient content, using fallback")
                return self._fallback_structure(params)
                
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            logger.error(f"Error calling Gemini API via LangChain: {str(e)}")
            logger.error(f"Traceback: {error_trace}")
            logger.info("Using fallback structure due to API error")
            return self._fallback_structure(params)