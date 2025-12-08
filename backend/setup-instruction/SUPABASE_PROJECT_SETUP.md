# 🤖 GenHire: GenAI-Powered HR Automation Platform

## 1. Project Overview
GenHire is a comprehensive talent acquisition platform designed to operationalize data-intensive, cognitively demanding hiring workflows. It leverages **Generative AI (Nous Agent)** for context-aware job description creation and uses a **high-security, UUID-based schema integrated with Supabase Storage** for secure PII management.

The system automates resume parsing, scores candidate fit, and orchestrates the entire screening pipeline using an **AI Voice Agent**, ensuring a scalable, transparent, and efficient recruitment cycle.

---

## 2. Supabase Project Setup Guide (Cloud Free Tier)

This guide ensures you correctly set up the necessary cloud resources for your backend.

---

## 2.1 Supabase Account and Project Creation
1. **Navigate to Supabase:** Go to [supabase.com](https://supabase.com) and sign up or log in.  
2. After SignUp Click On **Create Organization**
3. Fill  name as **GenHire DEMO**
4. And Choose **Create Organization**


## 2.2 **New Project:** Click **"New Project"** from your dashboard.  
1. **Configure:**  
   - Set the Project Name 
   - Choose a strong **Database Password** (store securely!)  
   - Region: Select **South Asia (Mumbai)** 
   - then Click Create Project
2. **Wait:** Allow several minutes for the project to provision.

---

## 2.3 Secure API Key Retrieval

1. Find **Project Settings** in Left Sidebar.  
    - **Copy Keys:**  
        - **Project URL** from **Data API**
        - `service_role` (Secret) key   from **API KEY**
2. **Update `.env`:** Add the following:

    ```env
    SUPABASE_URL=https://[YOUR_PROJECT_REF].supabase.co
    SUPABASE_KEY=YOUR_SERVICE_ROLE_SECRET_KEY
    ```

## 2.4 Connection Strings Retrieval

1. **Click on "Connection"** at the top of the Supabase dashboard.  
2. In **Connection String**, select the method **Transaction pooler** and **copy the connection string**.  
3. **Update `.env`:** Add the following variable and paste your connection string:

    ```env
    SQLALCHEMY_DATABASE_URI="YOUR_TRANSACTION_POOLER_CONNECTION_STRING"
    ```
    - Replace **[YOUR-PASSWORD]** with the project password that you saved at the time of creating the project.


# 3. Bucket Setup 

## 3.1 Create Buckets
* In the Supabase dashboard, navigate to **Storage** in the left sidebar.  
* Click **"Create a new bucket"**.  
* Name and configure the following buckets:
    - Bucket name `resumes` 
    - Public Bucket: Keep it **unchecked** for security.
    - Restrict MIME types : Check this box and add MIME types 
        ```
        application/pdf, application/msword, 
        application/vnd.openxmlformats-officedocument.wordprocessingml.document 
        ```
        for resumes.
    - Click **"Create"** to finalize the bucket.