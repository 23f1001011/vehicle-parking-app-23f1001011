import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import requests
import logging

logger = logging.getLogger(__name__)

# Configure these SMTP settings accordingly
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
SMTP_USERNAME = 'your-email@gmail.com'
SMTP_PASSWORD = 'your-email-password'
FROM_EMAIL = SMTP_USERNAME

from flask import current_app


def _get_smtp_config():
    # prefer values from Flask config (when called inside an app context)
    cfg = {}
    try:
        cfg['server'] = current_app.config.get('SMTP_SERVER', SMTP_SERVER)
        cfg['port'] = current_app.config.get('SMTP_PORT', SMTP_PORT)
        cfg['username'] = current_app.config.get('SMTP_USERNAME', SMTP_USERNAME)
        cfg['password'] = current_app.config.get('SMTP_PASSWORD', SMTP_PASSWORD)
        cfg['from_email'] = current_app.config.get('FROM_EMAIL', cfg['username'])
    except Exception:
        cfg = {'server': SMTP_SERVER, 'port': SMTP_PORT, 'username': SMTP_USERNAME, 'password': SMTP_PASSWORD, 'from_email': FROM_EMAIL}
    return cfg


def send_email(to_email, subject, message, html=False, attachment=None, attachment_filename=None):
    try:
        msg = MIMEMultipart()
        msg['From'] = FROM_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject

        if html:
            msg.attach(MIMEText(message, 'html'))
        else:
            msg.attach(MIMEText(message, 'plain'))

        if attachment and attachment_filename:
            part = MIMEBase('application', "octet-stream")
            part.set_payload(attachment)
            encoders.encode_base64(part)
            part.add_header('Content-Disposition', f'attachment; filename="{attachment_filename}"')
            msg.attach(part)

        smtp_cfg = _get_smtp_config()
        server = smtplib.SMTP(smtp_cfg['server'], smtp_cfg['port'])
        server.starttls()
        server.login(smtp_cfg['username'], smtp_cfg['password'])
        server.send_message(msg)
        server.quit()
        logger.info(f"Email sent to {to_email}")
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {str(e)}")

def send_google_chat_webhook(webhook_url, message):
    try:
        headers = {'Content-Type': 'application/json; charset=UTF-8'}
        data = {
            'text': message
        }
        response = requests.post(webhook_url, json=data, headers=headers)
        if response.status_code != 200:
            logger.error(f"Failed to send Google Chat webhook: {response.text}")
        else:
            logger.info("Google Chat webhook sent successfully.")
    except Exception as e:
        logger.error(f"Exception in sending Google Chat webhook: {str(e)}")

def send_sms(phone_number, message):
    # Placeholder function - integrate with SMS API like Twilio
    logger.info(f"Sending SMS to {phone_number}: {message}")
    # Implement real SMS sending logic here
