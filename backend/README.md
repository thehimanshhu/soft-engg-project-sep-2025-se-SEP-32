# SE Project - GENHIRE

Software Engineering Project - SEP 2025, Team 32

### Backend Setup
1. Navigate to the backend directory:
    ```bash
    cd backend
    ```
2. Generate and Save Credentials
    - ` Follow HUGGINGFACE_API_KEY_SETUP.md `
    - ` Follow VA_API_KEY_SETUP.md `
    - ` Follow GEMINI_API_KEY_SETUP.md `
    - ` Follow SUPABASE_PROJECT_SETUP.md `
    - ` Follow GOOGLE_AUTH_CREDENTIALS.md `

3. Make sure you setup the above credentials before running.
    Also Check .env.example to see all the required envirement Variables.

4. Create Virtual Environment:
    ```bash
    # For Linux/bash
    python3 -m venv .myenv
    # For windows
    python -m venv .myenv
    ```
5. Activate Virtual Environment:
    ```bash
    # For Linux/bash
    source .myenv/bin/bash
    # For windows
    .myenv/Scripts/activate
    ```
6. Install FFmpeg (Required for Whisper)
    ```bash
    # For Linux/bash
    sudo apt update
    sudo apt install ffmpeg
    ```    

6. Install Python dependencies:
    ```bash
    pip install -r requirements.txt
    ```

7. Run the backend server:
    ```bash
    python3 app.py
    ```

8. Generate Google Auth Token. 
    - Copy the url: 
        ![alt text](./setup-instruction/auth_configuration/image1.png)
    - Paste it in Browser (make sure you are loggend in with valid Gmail account)
        ![alt text](./setup-instruction/auth_configuration/image2.png)
    - Select the Account 
    - You will see Warning screen (as it is in development mode it's fine.)
        ![alt text](./setup-instruction/auth_configuration/image3.png)
    - Click On Advanced and Click On **Go To GenHire-Desktop-OAuth** (after go to the name depends on the application name that you might have set at the time of creating the credentials)
        ![alt text](./setup-instruction/auth_configuration/image4.png)

    - On this Page you have to Grant Access Click on **Select the all** and at the Bottom Click **Continue**.
        ![alt text](./setup-instruction/auth_configuration/image5.png)
    - IF you see **The authentication flow has completed. You may close this window.** 
        ![alt text](./setup-instruction/auth_configuration/image6.png)
        
        - you can close the window. now you can access the routes and apis.
        
9. Access the backend at:
    ```
    http://127.0.0.1:5000
    ```
10. Access Swagger UI
    ```
    Once the backend server is running, open:
    http://127.0.0.1:5000/docs
    ```  
