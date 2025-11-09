# -*- coding: utf-8 -*-
"""
Created on Sat Nov  8 10:57:17 2025

@author: adam
"""
# ---- Gmail Authentication Script ----
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
import pickle
import os

# Permission scope (modify allows read/send)
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

def gmail_authenticate():
    """Authenticate to Gmail and return the service object."""
    creds = None
    if os.path.exists("token.pkl"):
        with open("token.pkl", "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
            with open("token.pkl", "wb") as token:
                pickle.dump(creds, token)

    service = build("gmail", "v1", credentials=creds)
    return service


if __name__ == "__main__":
    service = gmail_authenticate()
    print("✅ Authenticated and ready to use Gmail API!")




# ---- Gmail Inbox Reader ----
def list_unread_messages(service, max_results=5):
    """List a few unread messages from your Gmail inbox."""
    # Get unread messages from Inbox
    results = service.users().messages().list(
        userId="me",
        labelIds=["INBOX"],
        q="is:unread",
        maxResults=max_results
    ).execute()

    messages = results.get("messages", [])

    if not messages:
        print("📭 No unread messages found.")
        return

    print(f"📨 Showing up to {len(messages)} unread emails:\n")

    for msg in messages:
        # Retrieve each message
        txt = service.users().messages().get(userId="me", id=msg["id"]).execute()

        headers = txt["payload"]["headers"]
        subject = next((h["value"] for h in headers if h["name"] == "Subject"), "(No Subject)")
        sender = next((h["value"] for h in headers if h["name"] == "From"), "(Unknown Sender)")
        snippet = txt.get("snippet", "")[:120]

        print(f"🧾 From: {sender}")
        print(f"   Subject: {subject}")
        print(f"   Snippet: {snippet}\n")

# ---- Run the reader ----
if __name__ == "__main__":
    service = gmail_authenticate()
    list_unread_messages(service, max_results=5)

