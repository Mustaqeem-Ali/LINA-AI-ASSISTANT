# tools/email_tool.py - Contains all tools for the interactive email composition flow.

import os
import json
import base64
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import queue
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

from config import CONTACTS
from core.shared import file_request_queue, file_response_queue

# --- Email State Management ---
DRAFT_FILE = "draft.json"
SCOPES = ["https://www.googleapis.com/auth/gmail.send"]

def get_gmail_service():
    """Authenticates with Google and returns a Gmail service object."""
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)

def start_email_flow(recipient_name: str):
    """
    Starts the email composition process by creating a draft for a known contact.
    :param recipient_name: The name of the contact from the contacts list.
    """
    recipient_name_lower = recipient_name.lower()
    if recipient_name_lower not in CONTACTS:
        return f"I'm sorry, I don't have a contact named {recipient_name}."
    
    draft = {
        "to_name": recipient_name,
        "to_email": CONTACTS[recipient_name_lower],
        "subject": "",
        "body": "",
        "attachments": []
    }
    with open(DRAFT_FILE, 'w') as f:
        json.dump(draft, f)
    
    return f"Okay, starting an email to {recipient_name}. What should the subject be?"

def add_subject_to_draft(subject: str):
    """Adds or updates the subject of the current email draft."""
    if not os.path.exists(DRAFT_FILE):
        return "You need to start an email first."
    with open(DRAFT_FILE, 'r+') as f:
        draft = json.load(f)
        draft['subject'] = subject
        f.seek(0)
        json.dump(draft, f)
        f.truncate()
    return "Subject added. Now, what should the body of the email say?"

def add_body_to_draft(body: str):
    """Adds or updates the body of the current email draft."""
    if not os.path.exists(DRAFT_FILE):
        return "You need to start an email first."
    with open(DRAFT_FILE, 'r+') as f:
        draft = json.load(f)
        draft['body'] = body
        f.seek(0)
        json.dump(draft, f)
        f.truncate()
    return "Content added to the body. Would you like to add an attachment, review the draft, or send it?"

def add_attachment_to_draft():
    """Initiates the process to add file attachments to the draft via a file dialog."""
    if not os.path.exists(DRAFT_FILE):
        return "You need to start an email first."
    
    file_request_queue.put('open_dialog')
    print("Waiting for file selection from main thread...")
    
    try:
        file_paths = file_response_queue.get(timeout=300) # 5 minute timeout
        if not file_paths:
            return "No files were selected."

        with open(DRAFT_FILE, 'r+') as f:
            draft = json.load(f)
            total_size = sum(os.path.getsize(p) for p in draft.get("attachments", [])) + sum(os.path.getsize(p) for p in file_paths)
            
            if total_size > 25 * 1024 * 1024: # 25MB limit
                return "The total size of attachments exceeds the 25MB limit. Please add fewer or smaller files."
                
            draft.setdefault("attachments", []).extend(file_paths)
            f.seek(0)
            json.dump(draft, f)
            f.truncate()
        
        return f"{len(file_paths)} file(s) attached. You can now review the draft or send it."
    except queue.Empty:
        return "File selection timed out."
    except Exception as e:
        return f"An error occurred while adding attachments: {e}"

def review_draft():
    """
    Reads the current draft (recipient, subject, body, and attachments) back to the user.
    """
    if not os.path.exists(DRAFT_FILE):
        return "There is no email draft to review. Please start an email first."
    
    with open(DRAFT_FILE, 'r') as f:
        draft = json.load(f)
        
    review = f"Okay, here is the current draft. "
    review += f"The email is addressed to {draft['to_name']}. "
    review += f"The subject is: {draft['subject']}. "
    review += f"The body says: {draft['body']}. "
    
    if draft.get('attachments'):
        review += f"There are {len(draft['attachments'])} attachments. "
    else:
        review += "There are no attachments. "
        
    review += "Are you ready to send it?"
    return review

def discard_draft():
    """
    Discards the current email draft and deletes the draft file.
    """
    if os.path.exists(DRAFT_FILE):
        os.remove(DRAFT_FILE)
        return "Draft discarded. Let me know if you need anything else."
    return "There was no draft to discard."

def send_final_draft():
    """Sends the composed email draft and cleans up the draft file."""
    if not os.path.exists(DRAFT_FILE):
        return "There is no email draft to send."

    with open(DRAFT_FILE, 'r') as f:
        draft = json.load(f)

    try:
        service = get_gmail_service()
        message = MIMEMultipart()
        message["to"] = draft["to_email"]
        message["subject"] = draft["subject"]
        message.attach(MIMEText(draft["body"], "plain"))
        
        for file_path in draft.get("attachments", []):
            if os.path.exists(file_path):
                part = MIMEBase("application", "octet-stream")
                with open(file_path, "rb") as attachment:
                    part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header("Content-Disposition", f"attachment; filename={os.path.basename(file_path)}")
                message.attach(part)

        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
        service.users().messages().send(userId="me", body={"raw": raw_message}).execute()
        
        os.remove(DRAFT_FILE)
        return f"The email to {draft['to_name']} has been sent successfully."
    except Exception as e:
        return f"I encountered an error while trying to send the email: {e}"

