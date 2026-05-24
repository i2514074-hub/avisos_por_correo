"""Run this script to generate token.pickle for Gmail API access."""
import pickle
import os

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.pickle"


def main():
    creds = None

    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "rb") as f:
            creds = pickle.load(f)

    if creds and creds.valid:
        print("token.pickle ya existe y es valido. No necesita regenerarse.")
        return

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        print("token.pickle refrescado correctamente.")
    else:
        flow = InstalledAppFlow.from_client_secrets_file(
            CREDENTIALS_FILE,
            SCOPES,
        )
        creds = flow.run_local_server(
            port=0,
            access_type="offline",
            prompt="consent",
        )
        print("token.pickle generado correctamente.")

    with open(TOKEN_FILE, "wb") as f:
        pickle.dump(creds, f)

    print(f"Scope: {creds.scopes}")
    print(f"Tiene refresh_token: {bool(creds.refresh_token)}")
    print("Listo! Ya puedes usar el sistema de recordatorios.")


if __name__ == "__main__":
    main()
