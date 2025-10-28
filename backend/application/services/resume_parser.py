import os
import json
import io
from typing import Dict, TypedDict, Any, Optional
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from PyPDF2 import PdfReader
from langgraph.graph import StateGraph, END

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


# Default job description for GenAI-LLM Research Intern position
DEFAULT_JOB_DESCRIPTION = """
Job Title: GenAI-LLM Research Intern (REMOTE)
Job Description:
This is a remote position.
Conduct experiments and reports results reliably, with guidance.
Experiments include (but are not limited to):
- Benchmark open-source LLMs (gpt-oss-120/20b, Llama models, etc.) against the proprietary LLMs (like OpenAI's GPT-4o/-mini, Grok, etc.)
- Experiment with LLMs to create the scalable and search-efficient KB, synthetic QA generation from the digital documents, and Prompting optimizations to build the scalable chatbots
- Evaluate language translation models/services for Indian languages (e.g., Bhashini, Sarvam, Google Translate, etc.)
- Assess Speech models for Indian languages for ASR (STT) and TTS tasks (e.g., Amazon Polly, AI4Bharat's Conformers, Sarvam, etc.)
- Improve the existing RAG-QA pipeline by finding performance gaps, benchmark different Retrieval (Embedding) and chunking techniques
- Gather, clean, analyze, and process the text and speech data for building the knowledge base (KB) for conversational chatbots.
- Learns to derive insights from experiments and next steps
- Watches incoming data regularly and performs quality checks
- Collaborates with cross-functional teams to complete tasks on time
- Proactively seeks help and required information from peers
- Communicate the research findings in a clean and compact manner
- Supports development of good and clean codebases with documentation of code and work consistently with high standards
- Communicates and presents results effectively with peers
- Stay updated with recent advancements in GenAI-LLMs, ASR (STT and TTS), RAG-QA, Evaluation of LLMs, etc. (that can be applied in our product)
- Develops expertise with typical ML tooling such as Pandas, ML frameworks (Pytorch, Scikit-Learn), Excel (Pivot tables), Visualization libraries, Experiment monitoring (Weights & Biases), GitHub
- Learns to work efficiently with tooling: Unix, VSCode, Google office suite, Calendar, Slack
- Ability to work in a fast-paced startup environment
- Eagerness to learn, and apply the latest research/work happening in the domain in the solution
Requirements:
- Good at AI/ML fundamentals
- Good at LLM fundamentals like RAG-QA, Prompt Engineering, Evaluations, Vector Stores, Retrievals and Chunking, Fine-tuning, Synthetic data generation, model deployment, etc.
- Experience with GenAI tools (but not limited to) like LangChain, LlamaIndex, LlamaParse, Langfuse, FAISS, Chroma, vLLM, OpenAI toolkits and SDK, etc.
- Familiarity with OpenAI models and tools, Open-source LLM models like gpt-oss, Llama, Gemma, Mistral, Wave2Vec2, Bhashini's or AI4Bharat's language translation model, etc.
- Familiarity with Docker, AWS, GCP is a plus
- Strong Python coding and debugging skills, hands-on experience with some of the Data Science toolkits like Pandas, Numpy, Matplotlib/Seaborn, etc. and preferably at least one Deep Learning Framework among Pytorch (preferably), Keras, TensorFlow, etc.
- Should have completed coursework in Probability, Linear Algebra, Calculus and preferably has some exposure to AI / Machine Learning.
- Highly preferred to have demonstrated experience of working in the field via an internship or project. Do provide links to some of your open-source projects.
- Prior exposure to Linux/Unix is expected before joining for the internship.
"""
