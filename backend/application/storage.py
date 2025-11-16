from supabase import create_client, Client
import os
import uuid
from typing import Dict, Any
from dotenv import load_dotenv


load_dotenv()


SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
RESUME_BUCKET_NAME = "resumes"

try:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    print("Supabase client initialized successfully.")
except Exception as e:
    print(f"Error initializing Supabase client: {e}")
    supabase = None
    

def upload_resume_file(applicant_id: uuid.UUID, file_data: bytes, file_name: str) -> Dict[str, Any]:
    """
    Uploads the resume file securely to the private Supabase Storage bucket.
    
    The file is named uniquely using a UUID and categorized by applicant_id.

    Parameters
    ----------
    applicant_id: uuid.UUID
        The UUID of the User/Applicant.
    file_data: bytes
        The binary content of the file (read from request.files).
    file_name: str
        The original filename (used to get the extension).

    Return
    -------
    Dict[str, Any]
        Dictionary containing storage_path and success status.
    """
    if not supabase:
        return {"success": False, "error": "Supabase client not initialized."}
    file_extension = os.path.splitext(file_name)[1].lower()
    storage_path = f"{applicant_id}/{uuid.uuid4()}{file_extension}"

    try:
        supabase.storage.from_(RESUME_BUCKET_NAME).upload(
            file=file_data,
            path=storage_path,
            file_options={"content-type": f"application/{file_extension[1:]}"}
        )
        
        return {
            "success": True,
            "storage_path": storage_path,
            "mime_type": f"application/{file_extension[1:]}"
        }
    except Exception as e:
        print(f"Supabase Upload Error for {storage_path}: {e}")
        return {"success": False, "error": str(e)}
    

def get_signed_resume_url(storage_path: str, expiry_seconds: int = 60) -> str | None:
    """
    Generates a temporary, secure URL for an authorized user to access a private file.
    
    Parameters
    ----------
    storage_path: str
        The internal key stored in the Application table.
    expiry_seconds: int
        Time (in seconds) the link will be valid (default: 60 seconds).
    
    Return
    ------
    Str | None
        The temporary Signed URL string, or None on failure.
    """
    if not supabase:
        return None
        
    try:
        response = supabase.storage.from_(RESUME_BUCKET_NAME).create_signed_url(
            path=storage_path, 
            expires_in=expiry_seconds
        )
        return response['signedURL']
        
    except Exception as e:
        print(f"Error generating signed URL for {storage_path}: {e}")
        return None
