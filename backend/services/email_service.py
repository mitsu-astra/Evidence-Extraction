"""
Email Service for KMIT Authentication
Sends credentials to users after signup
"""

import os
import smtplib
import threading
import traceback
import requests
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from pathlib import Path
from dotenv import load_dotenv

# Load env variables so that EMAIL options are properly loaded
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path, override=True)


def _send_email_background(
    smtp_server: str,
    smtp_port: int,
    timeout_seconds: int,
    sender_email: str,
    sender_password: str,
    to_email: str,
    message: MIMEMultipart
) -> None:
    """
    Send email in background thread with timeout protection.
    Errors are logged but don't block the main thread.
    """
    try:
        print(f"[📧] Background thread: Starting email send to {to_email}")
        print(f"[📧] Connecting to {smtp_server}:{smtp_port} (timeout: {timeout_seconds}s)")
        
        with smtplib.SMTP(smtp_server, smtp_port, timeout=timeout_seconds) as server:
            print(f"[📧] SMTP connection established")
            server.starttls()
            print(f"[📧] STARTTLS successful")
            server.login(sender_email, sender_password)
            print(f"[📧] Authentication successful")
            server.send_message(message)
            print(f"[✓] Email sent successfully to {to_email}")
    except smtplib.SMTPAuthenticationError as e:
        print(f"[!] SMTP Auth Error to {to_email}: {str(e)}")
        print(f"[!] Check SENDER_EMAIL and SENDER_PASSWORD in .env")
    except smtplib.SMTPException as e:
        print(f"[!] SMTP error sending to {to_email}: {str(e)}")
    except TimeoutError as e:
        print(f"[!] Timeout connecting to SMTP {smtp_server}:{smtp_port}: {str(e)}")
    except Exception as e:
        print(f"[!] Error sending email to {to_email}: {type(e).__name__}: {str(e)}")
        print(f"[!] Traceback: {traceback.format_exc()}")


def _send_email_sendgrid(
    to_email: str,
    subject: str,
    html_content: str,
    text_content: str,
    sender_email: str
) -> None:
    """
    Send email via SendGrid API (HTTPS-based, works on Render).
    Errors are logged but don't block the main thread.
    """
    try:
        sendgrid_api_key = os.getenv("SENDGRID_API_KEY", "")
        if not sendgrid_api_key:
            print(f"[!] SendGrid API key not configured")
            return
        
        print(f"[📧] SendGrid: Sending email to {to_email}")
        
        url = "https://api.sendgrid.com/v3/mail/send"
        headers = {
            "Authorization": f"Bearer {sendgrid_api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "personalizations": [
                {
                    "to": [{"email": to_email}],
                    "subject": subject
                }
            ],
            "from": {
                "email": sender_email,
                "name": "Forensic Portal"
            },
            "content": [
                {
                    "type": "text/plain",
                    "value": text_content
                },
                {
                    "type": "text/html",
                    "value": html_content
                }
            ]
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        
        if response.status_code in [200, 201, 202]:
            print(f"[✓] Email sent successfully to {to_email} via SendGrid")
        else:
            print(f"[!] SendGrid error {response.status_code}: {response.text}")
    except requests.exceptions.Timeout:
        print(f"[!] SendGrid timeout sending to {to_email}")
    except Exception as e:
        print(f"[!] SendGrid error sending to {to_email}: {type(e).__name__}: {str(e)}")
        print(f"[!] Traceback: {traceback.format_exc()}")


def send_credentials_email(
    to_email: str,
    uid: str,
    password: str,
    full_name: Optional[str] = None,
    async_mode: bool = True
) -> dict:
    """
    Send UID and password to user's email after signup.
    
    Args:
        to_email: Recipient's email address
        uid: Generated UID
        password: Today's password
        full_name: User's name (optional)
        async_mode: If True, send email in background thread (default). If False, send synchronously.
    
    Returns:
        {"success": bool, "message": str}
    """
    
    # Email configuration from environment variables
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_TIMEOUT_SECONDS = int(os.getenv("SMTP_TIMEOUT_SECONDS", "10"))
    SENDER_EMAIL = os.getenv("SENDER_EMAIL", "")
    SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "")
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
    
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        return {
            "success": False,
            "message": "Email service not configured. Check SENDER_EMAIL and SENDER_PASSWORD in .env"
        }
    
    # Create email content
    greeting = f"Hello {full_name}," if full_name else "Hello,"
    
    subject = "Forensic Portal - Your Account Credentials"
    
    html_content = f"""
    <html>
        <body style="font-family: 'Courier New', monospace; background-color: #0a0a0a; color: #e0e0e0; padding: 20px;">
            <div style="max-width: 600px; margin: 0 auto; background-color: #1a1a1a; border: 1px solid #333; border-radius: 8px; padding: 30px;">
                <h2 style="color: #b7410e; text-align: center; letter-spacing: 2px;">
                    🔐 FORENSIC PORTAL
                </h2>
                
                <p style="font-size: 14px; line-height: 1.6;">
                    {greeting}
                </p>
                
                <p style="font-size: 14px; line-height: 1.6;">
                    Your account has been successfully created! Here are your login credentials:
                </p>
                
                <div style="background-color: #0f0f0f; border: 1px solid #b7410e; border-radius: 4px; padding: 20px; margin: 20px 0;">
                    <p style="margin: 15px 0;">
                        <strong style="color: #fbbf24;">UID:</strong><br>
                        <span style="background-color: #000; padding: 12px 15px; border-radius: 3px; font-size: 18px; color: #22c55e; display: inline-block; margin-top: 8px; border: 2px dashed #22c55e; cursor: pointer; user-select: all;">
                            {uid}
                        </span>
                        <span style="font-size: 11px; color: #888; display: block; margin-top: 5px;">📋 Click to select, then copy</span>
                    </p>
                    
                    <p style="margin: 15px 0;">
                        <strong style="color: #fbbf24;">Email:</strong><br>
                        <span style="color: #60a5fa; font-size: 14px;">{to_email}</span>
                    </p>
                    
                    <p style="margin: 15px 0;">
                        <strong style="color: #fbbf24;">Password:</strong><br>
                        <span style="background-color: #000; padding: 12px 15px; border-radius: 3px; font-size: 18px; color: #22c55e; display: inline-block; margin-top: 8px; border: 2px dashed #22c55e; cursor: pointer; user-select: all;">
                            {password}
                        </span>
                        <span style="font-size: 11px; color: #888; display: block; margin-top: 5px;">📋 Click to select, then copy</span>
                    </p>
                </div>
                
                <div style="background-color: rgba(59, 130, 246, 0.1); border-left: 4px solid #3b82f6; padding: 15px; margin: 20px 0;">
                    <p style="font-size: 12px; margin: 5px 0;">
                        ⚠️ <strong>IMPORTANT:</strong> Your password changes daily for security.
                    </p>
                    <p style="font-size: 12px; margin: 5px 0;">
                        💡 Use your UID to login and retrieve new passwords each day.
                    </p>
                    <p style="font-size: 12px; margin: 5px 0;">
                        🔒 Never share your UID with anyone.
                    </p>
                </div>
                
                <p style="font-size: 14px; line-height: 1.6; text-align: center; margin-top: 30px;">
                    <a href="{FRONTEND_URL}/login" 
                       style="background-color: #b7410e; color: #fff; padding: 12px 30px; text-decoration: none; border-radius: 4px; display: inline-block; font-weight: bold; letter-spacing: 1px;">
                        LOGIN NOW →
                    </a>
                </p>
                
                <hr style="border: none; border-top: 1px solid #333; margin: 30px 0;">
                
                <p style="font-size: 11px; color: #666; text-align: center;">
                    Forensic Analysis Portal v2.1<br>
                    This is an automated message. Do not reply to this email.
                </p>
            </div>
        </body>
    </html>
    """
    
    text_content = f"""
    FORENSIC PORTAL - Your Account Credentials
    ================================================
    
    {greeting}
    
    Your account has been successfully created!
    
    LOGIN CREDENTIALS:
    ------------------
    UID: {uid}
    (Select and copy this)
    
    Email: {to_email}
    
    Password: {password}
    (Select and copy this)
    
    IMPORTANT NOTES:
    ----------------
    ⚠️ Your password changes daily for security.
    💡 Use your UID to login and retrieve new passwords each day.
    🔒 Never share your UID with anyone.
    
    Login at: {FRONTEND_URL}/login
    
    ---
    Forensic Analysis Portal v2.1
    This is an automated message. Do not reply.
    """
    
    try:
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = f"Forensic Portal <{SENDER_EMAIL}>"
        message["To"] = to_email
        
        # Attach both text and HTML versions
        part1 = MIMEText(text_content, "plain")
        part2 = MIMEText(html_content, "html")
        message.attach(part1)
        message.attach(part2)
        
        # Send email
        if async_mode:
            # Try SendGrid first (HTTPS-based, works on Render)
            sendgrid_api_key = os.getenv("SENDGRID_API_KEY", "")
            
            if sendgrid_api_key:
                # Use SendGrid API
                email_thread = threading.Thread(
                    target=_send_email_sendgrid,
                    args=(to_email, subject, html_content, text_content, SENDER_EMAIL),
                    daemon=True,
                    name=f"email-sendgrid-{to_email}"
                )
                email_thread.start()
                print(f"[📧] SendGrid thread started: {email_thread.name}")
            else:
                # Fall back to SMTP
                email_thread = threading.Thread(
                    target=_send_email_background,
                    args=(SMTP_SERVER, SMTP_PORT, SMTP_TIMEOUT_SECONDS, SENDER_EMAIL, SENDER_PASSWORD, to_email, message),
                    daemon=True,
                    name=f"email-smtp-{to_email}"
                )
                email_thread.start()
                print(f"[📧] SMTP thread started: {email_thread.name}")
            
            return {
                "success": True,
                "message": f"Credentials queued for delivery to {to_email}"
            }
        else:
            # Send synchronously (original behavior)
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=SMTP_TIMEOUT_SECONDS) as server:
                server.starttls()
                server.login(SENDER_EMAIL, SENDER_PASSWORD)
                server.send_message(message)
            return {
                "success": True,
                "message": f"Credentials sent to {to_email}"
            }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"Failed to queue email: {str(e)}"
        }


# Test function (for development only)
if __name__ == "__main__":
    result = send_credentials_email(
        to_email="test@kmit.edu.in",
        uid="KMIT123456",
        password="AB12cd34@",
        full_name="Test User"
    )
    print(result)
