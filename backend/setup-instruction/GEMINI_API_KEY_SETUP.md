# GEMINI Face API Key Setup Guide

This guide will help you obtain and configure a Google GEMINI API key for using their language models in this project.


## Prerequisites

- A valid gmail address
- Access to the internet
- A web browser


## Step-by-Step Guide

### Step 1: Visit Google Ai Studio Website

1. Open your web browser and navigate to: **https://aistudio.google.com/**
2. Make sure you are logged in with a valid gmail address on your browser.

### Step 2: Create Api Key

1. Click on **"Get Api Key"** button (usually located in bottom left corner)
3. Click on **Create Api Key** button (usually located in top right corner)
3. Name the api key like **GENHIRE DEMO** and Choose an project dropdonw and click on Create Project.
4. Name the project as **GENHIRE DEMO** and then Click Create Key. 
5. Copy the Generated Api Key. 

### Step 3: Configure in The Project

1. Navigate to your project's `backend` directory
2. Open or create a `.env` file in the `backend` directory
3. Add one of the following line:
   ```env
   GOOGLE_API_KEY=your_token_here
   ```   
   Replace `your_token_here` with the actual token you copied.



