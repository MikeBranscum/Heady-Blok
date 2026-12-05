# PROTO - Heady Blok

Custom handmade wood banger & slurper display order request form built with Streamlit. Every submission sends an email notification (including any attached reference photo) and logs a structured row to Google Sheets.

## Included Files

- `app.py` — Streamlit form with Gmail SMTP email alerts and Google Sheets sync
- `requirements.txt` — Python dependencies (`streamlit`, `gspread`, `google-auth`)
- `.gitignore` — Keeps `.streamlit/secrets.toml` and local cache files out of GitHub
- `.streamlit/config.toml` — Dark woodworking UI theme
- `.streamlit/secrets.toml.example` — Template for Streamlit Cloud Secrets

## Quick Setup Guide

### 1. Gmail App Password
1. Go to [Google Account Security](https://myaccount.google.com/security) and ensure **2-Step Verification** is enabled.
2. Search for **App passwords** and create one named `Heady Blok Streamlit`.
3. Copy the 16-character app password for your `[email]` secrets block.

### 2. Google Sheets & Service Account
1. Create a blank Google Sheet named `Heady Blok Orders` and copy its URL.
2. In [Google Cloud Console](https://console.cloud.google.com/), create a project and enable **Google Sheets API** and **Google Drive API**.
3. Go to **APIs & Services -> Credentials -> Create Credentials -> Service Account**, create `heady-blok-bot`, open its **Keys** tab, and download a **JSON** key.
4. Open your `Heady Blok Orders` Google Sheet, click **Share**, add the `client_email` from the JSON file as **Editor**, and save.

### 3. Deploy on GitHub & Streamlit Community Cloud
1. Unzip this archive and push all files to a new GitHub repository (do not upload a populated `secrets.toml`).
2. Go to [share.streamlit.io](https://share.streamlit.io/), click **Create app**, select your repository, branch `main`, and main file `app.py`.
3. Open **App Settings -> Secrets**, paste the contents of `.streamlit/secrets.toml.example` filled in with your real credentials, and click **Save**.
4. Deploy and submit a test order to verify both your inbox and Google Sheet update automatically.
