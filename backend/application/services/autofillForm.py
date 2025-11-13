import re
import PyPDF2
import docx
import spacy
from typing import Dict, List, Optional

class ResumeParser:
    def __init__(self):
        # Load spaCy model for NER (Named Entity Recognition)
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            print("Please install spaCy model: python -m spacy download en_core_web_sm")
            self.nlp = None
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text()
        return text
    
    def extract_text_from_docx(self, docx_path: str) -> str:
        """Extract text from DOCX file"""
        doc = docx.Document(docx_path)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text
    
    def extract_text_from_txt(self, txt_path: str) -> str:
        """Extract text from TXT file"""
        with open(txt_path, 'r', encoding='utf-8') as file:
            return file.read()
    
    def extract_email(self, text: str) -> Optional[str]:
        """Extract email address from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return emails[0] if emails else None
    
    def extract_phone(self, text: str) -> Optional[str]:
        """Extract phone number from text"""
        phone_patterns = [
            r'\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
            r'\b\d{10}\b',
            r'\(\d{3}\)\s*\d{3}-\d{4}'
        ]
        for pattern in phone_patterns:
            phones = re.findall(pattern, text)
            if phones:
                return phones[0]
        return None
    
    def extract_name(self, text: str) -> Optional[str]:
        """Extract name using NER"""
        if not self.nlp:
            # Fallback: assume first line is name
            lines = text.strip().split('\n')
            return lines[0].strip() if lines else None
        
        doc = self.nlp(text[:500])  # Check first 500 chars
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                return ent.text
        
        # Fallback to first line
        lines = text.strip().split('\n')
        return lines[0].strip() if lines else None
    
    def extract_skills(self, text: str) -> List[str]:
        """Extract skills from text"""
        # Common technical skills
        skill_keywords = [
            'python', 'java', 'javascript', 'c++', 'c#', 'ruby', 'php', 'swift',
            'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'spring',
            'sql', 'mysql', 'postgresql', 'mongodb', 'redis',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes',
            'machine learning', 'deep learning', 'data science', 'ai',
            'git', 'agile', 'scrum', 'jira'
        ]
        
        text_lower = text.lower()
        found_skills = []
        
        for skill in skill_keywords:
            if skill in text_lower:
                found_skills.append(skill.title())
        
        return list(set(found_skills))
    
    def extract_education(self, text: str) -> List[str]:
        """Extract education information"""
        education_keywords = [
            r"bachelor'?s?(?:\s+of\s+\w+)?(?:\s+in\s+[\w\s]+)?",
            r"master'?s?(?:\s+of\s+\w+)?(?:\s+in\s+[\w\s]+)?",
            r"phd|ph\.d\.?(?:\s+in\s+[\w\s]+)?",
            r"mba",
            r"b\.?tech|m\.?tech",
            r"b\.?sc|m\.?sc",
            r"associate'?s?\s+degree"
        ]
        
        education = []
        text_lower = text.lower()
        
        for pattern in education_keywords:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            education.extend(matches)
        
        return [edu.strip() for edu in education]
    
    def extract_experience_years(self, text: str) -> Optional[str]:
        """Extract years of experience"""
        patterns = [
            r'(\d+)\+?\s*years?\s+(?:of\s+)?experience',
            r'experience\s*:?\s*(\d+)\+?\s*years?'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                return match.group(1) + " years"
        
        return None
    
    def parse_resume(self, file_path: str) -> Dict[str, any]:
        """Main function to parse resume and extract information"""
        # Determine file type and extract text
        if file_path.endswith('.pdf'):
            text = self.extract_text_from_pdf(file_path)
        elif file_path.endswith('.docx'):
            text = self.extract_text_from_docx(file_path)
        elif file_path.endswith('.txt'):
            text = self.extract_text_from_txt(file_path)
        else:
            raise ValueError("Unsupported file format")
        
        # Extract all information
        parsed_data = {
            'name': self.extract_name(text),
            'email': self.extract_email(text),
            'phone': self.extract_phone(text),
            'skills': self.extract_skills(text),
            'education': self.extract_education(text),
            'experience': self.extract_experience_years(text),
            'raw_text': text
        }
        
        return parsed_data


class ApplicationForm:
    """Class to represent and auto-fill application form"""
    
    def __init__(self):
        self.form_data = {}
    
    def fill_form(self, parsed_data: Dict[str, any]):
        """Auto-fill form with parsed resume data"""
        self.form_data = {
            'full_name': parsed_data.get('name', ''),
            'email_address': parsed_data.get('email', ''),
            'phone_number': parsed_data.get('phone', ''),
            'skills': ', '.join(parsed_data.get('skills', [])),
            'education': ', '.join(parsed_data.get('education', [])),
            'years_of_experience': parsed_data.get('experience', ''),
        }
        
        return self.form_data
    
    def display_form(self):
        """Display the filled form"""
        print("\n" + "="*50)
        print("APPLICATION FORM - AUTO-FILLED")
        print("="*50)
        for field, value in self.form_data.items():
            print(f"{field.replace('_', ' ').title()}: {value}")
        print("="*50)


if __name__ == "__main__":
    
    parser = ResumeParser()
    resume_file = "sample_resume.pdf" 
    
    try:
        print("Parsing resume...")
        parsed_data = parser.parse_resume(resume_file)
        
        print("\nExtracted Information:")
        print("-" * 50)
        for key, value in parsed_data.items():
            if key != 'raw_text':
                print(f"{key.title()}: {value}")
        
        # Auto-fill application form
        form = ApplicationForm()
        form_data = form.fill_form(parsed_data)
        form.display_form()
        
        print("\n✓ Form successfully auto-filled!")
        
    except FileNotFoundError:
        print(f"Error: File '{resume_file}' not found.")
        print("Please update the 'resume_file' variable with the correct path.")
    except Exception as e:
        print(f"Error: {e}")