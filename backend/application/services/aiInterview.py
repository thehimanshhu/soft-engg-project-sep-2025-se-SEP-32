import requests
import json
from datetime import datetime
from typing import Dict, List, Optional

class AIInterviewer:
    """
    AI Interview Agent using Ollama local LLM
    """
    
    def __init__(self, model: str = "llama3.2"):
        """
        Initialize with Ollama model
        Popular models: llama3.2, mistral, phi, gemma, llama3.1
        """
        self.model = model
        self.ollama_url = "http://localhost:11434/api/generate"
        self.conversation_history = []
        self.interview_data = {
            'candidate_info': {},
            'questions_asked': [],
            'responses': [],
            'evaluation': {},
            'start_time': None,
            'end_time': None
        }
        
    def check_ollama_running(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def list_available_models(self) -> List[str]:
        """List all installed Ollama models"""
        try:
            response = requests.get("http://localhost:11434/api/tags")
            if response.status_code == 200:
                models = response.json().get('models', [])
                return [model['name'] for model in models]
            return []
        except:
            return []
    
    def initialize_interview(self, parsed_resume: Dict, job_role: str, job_description: str):
        """Initialize interview with candidate's resume data"""
        self.interview_data['candidate_info'] = parsed_resume
        self.interview_data['job_role'] = job_role
        self.interview_data['job_description'] = job_description
        self.interview_data['start_time'] = datetime.now().isoformat()
        
        # Create system prompt
        self.system_prompt = f"""You are a professional technical interviewer conducting an interview for the position of {job_role}.

Job Description: {job_description}

Candidate Information:
- Name: {parsed_resume.get('name', 'N/A')}
- Skills: {', '.join(parsed_resume.get('skills', []))}
- Education: {', '.join(parsed_resume.get('education', []))}
- Experience: {parsed_resume.get('experience', 'N/A')}

Your responsibilities:
1. Ask ONE clear question at a time
2. Keep questions concise, relevant, and professional
3. Progress naturally through the interview stages
4. Ask 8-10 questions total throughout the interview
5. Adapt follow-up questions based on candidate responses
6. Be encouraging and maintain a professional tone
7. Probe deeper into skills and experience mentioned in the resume

Interview Structure:
- Start with a warm greeting and brief introduction
- Progress through: Technical Skills → Past Experience → Problem-solving → Behavioral Questions → Closing
- End by asking if the candidate has any questions

Important: Only ask ONE question per response. Do not ask multiple questions at once."""

    def call_ollama(self, prompt: str, stream: bool = False) -> str:
        """Call local Ollama API"""
        
        # Build conversation context
        full_prompt = f"{self.system_prompt}\n\nConversation:\n"
        
        for msg in self.conversation_history:
            role = "Interviewer" if msg["role"] == "assistant" else "Candidate"
            full_prompt += f"{role}: {msg['content']}\n"
        
        if prompt:
            full_prompt += f"Candidate: {prompt}\n"
        
        full_prompt += "Interviewer:"
        
        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": stream,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
                "num_predict": 300
            }
        }
        
        try:
            response = requests.post(self.ollama_url, json=payload, timeout=60)
            
            if response.status_code == 200:
                if stream:
                    result = ""
                    for line in response.iter_lines():
                        if line:
                            json_response = json.loads(line)
                            if 'response' in json_response:
                                chunk = json_response['response']
                                result += chunk
                                print(chunk, end='', flush=True)
                    print()  # New line after streaming
                    return result.strip()
                else:
                    data = response.json()
                    return data.get('response', '').strip()
            else:
                return f"Error: Ollama returned status code {response.status_code}"
                
        except requests.exceptions.Timeout:
            return "Error: Request timed out. The model might be processing a complex response."
        except Exception as e:
            return f"Error calling Ollama: {str(e)}"
    
    def ask_question(self, user_response: Optional[str] = None, stream: bool = False) -> str:
        """Generate next interview question based on conversation flow"""
        
        if user_response:
            self.conversation_history.append({
                "role": "user",
                "content": user_response
            })
            self.interview_data['responses'].append(user_response)
        
        # Get response from Ollama
        assistant_message = self.call_ollama(user_response if user_response else "", stream=stream)
        
        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_message
        })
        self.interview_data['questions_asked'].append(assistant_message)
        
        return assistant_message
    
    def evaluate_interview(self) -> Dict:
        """Evaluate candidate based on the complete interview"""
        
        transcript = self._format_transcript()
        
        evaluation_prompt = f"""Based on this interview for the position of {self.interview_data['job_role']}, provide a comprehensive evaluation of the candidate.

Interview Transcript:
{transcript}

Provide your evaluation in this exact format:

Technical Skills: [score 1-10] - [detailed comment on technical competency]
Communication Skills: [score 1-10] - [detailed comment on communication ability]
Problem Solving: [score 1-10] - [detailed comment on problem-solving approach]
Cultural Fit: [score 1-10] - [detailed comment on team and culture fit]
Overall Score: [average of above scores]
Recommendation: [Highly Recommended / Recommended / Maybe / Not Recommended]

Strengths:
- [strength 1]
- [strength 2]
- [strength 3]

Areas for Improvement:
- [area 1]
- [area 2]
- [area 3]

Summary: [Provide a 3-4 sentence comprehensive summary of the candidate's performance]"""

        print("\nGenerating comprehensive evaluation...")
        eval_response = self.call_ollama(evaluation_prompt)
        
        # Parse evaluation
        evaluation = {
            'raw_evaluation': eval_response,
            'technical_skills': self._extract_score(eval_response, 'Technical Skills'),
            'communication_skills': self._extract_score(eval_response, 'Communication Skills'),
            'problem_solving': self._extract_score(eval_response, 'Problem Solving'),
            'cultural_fit': self._extract_score(eval_response, 'Cultural Fit'),
            'overall_score': self._extract_score(eval_response, 'Overall Score'),
            'recommendation': self._extract_recommendation(eval_response),
            'strengths': self._extract_list_items(eval_response, 'Strengths'),
            'areas_for_improvement': self._extract_list_items(eval_response, 'Areas for Improvement'),
            'summary': self._extract_summary(eval_response)
        }
        
        self.interview_data['evaluation'] = evaluation
        self.interview_data['end_time'] = datetime.now().isoformat()
        
        return evaluation
    
    def _extract_score(self, text: str, category: str) -> str:
        """Extract score from evaluation text"""
        import re
        pattern = f"{category}:?\\s*(\\d+(?:\\.\\d+)?)"
        match = re.search(pattern, text, re.IGNORECASE)
        return match.group(1) if match else "N/A"
    
    def _extract_recommendation(self, text: str) -> str:
        """Extract recommendation from evaluation"""
        import re
        pattern = r"Recommendation:?\s*([^\n]+)"
        match = re.search(pattern, text, re.IGNORECASE)
        return match.group(1).strip() if match else "N/A"
    
    def _extract_list_items(self, text: str, section: str) -> List[str]:
        """Extract list items from a section"""
        import re
        pattern = f"{section}:([^\\n]*(?:\\n[-•*]\\s*[^\\n]+)*)"
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        
        if match:
            items_text = match.group(1)
            items = re.findall(r'[-•*]\s*([^\n]+)', items_text)
            return [item.strip() for item in items if item.strip()]
        return []
    
    def _extract_summary(self, text: str) -> str:
        """Extract summary from evaluation"""
        import re
        pattern = r"Summary:?\s*([^\n]+(?:\n(?![\w\s]+:)[^\n]+)*)"
        match = re.search(pattern, text, re.IGNORECASE)
        return match.group(1).strip() if match else "N/A"
    
    def _format_transcript(self) -> str:
        """Format conversation as readable transcript"""
        transcript = []
        for msg in self.conversation_history:
            role = "INTERVIEWER" if msg["role"] == "assistant" else "CANDIDATE"
            transcript.append(f"{role}: {msg['content']}")
        return "\n\n".join(transcript)
    
    def save_interview_report(self, filename: str = None):
        """Save complete interview report to JSON file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            candidate_name = self.interview_data['candidate_info'].get('name', 'candidate')
            candidate_name = candidate_name.replace(' ', '_').lower()
            filename = f"interview_{candidate_name}_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.interview_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n✓ Interview report saved to: {filename}")
        return filename
    
    def print_evaluation(self):
        """Print formatted evaluation results"""
        eval_data = self.interview_data.get('evaluation', {})
        
        print("\n" + "="*70)
        print("INTERVIEW EVALUATION REPORT")
        print("="*70)
        print(f"Candidate: {self.interview_data['candidate_info'].get('name', 'N/A')}")
        print(f"Position: {self.interview_data['job_role']}")
        print(f"Interview Date: {self.interview_data['start_time'][:10]}")
        print(f"Model Used: {self.model}")
        print("-"*70)
        
        print(f"\nTechnical Skills: {eval_data.get('technical_skills', 'N/A')}/10")
        print(f"Communication Skills: {eval_data.get('communication_skills', 'N/A')}/10")
        print(f"Problem Solving: {eval_data.get('problem_solving', 'N/A')}/10")
        print(f"Cultural Fit: {eval_data.get('cultural_fit', 'N/A')}/10")
        
        print(f"\nOverall Score: {eval_data.get('overall_score', 'N/A')}/10")
        print(f"Recommendation: {eval_data.get('recommendation', 'N/A')}")
        
        strengths = eval_data.get('strengths', [])
        if strengths:
            print(f"\nStrengths:")
            for strength in strengths:
                print(f"  • {strength}")
        
        improvements = eval_data.get('areas_for_improvement', [])
        if improvements:
            print(f"\nAreas for Improvement:")
            for area in improvements:
                print(f"  • {area}")
        
        summary = eval_data.get('summary', '')
        if summary and summary != 'N/A':
            print(f"\nSummary:")
            print(f"  {summary}")
        
        print("\n" + "-"*70)
        print("Raw Evaluation:")
        print(eval_data.get('raw_evaluation', 'No evaluation available'))
        print("="*70)


def conduct_interview():
    """Main function to conduct an interactive interview"""
    
    print("="*70)
    print("AI INTERVIEW SYSTEM (Powered by Ollama)")
    print("="*70)
    
    # Initialize interviewer
    interviewer = AIInterviewer()
    
    # Check if Ollama is running
    print("\nChecking Ollama connection...")
    if not interviewer.check_ollama_running():
        print("\nERROR: Cannot connect to Ollama!")
        print("\nPlease ensure:")
        print("1. Ollama is installed (https://ollama.ai/download)")
        print("2. A model is pulled (e.g., 'ollama pull llama3.2')")
        print("3. Ollama is running (it usually starts automatically)")
        print("\nTo manually start: ollama serve")
        return
    
    print("✓ Connected to Ollama successfully!")
    
    # Show available models
    models = interviewer.list_available_models()
    if models:
        print(f"\nAvailable models: {', '.join(models)}")
        model_choice = input(f"Select model (press Enter for llama3.2): ").strip()
        if model_choice and model_choice in models:
            interviewer.model = model_choice
            print(f"Using model: {model_choice}")
        else:
            print(f"Using default model: llama3.2")
    
    # Get interview details
    print("\n" + "-"*70)
    print("INTERVIEW SETUP")
    print("-"*70)
    
    # Sample candidate data (in production, this comes from resume parser)
    sample_resume = {
        'name': input("Candidate Name: ").strip() or 'John Doe',
        'email': 'candidate@email.com',
        'phone': '+1-234-567-8900',
        'skills': ['Python', 'Machine Learning', 'Django', 'AWS', 'SQL'],
        'education': ["Bachelor's in Computer Science"],
        'experience': '3 years'
    }
    
    job_role = input("Job Role: ").strip() or "Software Engineer"
    job_description = input("Job Description: ").strip() or "Develop and maintain backend services using Python"
    
    # Initialize interview
    interviewer.initialize_interview(sample_resume, job_role, job_description)
    
    print("\n" + "="*70)
    print("INTERVIEW IN PROGRESS")
    print("="*70)
    print("Commands:")
    print("  - Type your answer and press Enter")
    print("  - Type 'END INTERVIEW' to conclude")
    print("  - Type 'SKIP' to move to next question")
    print("-"*70 + "\n")
    
    # Start interview with opening question
    print("Generating opening question...\n")
    question = interviewer.ask_question(stream=True)
    print()
    
    # Interview loop
    question_count = 1
    while True:
        response = input("\nYOU: ").strip()
        
        if response.upper() == "END INTERVIEW":
            print("\n" + "="*70)
            print("Interview concluded by user")
            print("="*70)
            break
        
        if response.upper() == "SKIP":
            print("\nSkipping to next question...")
            response = "I'd prefer not to answer that question."
        
        if not response:
            continue
        
        question_count += 1
        
        # Check if interview should end
        if question_count > 10:
            print("\n" + "="*70)
            print("Interview concluded (reached question limit)")
            print("="*70)
            break
        
        print(f"\n[Question {question_count}] Generating response...")
        next_question = interviewer.ask_question(response, stream=True)
        print()
        
        # Check if interviewer is ending the interview
        if any(phrase in next_question.lower() for phrase in ['thank you for', 'concludes our', 'end of', 'that wraps up']):
            print("\n" + "="*70)
            print("Interview concluded by interviewer")
            print("="*70)
            break
    
    # Evaluate interview
    print("\nEvaluating candidate performance...")
    print("This may take a moment...\n")
    interviewer.evaluate_interview()
    interviewer.print_evaluation()
    
    # Save report
    filename = interviewer.save_interview_report()
    
    print(f"\n✓ Interview completed successfully!")
    print(f"Total questions asked: {len(interviewer.interview_data['questions_asked'])}")
    print(f"Report saved to: {filename}")


if __name__ == "__main__":
    conduct_interview()