# SE Project - GENHIRE

Software Engineering Project - SEP 2025, Team 32

---

# Instructions to Run the Application

This guide combines setup steps for the backend, frontend, Supabase configuration, and Google Cloud integration.

---

## 1. Backend Setup

### Step 1: Navigate to Backend Directory

```
cd backend
```

### Step 2: Generate and Save Credentials

Follow these files for credential setup (go to `backend/setup-instruction` directory ):
* `VA_API_KEY_SETUP.md`
* `GEMINI_API_KEY_SETUP.md`
* `SUPABASE_PROJECT_SETUP.md`
* `GOOGLE_AUTH_CREDENTIALS.md`

Check `.env.example` for required environment variables.

### Step 3: Create Virtual Environment

```
# Linux/macOS
python3 -m venv .myenv

# Windows
python -m venv .myenv
```

### Step 4: Activate Virtual Environment

```
# Linux/macOS
source .myenv/bin/activate

# Windows
.myenv\Scripts\activate
```

### Step 5: Install FFmpeg (Required for Whisper)

```
sudo apt update
sudo apt install ffmpeg
```

### Step 6: Install Backend Dependencies

```
pip install -r requirements.txt
```

### Step 7: Set Up Environment Variables

```
# Linux/macOS
cp .env.example .env

# Windows
copy .env.example .env
```

### Step 8: Generate Required Keys

* Generate 64‑character `SECRET_KEY`:

```
openssl rand -hex 32
```

* Generate 32‑character `SECURITY_PASSWORD_SALT`:

```
openssl rand -hex 16
```

* Obtain `GOOGLE_API_KEY` from Google Cloud Console.
* Update `.env` with generated values.

### Step 9: Database Initialization

```
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

---

## 2. Supabase Project Setup (Cloud Free Tier)

### 2.1 Create Account & Organization

1. Visit [https://supabase.com](https://supabase.com) and sign up.
2. Create organization named **GenHire DEMO**.

### 2.2 Create New Project

* Enter project name
* Set a strong database password
* Choose **South Asia (Mumbai)** region
* Wait for provisioning

### 2.3 Get API Keys

* Go to **Project Settings**
* Copy **Project URL** and **service_role (secret) key**
* Add to `.env`:

```
SUPABASE_URL=https://[PROJECT].supabase.co
SUPABASE_KEY=YOUR_SERVICE_ROLE_SECRET_KEY
```

### 2.4 Database Connection String

* Go to **Connection → Transaction Pooler**
* Copy connection string
* Add to `.env`:

```
SQLALCHEMY_DATABASE_URI="YOUR_POOL_CONNECTION_STRING"
```

Replace `[YOUR-PASSWORD]` with your stored DB password.

### 2.5 Bucket Setup

* Go to **Storage → Create bucket**
* Name: `resumes`
* Disable public access
* Restrict MIME types:

```
application/pdf,
application/msword,
application/vnd.openxmlformats-officedocument.wordprocessingml.document
```

---

## 3. Google Cloud Setup (Gmail & Calendar API)

### Step 1: Create Google Cloud Project

* Go to console.cloud.google.com
* Create project — name it **GenHire-Agent**

### Step 2: Enable APIs

* Gmail API → Enable
* Google Calendar API → Enable

### Step 3: Configure OAuth Consent Screen

* External → Continue → Provide required details
* Publish the app

### Step 4: Create OAuth Credentials

* Credentials → Create → OAuth Client ID → Desktop App
* Download `credentials.json`
* Move file to:

```
backend/application/chatagent
```
### Step 5: Seed Database

```
python seed_data.py
```

### Step 6: Run Backend Server

```
python3 app.py
```
* Generate Google Auth Token. 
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
    
---

## 4. Frontend Setup

### Step 1: Open new terminal window

Allows running frontend parallelly.

### Step 2: Navigate to Frontend Directory

```
cd frontend
```

### Step 3: Install Frontend Dependencies

```
npm install
```

### Step 4: Start Frontend

```
npm run serve
```

Frontend available at:

```
http://localhost:5173
```

---

# 🎉 Setup Complete!

You have successfully configured and launched the application system.

---

## Login Credentials 

1 HR :
   - Email : datasci.quest@gmail.com
   - Password : himanshu@123

2 Applicant : 
   - Email : himanshusaini0825@gmail.com    
   - Password : himanshusaini0825@123

2 Support : 
   - Email : support1@gmail.com
   - Password : support1@gmail.com


**Team 32 | SE Project | SEP 2025**
