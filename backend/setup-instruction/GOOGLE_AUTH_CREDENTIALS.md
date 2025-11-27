# 🌐 Google Cloud Setup Guide for Gmail & Calendar API Integration

This guide walks you through **creating a Google Cloud Project**, enabling the necessary APIs, generating OAuth credentials, and preparing them for use in your application.

---

# ✅ 1. Create a Google Cloud Project

1. Go to **https://console.cloud.google.com/**
2. Sign in with your Google account.
3. Click the **Project Selector** at the top.
4. Click **New Project**.
5. Enter:
   - **Project Name** (e.g., `GenHire-Agent`)
   - **Organization** (optional)
6. Click **Create**.
7. Wait a few seconds until the project is initialized.

---

# ✅ 2. Enable Required Google APIs

You must enable Gmail + Calendar APIs manually.

### 2.1 Enable the Gmail API
1. In the left sidebar, go to **APIs & Services → Library**.
2. Search for **Gmail API**.
3. Click **Enable**.

### 2.2 Enable the Google Calendar API
1. Again, go to **APIs & Services → Library**.
2. Search for **Google Calendar API**.
3. Click **Enable**.

---

# ✅ 3. Configure OAuth Consent Screen

1. Go to **APIs & Services → OAuth consent screen**.
2. Choose **External**.
3. Click **Create**.
4. Fill required fields:
   - App name (e.g., **GenHire AI Agent**)
   - User support email
   - Developer contact email
5. Click **Save and Continue** until finished.

Publish the app 

---

# ✅ 4. Create OAuth 2.0 Credentials

1. Go to **APIs & Services → Credentials**.
2. Click **Create Credentials**.
3. Choose **OAuth Client ID**.
4. Select:
   - **Application Type: Desktop App**
5. Name it: ``GenHire-Desktop-OAuth``
6. Click **Create**.

A file named **`credentials.json`** will download.

---

# 📁 5. Place Credential Files in the Project

Copy **credentials.json** into the folder backend/application/chatagent




