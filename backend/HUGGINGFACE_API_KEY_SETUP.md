# Hugging Face API Key Setup Guide

This guide will help you obtain and configure a Hugging Face API key for using their inference API and language models in this project.

## What is Hugging Face API?

- **Hugging Face**: A platform that provides access to thousands of pre-trained machine learning models
- **Inference API**: Allows you to run models hosted on Hugging Face without deploying them yourself
- **Use Case**: In this project, Hugging Face API is used for:
  - **Job Description Generation**: Using the `mistralai/Mixtral-8x7B-Instruct-v0.1` model to generate structured job descriptions
  - **AI-powered text generation**: Creating professional job descriptions from user inputs

## Prerequisites

- A valid email address
- Access to the internet
- A web browser
- A GitHub account (recommended, as Hugging Face supports GitHub OAuth)

## Step-by-Step Guide

### Step 1: Visit Hugging Face Website

1. Open your web browser and navigate to: **https://huggingface.co/**
2. Click on **"Sign Up"** button (usually located in the top right corner)

### Step 2: Create an Account

You can sign up using one of these methods:

**Option A: Using GitHub (Recommended)**
1. Click **"Sign up with GitHub"**
2. Authorize Hugging Face to access your GitHub account
3. Your account will be created automatically

**Option B: Using Email**
1. Enter your email address
2. Create a password (must be at least 8 characters)
3. Accept the terms of service
4. Click **"Sign Up"**
5. Verify your email address by clicking the confirmation link sent to your inbox

**Option C: Using Google**
1. Click **"Sign up with Google"**
2. Select your Google account
3. Authorize Hugging Face access

### Step 3: Access Your Profile Settings

1. After logging in, click on your **profile picture/avatar** in the top right corner
2. Select **"Settings"** from the dropdown menu
3. Alternatively, navigate directly to: **https://huggingface.co/settings**

### Step 4: Generate Access Token

1. In the Settings page, look for the **"Access Tokens"** section in the left sidebar
2. Click on **"Access Tokens"**
3. You'll see a list of your existing tokens (if any)
4. Click the **"New token"** button

### Step 5: Configure Your Token

1. **Name**: Give your token a descriptive name (e.g., "Job Description Generator - Production")
2. **Type**: Select the token type:
   - **Read**: For read-only access (viewing models, datasets)
   - **Write**: For creating and updating models, datasets, and spaces
   - For this project, **Read** access is sufficient for using the Inference API
3. Click **"Generate a token"**

### Step 6: Copy Your Token

1. **Important**: Copy the token immediately - it starts with `hf_` followed by a long string
   - Example format: `hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`
2. The token will only be displayed once for security reasons
3. If you lose it, you'll need to generate a new one

### Step 7: Configure in Your Project

1. Navigate to your project's `backend` directory
2. Open or create a `.env` file in the `backend` directory
3. Add one of the following lines (both variable names are supported):
   ```env
   HUGGINGFACE_API_KEY=your_token_here
   ```
   OR
   ```env
   HF_API_TOKEN=your_token_here
   ```
   Replace `your_token_here` with the actual token you copied (including the `hf_` prefix)

4. **Important**: Make sure `.env` is in your `.gitignore` file to prevent committing your API key to version control!

### Step 8: Verify Configuration

1. Restart your Flask application if it's running
2. The application will automatically load the API key from the `.env` file
3. Test the API by:
   - Generating a job description through the `/api/job-descriptions/generate` endpoint
   - Check the application logs for any authentication errors

## Model Used in This Project

The project uses the following Hugging Face model:

- **Model**: `mistralai/Mixtral-8x7B-Instruct-v0.1`
- **Task**: Text Generation
- **Purpose**: Generate structured job descriptions from user inputs
- **Configuration**:
  - `max_new_tokens`: 1000
  - `temperature`: 0.3

## Authentication Format

The API uses token-based authentication:

```python
headers = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}
```

Or when using LangChain's HuggingFaceEndpoint:
```python
HuggingFaceEndpoint(
    repo_id="mistralai/Mixtral-8x7B-Instruct-v0.1",
    huggingfacehub_api_token=api_key
)
```

## Troubleshooting

### Error: "HUGGINGFACE_API_KEY not found in environment variables"

**Solution**: 
- Ensure the `.env` file exists in the `backend` directory
- Verify the variable name is exactly `HUGGINGFACE_API_KEY` or `HF_API_TOKEN` (case-sensitive)
- Restart your application after adding the key
- Check that `python-dotenv` is installed: `pip install python-dotenv`
- Verify the token starts with `hf_` and is complete

### Error: "401 Unauthorized" or "Invalid token"

**Solution**:
- Verify your token is correct (no extra spaces, includes `hf_` prefix)
- Check if your token has been revoked or expired
- Generate a new token from the Hugging Face settings
- Ensure you're using the full token string

### Error: "403 Forbidden" or "Access denied"

**Solution**:
- Verify your token has the correct permissions (Read access is minimum required)
- Check if the model `mistralai/Mixtral-8x7B-Instruct-v0.1` requires special access
- Some models may require you to accept their terms of use on the model page
- Visit the model page and click "Agree and access repository" if prompted

### Error: "Model not found" or "Repository not found"

**Solution**:
- Verify the model ID is correct: `mistralai/Mixtral-8x7B-Instruct-v0.1`
- Check if the model is still available on Hugging Face
- Some models may have been moved or renamed
- Visit https://huggingface.co/mistralai/Mixtral-8x7B-Instruct-v0.1 to verify

### Error: "Rate limit exceeded" or "Too many requests"

**Solution**:
- Free tier has rate limits (check your account type)
- Wait a few minutes before retrying
- Consider upgrading to a paid plan for higher limits
- Implement rate limiting in your application
- Check your usage in the Hugging Face dashboard

### Error: "Connection timeout" or "Request timeout"

**Solution**:
- Check your internet connection
- Verify the API endpoint URL is correct
- Large models may take time to load (cold start)
- Increase timeout values in your code if needed
- Check Hugging Face's status page for service outages

## API Usage Limits

Hugging Face provides different tiers with varying limits:

### Free Tier
- Limited requests per month
- Rate limits on API calls
- Suitable for development and testing

### Pro Tier (Paid)
- Higher rate limits
- Priority access
- Better performance

Check your account dashboard at https://huggingface.co/settings/billing for:
- Current usage statistics
- Rate limits
- Billing information
- Upgrade options

## Accepting Model Terms

Some models require you to accept their terms of use:

1. Visit the model page: https://huggingface.co/mistralai/Mixtral-8x7B-Instruct-v0.1
2. If you see a prompt to accept terms, click **"Agree and access repository"**
3. You may need to be logged in with the same account that has the API token
4. This is a one-time action per model

## Security Best Practices

1. **Never commit API keys to version control**
   - Always use `.env` files
   - Add `.env` to `.gitignore`
   - Use environment variables in production

2. **Use different tokens for different environments**
   - Development token for local testing
   - Production token for live applications
   - Never share tokens between environments

3. **Rotate tokens regularly**
   - Generate new tokens periodically
   - Revoke old tokens that are no longer in use
   - Monitor token usage in your Hugging Face account

4. **Use minimal required permissions**
   - Use "Read" tokens when possible
   - Only grant "Write" access when necessary

5. **Monitor API usage**
   - Regularly check your Hugging Face dashboard
   - Set up alerts for unusual activity
   - Monitor costs if on a paid plan

## Additional Resources

- **Hugging Face Documentation**: https://huggingface.co/docs
- **Inference API Guide**: https://huggingface.co/docs/api-inference/index
- **Model Card**: https://huggingface.co/mistralai/Mixtral-8x7B-Instruct-v0.1
- **LangChain Hugging Face Integration**: https://python.langchain.com/docs/integrations/llms/huggingface
- **Support**: https://huggingface.co/support

## Example .env File

```env
# Hugging Face API Configuration
# You can use either variable name
HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
# OR
# HF_API_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Other API Keys
VA_API_KEY=your_va_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here

# Database Configuration
SQLALCHEMY_DATABASE_URI=your_database_uri_here
SECRET_KEY=your_secret_key_here
```

## Testing Your API Key

You can test your API key using a simple Python script:

```python
import os
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace

load_dotenv()

# Test 1: Check if key is loaded
api_key = os.environ.get("HUGGINGFACE_API_KEY") or os.environ.get("HF_API_TOKEN")
if not api_key:
    print("❌ API Key not found in environment variables")
    exit(1)

print(f"✅ API Key found: {api_key[:10]}...")

# Test 2: Test API connection
try:
    hf_llm = HuggingFaceEndpoint(
        repo_id="mistralai/Mixtral-8x7B-Instruct-v0.1",
        task="text-generation",
        huggingfacehub_api_token=api_key,
        max_new_tokens=50,
        temperature=0.3,
    )
    llm = ChatHuggingFace(llm=hf_llm)
    
    # Simple test prompt
    response = llm.invoke("Say 'Hello, World!' in one sentence.")
    print("✅ API Key is working correctly!")
    print(f"Response: {response.content}")
except Exception as e:
    print(f"❌ Error testing API key: {e}")
    print("\nTroubleshooting:")
    print("1. Verify your token is correct")
    print("2. Check if you've accepted the model terms")
    print("3. Ensure you have internet connectivity")
    print("4. Check Hugging Face service status")
```

## Alternative: Using Hugging Face Inference Endpoints

If you need more control or better performance, you can also use Hugging Face Inference Endpoints:

1. Go to https://huggingface.co/inference-endpoints
2. Create a new endpoint
3. Select the model: `mistralai/Mixtral-8x7B-Instruct-v0.1`
4. Configure your endpoint settings
5. Use the endpoint URL instead of the model ID

This requires a paid plan but provides:
- Better performance
- Dedicated resources
- More predictable latency

## Need Help?

If you encounter any issues:

1. **Check the Documentation**: 
   - https://huggingface.co/docs
   - https://huggingface.co/docs/api-inference

2. **Review Error Messages**: 
   - Check application logs for detailed error messages
   - Hugging Face API errors usually include helpful error codes

3. **Community Support**:
   - Hugging Face Forums: https://discuss.huggingface.co/
   - Stack Overflow: Tag questions with `huggingface`

4. **Contact Support**:
   - For billing/account issues: https://huggingface.co/support
   - For technical issues: Check the model's discussion page

5. **Check Service Status**:
   - Monitor Hugging Face's status page for outages
   - Check their Twitter/X account for updates

---

**Last Updated**: January 2025  
**Model Used**: mistralai/Mixtral-8x7B-Instruct-v0.1  
**Service Provider**: Hugging Face

