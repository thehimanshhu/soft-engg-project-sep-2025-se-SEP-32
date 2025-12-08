import os
import logging
import json
import re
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
        # print(api_key)
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash", 
            temperature=0.3,
            max_tokens=2000, 
            google_api_key=api_key
        )

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", 
             "You are an expert HR writer. Your task is to create professional job descriptions "
             "and return them as valid JSON. Your entire output MUST be a JSON object with no markdown, "
             "no code fences, no text outside the JSON, and no introductory or concluding phrases."
            ),
            ("user", (
                "Using ONLY the inputs given below, produce a professional job description as a JSON object "
                "with the following structure:\n\n"
                "{{\n"
                '  "title": "[Job Title]",\n'
                '  "overview": "[Role overview/summary - 1-2 sentences]",\n'
                '  "location": "[Location]",\n'
                '  "employment_type": "[Full-time/Part-time/Contract/etc]",\n'
                '  "experience_years": "[Required experience]",\n'
                '  "salary_range": "[Salary Range]",\n'
                '  "department": "[Department]",\n'
                '  "company_overview": "[Company description if provided]",\n'
                '  "responsibilities": ["responsibility 1", "responsibility 2", ...],\n'
                '  "core_qualifications": ["qualification 1", "qualification 2", ...],\n'
                '  "tech_stack": ["tech 1", "tech 2", ...],\n'
                '  "benefits": ["benefit 1", "benefit 2", ...],\n'
                '  "why_join": "[Why join this company - can be bullet points or narrative]"\n'
                "}}\n\n"
                "Rules:\n"
                "- Output MUST be valid JSON only (no markdown, no code blocks, no text outside JSON).\n"
                "- Lists should be JSON arrays with string items.\n"
                "- Keep descriptions professional, concise, and engaging.\n"
                "- Where inputs are missing, provide null or empty array.\n"
                "- Responsibilities: Extract 5-8 key responsibilities.\n"
                "- Qualifications: Extract 5-10 key qualifications/skills.\n"
                "- Tech Stack: Extract technologies if provided, otherwise empty array.\n"
                "- Benefits: Extract benefits if provided, otherwise empty array.\n\n"
                "Inputs:\n"
                "- Title: {title}\n"
                "- Department: {department}\n"
                "- Location: {location}\n"
                "- Employment Type: {employment_type}\n"
                "- Experience (years): {experience_years}\n"
                "- Salary Range: {salary_range}\n"
                "- Description: {description}\n"
                "- Responsibilities: {responsibilities}\n"
                "- Required Skills: {required_skills}\n"
                "- Education Level: {education_level}\n"
                "- Benefits: {benefits}\n"
                "- Keywords: {keywords}\n"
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

    def _fallback_structure(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a structured JSON job description as fallback."""
        return {
            "title": params.get("title", "") or "Job Position",
            "overview": params.get("description", "") or "An exciting opportunity to join our team.",
            "location": params.get("location", "") or "Not specified",
            "employment_type": params.get("employment_type", "") or "Full-time",
            "experience_years": params.get("experience_years", "") or "",
            "salary_range": params.get("salary_range", "") or "Competitive",
            "department": params.get("department", "") or "",
            "company_overview": params.get("company_overview", "") or "",
            "responsibilities": self._as_list(params.get("responsibilities", ""))[:8],
            "core_qualifications": self._as_list(params.get("required_skills", ""))[:10],
            "tech_stack": self._as_list(params.get("keywords", ""))[:8],
            "benefits": self._as_list(params.get("benefits", ""))[:8],
            "why_join": "Grow your career with us and make an impact in a dynamic, innovative company."
        }


    def generate(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate structured job description JSON from parameters."""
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
            
            # Extract JSON from response
            cleaned = raw_content
            if cleaned.startswith("```"):
                # Remove markdown code blocks
                cleaned = re.sub(r'^```(?:json)?\n?', '', cleaned)
                cleaned = re.sub(r'\n?```$', '', cleaned)
            
            # Try to parse JSON
            try:
                jd_json = json.loads(cleaned)
                logger.info("Successfully generated and parsed job description JSON.")
                return jd_json
            except json.JSONDecodeError as json_err:
                logger.warning(f"Failed to parse JSON response: {str(json_err)}")
                logger.info("Using fallback structure due to JSON parse error")
                return self._fallback_structure(params)
                
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            logger.error(f"Error calling Gemini API via LangChain: {str(e)}")
            logger.error(f"Traceback: {error_trace}")
            logger.info("Using fallback structure due to API error")
            return self._fallback_structure(params)