import os
from typing import Dict, Any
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
            max_new_tokens=800,
            temperature=0.3,
        )
        self.llm = ChatHuggingFace(llm=hf_llm)

        self.prompt = ChatPromptTemplate.from_template(
            (
                "You are an expert HR writer. Create a clear, inclusive, and comprehensive Job Description (JD)\n"
                "using the inputs below. Optimize for readability, structure, and candidate conversion.\n\n"
                "Provide output as structured markdown with these sections in order: \n"
                "1) Role Overview\n2) Key Responsibilities (bulleted, 6-10 items)\n3) Required Qualifications\n"
                "4) Preferred Qualifications\n5) Skills and Technologies\n6) Location & Work Setup\n"
                "7) Compensation & Benefits\n8) About the Company\n9) How to Apply\n\n"
                "Inputs:\n"
                "- Title: {title}\n- Location: {location}\n- Work Type: {employment_type}\n - Department: {department}\n"
                "- Experience (years): {experience_years}\n- Salary Range: {salary_range}\n"
                "- Responsibilities (free-form): {responsibilities}\n"
                "- Required Skills (comma-separated): {required_skills}\n"
                "- Company Overview: {description}\n- Benefits: {benefits}\n- Keywords/Focus Areas: {keywords}\n\n"
                "Constraints:\n"
                "- Keep it concise but thorough (700-900 words).\n"
                "- Use inclusive language and avoid bias.\n"
                "- Use markdown headings and bullet points.\n"
                "- Do not invent details beyond the inputs; infer responsibly.\n"
            )
        )

    def generate(self, params: Dict[str, Any]) -> str:
        values = {
            "title": params.get("title", ""),
            "location": params.get("location", "Remote/Hybrid/Onsite"),
            "employment_type": params.get("employment_type", "Full-time"),
            "experience_years": params.get("experience_years", ""),
            "salary_range": params.get("salary_range", "Competitive"),
            "responsibilities": params.get("responsibilities", ""),
            "required_skills": ", ".join(params.get("required_skills", [])) if isinstance(params.get("required_skills"), list) else params.get("required_skills", ""),
            "description": params.get("description", ""),
            "benefits": params.get("benefits", ""),
            "keywords": ", ".join(params.get("keywords", [])) if isinstance(params.get("keywords"), list) else params.get("keywords", ""),
        }

        chain = self.prompt | self.llm
        result = chain.invoke(values)
        return result.content.strip()


