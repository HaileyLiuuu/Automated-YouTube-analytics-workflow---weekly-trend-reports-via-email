#!/usr/bin/env python3
"""
Send Gmail Tool

Purpose: Send PPTX presentation via Gmail with OAuth2 authentication.
API Calls: Gmail users.messages.send
Inputs: Recipient email, subject, body, PPTX file path
Outputs: Email sent confirmation

Usage:
    python send_gmail.py --to user@example.com --subject "Weekly Report" --body "See attached" --attachment report.pptx
"""

import os
import argparse
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Load environment variables
load_dotenv()

# Gmail API scope for sending emails
SCOPES = ['https://www.googleapis.com/auth/gmail.send']


def get_gmail_credentials():
    """
    Get Gmail API credentials using OAuth2.

    Returns:
        Credentials: Google OAuth2 credentials
    """
    creds = None

    # Check if token.json exists
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)

    # If credentials are invalid or don't exist, authenticate
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing expired token...")
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Token refresh failed: {e}")
                print("Re-authenticating...")
                creds = None

        if not creds:
            # Check if credentials.json exists
            if not os.path.exists('credentials.json'):
                raise FileNotFoundError(
                    "credentials.json not found. Please download it from Google Cloud Console:\n"
                    "  1. Go to https://console.cloud.google.com/\n"
                    "  2. Enable Gmail API\n"
                    "  3. Create OAuth 2.0 credentials (Desktop app)\n"
                    "  4. Download as 'credentials.json' in project root"
                )

            print("Starting OAuth flow...")
            print("Your browser will open for authentication.")
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)

        # Save credentials for next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
        print("Credentials saved to token.json")

    return creds


def create_message_with_attachment(to, subject, body_text, attachment_path):
    """
    Create email message with attachment.

    Args:
        to (str): Recipient email
        subject (str): Email subject
        body_text (str): Email body
        attachment_path (str): Path to attachment file

    Returns:
        dict: Encoded message ready for Gmail API
    """
    # Validate attachment exists
    if not os.path.exists(attachment_path):
        raise FileNotFoundError(f"Attachment not found: {attachment_path}")

    # Check file size (Gmail limit is 25MB for attachments)
    file_size = os.path.getsize(attachment_path) / (1024 * 1024)  # Convert to MB
    if file_size > 25:
        raise ValueError(
            f"Attachment too large: {file_size:.2f}MB (max 25MB). "
            "Consider reducing chart quality or using Google Drive link instead."
        )

    print(f"Attachment size: {file_size:.2f}MB")

    # Create MIME message
    message = MIMEMultipart()
    message['To'] = to
    message['Subject'] = subject

    # Add body
    body = MIMEText(body_text, 'html')
    message.attach(body)

    # Add attachment
    filename = os.path.basename(attachment_path)
    print(f"Attaching file: {filename}")

    with open(attachment_path, 'rb') as f:
        attachment = MIMEBase('application', 'octet-stream')
        attachment.set_payload(f.read())

    encoders.encode_base64(attachment)
    attachment.add_header('Content-Disposition', f'attachment; filename="{filename}"')
    message.attach(attachment)

    # Encode message
    raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')

    return {'raw': raw_message}


def send_email(to, subject, body, attachment_path):
    """
    Send email via Gmail API.

    Args:
        to (str): Recipient email
        subject (str): Email subject
        body (str): Email body
        attachment_path (str): Path to attachment

    Returns:
        str: Message ID if successful
    """
    print(f"Sending email to {to}")

    try:
        # Get credentials
        creds = get_gmail_credentials()

        # Build Gmail API service
        service = build('gmail', 'v1', credentials=creds)

        # Create message with attachment
        message = create_message_with_attachment(to, subject, body, attachment_path)

        # Send message
        result = service.users().messages().send(userId='me', body=message).execute()

        message_id = result.get('id')
        print(f"Email sent successfully! Message ID: {message_id}")

        return message_id

    except HttpError as e:
        error_details = e.content.decode('utf-8') if e.content else str(e)
        raise Exception(f"Gmail API error: {error_details}")

    except Exception as e:
        raise Exception(f"Error sending email: {str(e)}")


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Send email with attachment via Gmail'
    )
    parser.add_argument(
        '--to',
        help='Recipient email address (uses DEFAULT_RECIPIENT_EMAIL from .env if not specified)'
    )
    parser.add_argument(
        '--subject',
        default='YouTube Analytics Report',
        help='Email subject line'
    )
    parser.add_argument(
        '--body',
        default='Please find attached your weekly YouTube analytics report.',
        help='Email body text'
    )
    parser.add_argument(
        '--attachment',
        default='.tmp/youtube_analytics_report.pptx',
        help='Path to attachment file'
    )

    args = parser.parse_args()

    # Use default recipient from .env if not specified
    recipient = args.to or os.getenv('DEFAULT_RECIPIENT_EMAIL')

    if not recipient:
        print("Error: No recipient specified and DEFAULT_RECIPIENT_EMAIL not set in .env")
        print("Usage: python send_gmail.py --to user@example.com")
        exit(1)

    # Create HTML body with styling
    html_body = f"""
    <html>
      <body style="font-family: Arial, sans-serif; color: #333;">
        <h2 style="color: #1f4e79;">YouTube Analytics Report</h2>
        <p>{args.body}</p>
        <p>This report includes:</p>
        <ul>
          <li>Top performing videos in the AI/automation niche</li>
          <li>Trending topics and keywords</li>
          <li>Engagement analysis</li>
          <li>Publishing patterns</li>
          <li>Actionable recommendations</li>
        </ul>
        <p style="color: #666; font-size: 12px; margin-top: 30px;">
          Generated automatically by YouTube Analytics Automation
        </p>
      </body>
    </html>
    """

    try:
        # Send email
        message_id = send_email(
            to=recipient,
            subject=args.subject,
            body=html_body,
            attachment_path=args.attachment
        )

        print("\n✓ Email sent successfully")
        print(f"  To: {recipient}")
        print(f"  Subject: {args.subject}")
        print(f"  Attachment: {os.path.basename(args.attachment)}")
        print(f"  Message ID: {message_id}")

    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        exit(1)


if __name__ == '__main__':
    main()
