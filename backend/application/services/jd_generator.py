import os
import json
from typing import Dict, Any, List
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint


load_dotenv()


class JDGeneratorService:

    def __init__(self):
        api_key = os.environ.get("HUGGINGFACE_API_KEY") or os.environ.get("HF_API_TOKEN")
        if not api_key:
            raise ValueError(
                "HUGGINGFACE_API_KEY (or HF_API_TOKEN) not found in environment variables. "
                "Please set your Hugging Face API key in the .env file."
            )

        hf_llm = HuggingFaceEndpoint(
            repo_id="mistralai/Mixtral-8x7B-Instruct-v0.1",
            task="text-generation",
            huggingfacehub_api_token=api_key,
            max_new_tokens=1000,
            temperature=0.3,
        )
        self.llm = ChatHuggingFace(llm=hf_llm)

        # Instruct the model to output STRICT JSON in the required schema.
        self.prompt = ChatPromptTemplate.from_template(
            (
                "You are an expert HR writer. Using ONLY the inputs given, produce a concise, inclusive Job "
                "Description as STRICT JSON (no markdown, no comments, no code fences). The JSON MUST exactly "
                "match this schema and key casing:\n"
                "{{\n"
                "  \"Position\": {{\"Job_Title\": \"\", \"Department\": \"\"}},\n"
                "  \"Role_Overview\": \"\",\n"
                "  \"Location\": \"\",\n"
                "  \"Employment_Type\": \"\",\n"
                "  \"Experience_Required\": \"\",\n"
                "  \"Education_Level\": \"\",\n"
                "  \"Core_Responsibilities\": [\"\", \"\", \"\"],\n"
                "  \"Skills_Required\": [\"\", \"\", \"\"],\n"
                "  \"Compensation_and_Benefits\": {{\"Salary_Range\": \"\", \"Benefits\": [\"\", \"\", \"\"]}},\n"
                "  \"Description\": \"\",\n"
                "  \"Keywords\": []\n"
                "}}\n\n"
                "Rules:\n"
                "- Output must be a single valid JSON object only.\n"
                "- Do not add extra fields or change key names.\n"
                "- Where inputs are missing, infer responsibly or leave empty strings.\n"
                "- Keep arrays concise (3-8 items when possible).\n\n"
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
            )
        )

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
        responsibilities_list = self._as_list(params.get("responsibilities", ""))
        skills_list = self._as_list(params.get("required_skills", ""))
        benefits_list = self._as_list(params.get("benefits", ""))
        keywords_list = self._as_list(params.get("keywords", ""))

        return {
            "Position": {
                "Job_Title": params.get("title", "") or "",
                "Department": params.get("department", "") or ""
            },
            "Role_Overview": params.get("description", "") or "",
            "Location": params.get("location", "") or "",
            "Employment_Type": params.get("employment_type", "") or "",
            "Experience_Required": params.get("experience_years", "") or "",
            "Education_Level": params.get("education_level", "") or "",
            "Core_Responsibilities": responsibilities_list[:8] if responsibilities_list else [],
            "Skills_Required": skills_list[:12] if skills_list else [],
            "Compensation_and_Benefits": {
                "Salary_Range": params.get("salary_range", "") or "",
                "Benefits": benefits_list[:12] if benefits_list else []
            },
            "Description": params.get("description", "") or "",
            "Keywords": keywords_list[:12] if keywords_list else []
        }

    def generate(self, params: Dict[str, Any]) -> Dict[str, Any]:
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

        # Call the model; if it fails (e.g., missing API key, network), return fallback.
        try:
            chain = self.prompt | self.llm
            result = chain.invoke(values)
            raw_content = (getattr(result, "content", None) or "").strip()
        except Exception:
            return self._fallback_structure(params)

        # Try to coerce to JSON. If the model returns fenced code or markdown, strip it.
        cleaned = raw_content
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            # Remove potential leading language identifier
            if "\n" in cleaned:
                cleaned = cleaned.split("\n", 1)[1]
            cleaned = cleaned.strip()
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3].strip()

        try:
            jd_json = json.loads(cleaned)
            # Ensure only required keys exist and types are sane; otherwise fallback.
            required_keys = {
                "Position",
                "Role_Overview",
                "Location",
                "Employment_Type",
                "Experience_Required",
                "Education_Level",
                "Core_Responsibilities",
                "Skills_Required",
                "Compensation_and_Benefits",
                "Description",
                "Keywords",
            }
            if not isinstance(jd_json, dict) or not required_keys.issubset(jd_json.keys()):
                return self._fallback_structure(params)
            return jd_json
        except Exception:
            # Fallback: construct JSON using provided inputs
            return self._fallback_structure(params)

