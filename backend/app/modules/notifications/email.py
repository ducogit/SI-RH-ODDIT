
import smtplib
from email.message import EmailMessage

from app.config.settings import settings


def envoyer_email(destinataire: str, sujet: str, contenu: str):
    if not settings.SMTP_HOST or not settings.EMAIL_FROM:
        return False

    message = EmailMessage()
    message["Subject"] = sujet
    message["From"] = settings.EMAIL_FROM
    message["To"] = destinataire
    message.set_content(contenu)

    try:
        with smtplib.SMTP(
            settings.SMTP_HOST,
            settings.SMTP_PORT,
            timeout=20
        ) as serveur:

            serveur.ehlo()

            if settings.SMTP_TLS:
                serveur.starttls()
                serveur.ehlo()

            if settings.SMTP_USER and settings.SMTP_PASSWORD:
                serveur.login(
                    settings.SMTP_USER,
                    settings.SMTP_PASSWORD
                )

            serveur.send_message(message)

        return True

    except Exception as erreur:
        print(f"Erreur envoi email : {erreur}")
        return False
