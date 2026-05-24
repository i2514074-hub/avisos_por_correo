import base64
import os
import pickle

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.pickle"


def get_gmail_service():
    creds = None
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "rb") as f:
            creds = pickle.load(f)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(
                port=0,
                access_type="offline",
                prompt="consent",
            )
        with open(TOKEN_FILE, "wb") as f:
            pickle.dump(creds, f)
    return build("gmail", "v1", credentials=creds)


def send_reminder_email(service, appointment):
    nombre = appointment["nombre"]
    apellidos = appointment["apellidos"]
    dia = appointment["citas_dia"]
    hora = appointment["citas_hora"]
    to = appointment["correo"]

    subject = f"Recordatorio de cita - {nombre} {apellidos}"
    body_html = f"""\
<html>
<body style="font-family: Arial, sans-serif; padding: 20px;">
    <h2>Recordatorio de cita</h2>
    <p>Hola <strong>{nombre} {apellidos}</strong>,</p>
    <p>Te recordamos que tienes una cita programada:</p>
    <table style="margin: 16px 0; border-collapse: collapse;">
        <tr><td style="padding: 8px 12px; font-weight: bold;">Fecha:</td><td style="padding: 8px 12px;">{dia}</td></tr>
        <tr><td style="padding: 8px 12px; font-weight: bold;">Hora:</td><td style="padding: 8px 12px;">{hora}</td></tr>
    </table>
    <p>Por favor, llega puntual. Si no puedes asistir, avísanos con anticipación.</p>
    <p>¡Saludos!</p>
</body>
</html>"""

    message_text = (
        f"From: me\r\n"
        f"To: {to}\r\n"
        f"Subject: {subject}\r\n"
        f"MIME-Version: 1.0\r\n"
        f"Content-Type: text/html; charset=utf-8\r\n\r\n"
        f"{body_html}"
    )

    service.users().messages().send(
        userId="me",
        body={"raw": base64.urlsafe_b64encode(message_text.encode("utf-8")).decode("utf-8")},
    ).execute()
