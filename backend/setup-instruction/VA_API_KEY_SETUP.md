# VA API Key Setup Guide for DPT-2

This guide will help you obtain and configure a VA (Visual AI) API key from Landing AI for using the DPT-2 document parsing model.

## What is VA API and DPT-2?

- **VA API**: Visual AI API provided by Landing AI for document parsing and data extraction
- **DPT-2**: Document Parsing Technology version 2, a state-of-the-art model for extracting structured data from documents (PDFs, images, etc.)
- **Use Case**: In this project, DPT-2 is used to parse resumes and extract structured information like personal details, skills, education, and work experience

## Prerequisites

- A valid email address
- Access to the internet
- A web browser

## Step-by-Step Guide

### Step 1: Visit Landing AI Website

1. Open your web browser and navigate to: **https://landing.ai/**
2. Click on **"Sign Up"** or **"Get Started"** button (usually located in the top right corner)

### Step 2: Create an Account

1. Fill in the registration form with:
   - Your email address
   - A strong password
   - Your name (if required)
2. Verify your email address by clicking the confirmation link sent to your inbox
3. Complete any additional profile information if prompted

### Step 3: Access the API Dashboard

1. After logging in, navigate to the **Dashboard** or **API** section
2. Look for **"API Keys"**, **"Credentials"**, or **"Developer Settings"** in the navigation menu
3. If you don't see these options, look for:
   - **"Document AI"** or **"VA API"** section
   - **"Settings"** → **"API Keys"**
   - **"Developer Tools"** → **"API Keys"**

### Step 4: Generate API Key

1. Click on **"Create API Key"** or **"Generate New Key"** button
2. Give your API key a descriptive name (e.g., "Resume Parser - DPT-2")
3. Select the appropriate permissions/scopes:
   - **Document Parsing** or **ADE (Automated Document Extraction)**
   - Ensure **DPT-2** or **dpt-2-latest** model access is enabled
4. Click **"Generate"** or **"Create"**

### Step 5: Copy Your API Key

1. **Important**: Copy the API key immediately - it will only be shown once!
2. The API key format is typically a base64-encoded string like:
   ```
   dXNlcm5hbWU6cGFzc3dvcmQ=
   ```
   or a longer alphanumeric string

### Step 6: Configure in Your Project

1. Navigate to your project's `backend` directory
2. Open or create a `.env` file in the `backend` directory
3. Add the following line:
   ```env
   VA_API_KEY=your_api_key_here
   ```
   Replace `your_api_key_here` with the actual API key you copied

4. **Important**: Make sure `.env` is in your `.gitignore` file to prevent committing your API key to version control!

### Step 7: Verify Configuration

1. Restart your Flask application if it's running
2. The application will automatically load the `VA_API_KEY` from the `.env` file
3. Test the API by:
   - Uploading a resume through the `/api/autofill-form` endpoint
   - Or using the resume analysis feature

## API Endpoints Used

The project uses the following VA API endpoints:

1. **Parse Endpoint**: `https://api.va.landing.ai/v1/ade/parse`
   - Converts PDF documents to markdown format
   - Model: `dpt-2-latest`

2. **Extract Endpoint**: `https://api.va.landing.ai/v1/ade/extract`
   - Extracts structured data from markdown using JSON schema
   - Uses the markdown output from the parse endpoint

## Authentication Format

The API uses **Basic Authentication** with the API key:

```python
headers = {"Authorization": f"Basic {VA_API_KEY}"}
```

The API key should be in the format: `username:password` (base64 encoded) or a direct token string, depending on Landing AI's current authentication method.

## Troubleshooting

### Error: "VA_API_KEY not found in environment variables"

**Solution**: 
- Ensure the `.env` file exists in the `backend` directory
- Verify the variable name is exactly `VA_API_KEY` (case-sensitive)
- Restart your application after adding the key
- Check that `python-dotenv` is installed: `pip install python-dotenv`

### Error: "VA API request failed: 401 Unauthorized"

**Solution**:
- Verify your API key is correct (no extra spaces or characters)
- Check if your API key has expired or been revoked
- Ensure you have the correct permissions for DPT-2 model access
- Try regenerating the API key from the Landing AI dashboard

### Error: "VA API request failed: 403 Forbidden"

**Solution**:
- Check if your account has access to the DPT-2 model
- Verify your subscription/plan includes document parsing features
- Contact Landing AI support if you believe you should have access

### Error: "Connection timeout" or "Request timeout"

**Solution**:
- Check your internet connection
- Verify the API endpoint URL is correct
- The timeout is set to 60 seconds - large files may need more time
- Check Landing AI's status page for service outages

## API Usage Limits

- Check your Landing AI account dashboard for:
  - **Rate limits**: Number of requests per minute/hour/day
  - **Usage quotas**: Total requests per billing period
  - **File size limits**: Maximum document size allowed

## Security Best Practices

1. **Never commit API keys to version control**
   - Always use `.env` files
   - Add `.env` to `.gitignore`
   - Use environment variables in production

2. **Rotate API keys regularly**
   - Generate new keys periodically
   - Revoke old keys that are no longer in use

3. **Use different keys for different environments**
   - Development key for local testing
   - Production key for live applications
   - Never share keys between environments

4. **Monitor API usage**
   - Regularly check your Landing AI dashboard for unusual activity
   - Set up alerts for unexpected usage spikes

## Additional Resources

- **Landing AI Documentation**: https://docs.landing.ai/
- **VA API Documentation**: Check Landing AI's documentation for the latest API reference
- **DPT-2 Model Information**: Refer to Landing AI's model documentation
- **Support**: Contact Landing AI support if you encounter issues

## Example .env File

```env
# VA API Configuration
VA_API_KEY=your_va_api_key_here

# Other API Keys (if needed)
GEMINI_API_KEY=your_gemini_api_key_here
HUGGINGFACE_API_KEY=your_huggingface_api_key_here

# Database Configuration
SQLALCHEMY_DATABASE_URI=your_database_uri_here
SECRET_KEY=your_secret_key_here
```

## Testing Your API Key

You can test your API key using a simple Python script:

```python
import requests
import os
from dotenv import load_dotenv

load_dotenv()

VA_API_KEY = os.environ.get("VA_API_KEY")
headers = {"Authorization": f"Basic {VA_API_KEY}"}

# Test with a sample PDF (replace with your actual PDF path)
with open("sample_resume.pdf", "rb") as f:
    response = requests.post(
        url="https://api.va.landing.ai/v1/ade/parse",
        headers=headers,
        files=[("document", ("resume.pdf", f, "application/pdf"))],
        data={"model": "dpt-2-latest"},
        timeout=60
    )

if response.status_code == 200:
    print("✅ API Key is working correctly!")
    print(f"Response: {response.json()}")
else:
    print(f"❌ Error: {response.status_code}")
    print(f"Message: {response.text}")
```

## Need Help?

If you encounter any issues:
1. Check the [Landing AI Documentation](https://docs.landing.ai/)
2. Review the error messages in your application logs
3. Contact Landing AI support through their website
4. Check your project's issue tracker or contact your team lead

---

**Last Updated**: January 2025  
**API Version**: DPT-2 Latest  
**Service Provider**: Landing AI

