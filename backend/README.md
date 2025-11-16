# SE Project - GENHIRE

Software Engineering Project - SEP 2025, Team 32

### Backend Setup
1. Navigate to the backend directory:
    ```bash
    cd backend
    ```
2. Create Virtual Environment:
    ```bash
    # For Linux/bash
    python3 -m venv .myenv
    # For windows
    python -m venv .myenv
    ```
3. Activate Virtual Environment:
    ```bash
    # For Linux/bash
    source .myenv/bin/bash
    # For windows
    .myenv/Scripts/activate
    ```
4. Install FFmpeg (Required for Whisper)
    ```bash
    # For Linux/bash
    sudo apt update
    sudo apt install ffmpeg
    ```    

5. Install Python dependencies:
    ```bash
    pip install -r requirements.txt
    ```

6. Run the backend server:
    ```bash
    python3 app.py
    ```
7. Access the backend at:
    ```
    http://127.0.0.1:5000
    ```
8. Access Swagger UI
    ```
    Once the backend server is running, open:
    http://127.0.0.1:5000/docs
    ```  
AI-Interview Module Endpoints

| Endpoint | Method | Description | Role Required |
|----------|--------|-------------|----------------|
| `/start_session` | POST | Start a new AI interview session | **applicant** |
| `/get_question/{session_id}` | GET | Retrieve next interview question (audio) | **applicant** |
| `/submit_audio/{session_id}` | POST | Upload audio answer (.webm) | **applicant** |