# -*- coding: utf-8 -*-
"""
Created on Sat Nov  8 13:29:06 2025

@author: adam
"""
from fastapi import FastAPI
from gmail_auth import gmail_authenticate, list_unread_messages
import json

app = FastAPI()

@app.get("/unread")
def get_unread():
    import os
    print("Starting unread check...", flush=True)

    service = gmail_authenticate()
    messages = []
    results = service.users().messages().list(
        userId="me", labelIds=["INBOX"], q="is:unread", maxResults=5
    ).execute()

    for msg in results.get("messages", []):
        txt = service.users().messages().get(userId="me", id=msg["id"]).execute()
        headers = txt["payload"]["headers"]
        subject = next((h["value"] for h in headers if h["name"] == "Subject"), "(No Subject)")
        sender = next((h["value"] for h in headers if h["name"] == "From"), "(Unknown Sender)")
        snippet = txt.get("snippet", "")[:120]
        messages.append({"from": sender, "subject": subject, "snippet": snippet})

    path = os.path.abspath("latest_emails.json")
    print(f"Saving JSON to: {path}", flush=True)

    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"messages": messages}, f, ensure_ascii=False, indent=2)
        print("✅ File written successfully.", flush=True)
    except Exception as e:
        print("❌ Error writing file:", e, flush=True)

    return {"messages": messages}
