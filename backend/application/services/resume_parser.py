import os
import json
import io
from typing import Dict, TypedDict, Any, Optional
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from PyPDF2 import PdfReader
from langgraph.graph import StateGraph, END

from ..models import db, Application, JobPost, ResumeParsingData

load_dotenv()


class GraphState(TypedDict):
    job_description: str
    resume_text: str
    analysis: Dict[str, Any]
    decision: str


class ResumeParserService:
    """Service class for AI-powered resume parsing and analysis."""
    
    def __init__(self):
        self.api_key = os.environ.get("HUGGINGFACE_API_KEY") or os.environ.get("HF_API_TOKEN")
        if not self.api_key:
            raise ValueError(
                "HUGGINGFACE_API_KEY (or HF_API_TOKEN) not found in environment variables. "
                "Please set your Hugging Face API key in the .env file."
            )
        
        # Initialize the Hugging Face LLM via LangChain
        hf_llm = HuggingFaceEndpoint(
            repo_id="mistralai/Mixtral-8x7B-Instruct-v0.1",
            task="text-generation",
            huggingfacehub_api_token=self.api_key,
            max_new_tokens=1024,
            temperature=0.1,
        )
        self.llm = ChatHuggingFace(llm=hf_llm)
        
        self._setup_workflow()
    
    def _setup_workflow(self):
        workflow = StateGraph(GraphState)
        workflow.add_node("analyze_and_decide", self._analyze_and_decide)
        workflow.set_entry_point("analyze_and_decide")
        workflow.add_edge("analyze_and_decide", END)
        self.app = workflow.compile()
    
    def extract_text_from_pdf(self, pdf_file_content: bytes) -> Optional[str]:
        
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

    def _fetch_file_bytes(self, file_url_or_path: str) -> Optional[bytes]:
        """Fetch bytes from an HTTP(S) URL or read from a local filesystem path."""
        if not file_url_or_path:
            return None
        try:
            if file_url_or_path.lower().startswith(("http://", "https://")):
                resp = requests.get(file_url_or_path, timeout=30)
                resp.raise_for_status()
                return resp.content
            # Local path
            with open(file_url_or_path, "rb") as f:
                return f.read()
        except Exception as e:
            print(f"Error fetching file '{file_url_or_path}': {e}")
            return None
    
    def _analyze_and_decide(self, state: GraphState):
        """
        Analyze the resume and make a screening decision.
        
        Args:
            state: Current state containing job description and resume text
            
        Returns:
            Updated state with analysis and decision
        """
        jd = state["job_description"]
        resume = state["resume_text"]
        
        prompt = ChatPromptTemplate.from_template(
            """
            You are an expert HR analyst. Your task is to analyze a resume against a job description and decide if the candidate is eligible for a Level 1 screening.

            **Decision Criteria:**
            A candidate is "Eligible for Level 1 Screening" if they meet most of these criteria:
            - Skills Match is above 60%.
            - They have some relevant project or internship experience.
            - Their educational background is relevant.
            Otherwise, they are "Not Eligible".

            **Analysis and Decision:**
            Based on the resume and job description below, provide a structured analysis and a final decision.

            **Job Description:**
            {jd}

            **Resume:**
            {resume}

            **Instructions for Output:**
            Provide your output ONLY as a single, valid JSON object. Do not include any other text, explanations, or markdown formatting like ```json.
            The JSON object must have the following keys:
            - "Skills Match": A percentage (0-100) of how well skills match.
            - "Experience Match": A summary of relevant experience.
            - "Education Match": A summary of their educational background alignment.
            - "Overall Impression": A brief summary of strengths and weaknesses.
            - "Red Flags": Any potential concerns.
            - "Decision": Your final verdict, either "Eligible for Level 1 Screening" or "Not Eligible".

            Your entire response must be a single JSON object.
            """
        )
        
        chain = prompt | self.llm
        
        try:
            result = chain.invoke({"jd": jd, "resume": resume})
            content = result.content.replace("```json", "").replace("```", "").strip()
            analysis_dict = json.loads(content)
            decision = analysis_dict.get("Decision", "Error: Decision not found in analysis")
        except json.JSONDecodeError:
            analysis_dict = {"error": "Could not parse analysis as JSON", "raw_content": result.content}
            decision = "Error in Analysis"
        except Exception as e:
            analysis_dict = {"error": f"An unexpected error occurred: {str(e)}", "raw_content": "N/A"}
            decision = "Error in Analysis"
            
        return {"analysis": analysis_dict, "decision": decision}
    
    def analyze_resume(self, resume_text: str, job_description: str) -> Dict[str, Any]:
       
        inputs = {
            "job_description": job_description,
            "resume_text": resume_text
        }
        
        try:
            final_state = self.app.invoke(inputs)
            return {
                "analysis": final_state.get("analysis", {}),
                "decision": final_state.get("decision", "Error in Analysis"),
                "success": True
            }
        except Exception as e:
            return {
                "analysis": {"error": f"Analysis failed: {str(e)}"},
                "decision": "Error in Analysis",
                "success": False
            }
    
    def process_resume_file(self, pdf_file_content: bytes, job_description: str) -> Dict[str, Any]:
        
        resume_text = self.extract_text_from_pdf(pdf_file_content)
        
        if not resume_text:
            return {
                "analysis": {"error": "Failed to extract text from PDF"},
                "decision": "Error in Analysis",
                "success": False
            }
        
        # Analyze the resume
        return self.analyze_resume(resume_text, job_description)

    def process_application(self, application_id: str) -> Dict[str, Any]:
        """
        Load Application, fetch resume from resume_file_url, analyze against its JobPost,
        and persist structured output into ResumeParsingData.ai_output_structured.
        """
        # 1) Load application and job
        application: Optional[Application] = Application.query.get(application_id)
        if not application:
            return {"success": False, "error": "Application not found", "status": 404}

        job_post: Optional[JobPost] = JobPost.query.get(application.job_id)
        if not job_post:
            return {"success": False, "error": "Related job post not found", "status": 404}

        # 2) Fetch resume bytes
        resume_bytes = self._fetch_file_bytes(application.resume_file_url)
        if not resume_bytes:
            return {"success": False, "error": "Failed to fetch resume file bytes", "status": 400}

        # 3) Extract text and analyze
        resume_text = self.extract_text_from_pdf(resume_bytes)
        if not resume_text:
            return {"success": False, "error": "Failed to extract text from resume PDF", "status": 400}

        job_description = job_post.description or ""
        started_at = datetime.now(timezone.utc)
        analysis_result = self.analyze_resume(resume_text, job_description)
        finished_at = datetime.now(timezone.utc)
        processing_time_ms = int((finished_at - started_at).total_seconds() * 1000)

        # 4) Build structured JSON as requested schema
        now_iso = finished_at.replace(microsecond=0).isoformat().replace("+00:00", "Z")
        ai_assessment_summary = None
        if isinstance(analysis_result.get("analysis"), dict):
            # Place the whole dict as a compact string summary
            try:
                ai_assessment_summary = json.dumps(analysis_result["analysis"], ensure_ascii=False)
            except Exception:
                ai_assessment_summary = str(analysis_result["analysis"])
        else:
            ai_assessment_summary = str(analysis_result.get("analysis"))

        structured_output: Dict[str, Any] = {
            "parsing_audit": {
                "model_version": "mistralai/Mixtral-8x7B-Instruct-v0.1",
                "parsing_status": "Success" if analysis_result.get("success") else "Failed",
                "parsed_at": now_iso,
                "error_log": None if analysis_result.get("success") else analysis_result.get("analysis", {}),
                "processing_time_ms": processing_time_ms,
            },
            "extraction_summary": {
                "total_experience_years": None,
                "latest_role": None,
                "latest_company": None,
                "is_prefill_successful": bool(analysis_result.get("success")),
                "red_flags": [],
                "ai_tags": [],
            },
            "structured_data": {
                "contact_info": {
                    "linkedin_url": None,
                    "portfolio_url": None,
                },
                "skills": [],
                "education_history": [],
                "work_experience": [],
            },
            "ai_assessment": {
                "ai_summary": ai_assessment_summary,
                "overall_fit_score": None,
                "match_breakdown": {
                    "experience_relevance_score": None,
                    "skills_overlap_score": None,
                    "education_level_score": None,
                    "total_calculated_score": None,
                },
            },
        }

        # 5) Upsert ResumeParsingData
        parsing_row: Optional[ResumeParsingData] = ResumeParsingData.query.filter_by(application_id=application.id).first()
        if parsing_row is None:
            parsing_row = ResumeParsingData(
                application_id=application.id,
                raw_text=resume_text,
                ai_output_structured=structured_output,
            )
            db.session.add(parsing_row)
        else:
            parsing_row.raw_text = resume_text
            parsing_row.ai_output_structured = structured_output

        db.session.commit()

        return {
            "success": True,
            "application_id": str(application.id),
            "job_id": str(application.job_id),
            "ai_output_structured": structured_output,
        }

