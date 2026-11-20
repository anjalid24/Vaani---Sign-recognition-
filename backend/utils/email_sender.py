"""Optional mail transport. Tests mock this module; no emails are sent by tests."""
import os
import smtplib
import ssl
from html import escape
from email.message import EmailMessage


def _send(recipient, subject, text, html):
    sender, password = os.getenv('SENDER_EMAIL'), os.getenv('SENDER_PASSWORD')
    if not sender or not password:
        return False
    message = EmailMessage()
    message['Subject'], message['From'], message['To'] = subject, sender, recipient
    message.set_content(text)
    message.add_alternative(html, subtype='html')
    try:
        with smtplib.SMTP(os.getenv('SMTP_SERVER', 'smtp.gmail.com'), int(os.getenv('SMTP_PORT', '587')), timeout=15) as server:
            server.starttls(context=ssl.create_default_context())
            server.login(sender, password)
            server.send_message(message)
        return True
    except (OSError, smtplib.SMTPException):
        # Never log credentials, addresses or message bodies.
        return False


def send_approval_email(recipient_email, org_name, temp_password):
    text = f'Hello {org_name},\nYour VAANI partnership request was approved.\nAccount: {recipient_email}\nInitial password: {temp_password}\nContact your deployment operator for the login address and account support.\n'
    html = f'<h1>VAANI request approved</h1><p>Hello {escape(org_name)},</p><p>Account: {escape(recipient_email)}</p><p>Initial password: <code>{escape(temp_password)}</code></p><p>Contact your deployment operator for the login address and account support.</p>'
    return _send(recipient_email, 'VAANI partnership request approved', text, html)


def send_rejection_email(recipient_email, org_name, reason=''):
    text = f'Hello {org_name},\nYour VAANI partnership request was not approved.\n{reason}'
    html = f'<h1>VAANI request update</h1><p>Hello {escape(org_name)},</p><p>Your request was not approved.</p><p>{escape(reason)}</p>'
    return _send(recipient_email, 'VAANI partnership request update', text, html)
