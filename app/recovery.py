"""Single-use reset links; optional SMTP delivery, with local admin assistance."""
import logging
import os
import secrets
import smtplib
import ssl
import time
from email.message import EmailMessage
from urllib.parse import urlencode, urlsplit

from .security import token_hash
from .mail_settings import smtp_settings

RESET_SECONDS = 1800


def mail_enabled():
    return smtp_settings() is not None


def issue_reset(c, user_id):
    raw = secrets.token_urlsafe(32)
    now = int(time.time())
    c.execute('DELETE FROM password_resets WHERE expires<=? OR user_id=?', (now, user_id))
    c.execute('INSERT INTO password_resets VALUES(?,?,?)', (token_hash(raw), user_id, now + RESET_SECONDS))
    return raw


def reset_url(raw):
    # Never use the untrusted request Host header to build emailed links.
    base = os.getenv('TILALEM_BASE_URL', 'http://127.0.0.1:8000').rstrip('/')
    parsed = urlsplit(base)
    if parsed.scheme not in ('https', 'http') or not parsed.netloc or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError('TILALEM_BASE_URL must be an HTTP(S) site address')
    return base + '/reset-password?' + urlencode({'token': raw})


def deliver_reset(email, raw, user_id):
    """Background delivery. Errors and secrets are never exposed to visitors."""
    try:
        settings = smtp_settings()
        if settings is None:
            return False
        message = EmailMessage()
        message['Subject'] = 'TilÁlem — құпиясөзді қалпына келтіру'
        message['From'] = settings['sender']
        message['To'] = email
        message.set_content(
            'Жаңа құпиясөз қою үшін мына сілтемені ашыңыз:\n\n'
            + reset_url(raw)
            + '\n\nСілтеме 30 минут жарамды және бір рет қолданылады.\n'
              'Сұрауды өзіңіз жібермесеңіз, бұл хатты елемеңіз.\n'
        )
        use_ssl = settings['ssl']
        client = smtplib.SMTP_SSL if use_ssl else smtplib.SMTP
        options = {'timeout': 10}
        if use_ssl:
            options['context'] = ssl.create_default_context()
        with client(settings['host'], settings['port'], **options) as smtp:
            if not use_ssl:
                smtp.starttls(context=ssl.create_default_context())
            if settings['username']:
                smtp.login(settings['username'], settings['password'])
            smtp.send_message(message)
        return True
    except (OSError, ValueError, KeyError, smtplib.SMTPException):
        # Keep the request available for an administrator when delivery fails.
        logging.getLogger(__name__).warning('Password recovery email delivery failed; admin assistance remains available.')
        return False
