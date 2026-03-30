import os
import base64
from pathlib import Path
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from Core.Security import vault

# JAMES GLOBAL - Modules/Social/Gmail.py
# Modulo de integracao com o Gmail.
# Le, envia e organiza e-mails usando a Google Gmail API.
# Requer o arquivo credentials.json do Google Cloud Console.

# Escopo de permissoes que o James precisa para o Gmail
SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify"
]

class GmailBridge:
    def __init__(self):
        self.service = None
        self.cred_path = vault.get("GOOGLE_API_CRED") or "C:/James/Dev/credentials.json"
        self.token_path = "C:/James/Dev/gmail_token.json"
        print("[GMAIL] Modulo de Gmail inicializado.")

    def _authenticate(self):
        """
        Autentica com o Google via OAuth2.
        Na primeira vez abre o navegador para autorizacao.
        Nas proximas vezes usa o token salvo automaticamente.
        """
        creds = None
        if Path(self.token_path).exists():
            creds = Credentials.from_authorized_user_file(self.token_path, SCOPES)

        # Se nao tem credenciais validas, pede autorizacao
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not Path(self.cred_path).exists():
                    print(f"[GMAIL ERROR] credentials.json nao encontrado em {self.cred_path}")
                    print("[GMAIL] Visite o Google Cloud Console, crie um projeto,")
                    print("[GMAIL] ative a Gmail API e baixe o credentials.json.")
                    return False
                flow = InstalledAppFlow.from_client_secrets_file(self.cred_path, SCOPES)
                creds = flow.run_local_server(port=0)
            # Salva o token para proximas sessoes
            with open(self.token_path, "w") as token:
                token.write(creds.to_json())

        self.service = build("gmail", "v1", credentials=creds)
        print("[GMAIL] Conectado ao Gmail com sucesso.")
        return True

    def send_email(self, to: str, subject: str, body: str) -> bool:
        """
        Envia um e-mail.
        - to: endereco de e-mail do destinatario
        - subject: assunto
        - body: corpo do e-mail (texto ou HTML)
        """
        if not self.service:
            if not self._authenticate():
                return False

        msg = MIMEMultipart()
        msg["To"] = to
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain", "utf-8"))

        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        self.service.users().messages().send(
            userId="me", body={"raw": raw}
        ).execute()
        print(f"[GMAIL] E-mail enviado para {to}: '{subject}'")
        return True

    def get_unread(self, max_results: int = 10) -> list:
        """
        Retorna os e-mails nao lidos.
        Retorna uma lista de dicionarios com: remetente, assunto e preview.
        """
        if not self.service:
            if not self._authenticate():
                return []

        emails = []
        results = self.service.users().messages().list(
            userId="me", labelIds=["UNREAD", "INBOX"], maxResults=max_results
        ).execute()
        messages = results.get("messages", [])

        for msg_ref in messages:
            msg = self.service.users().messages().get(
                userId="me", id=msg_ref["id"], format="metadata",
                metadataHeaders=["From", "Subject"]
            ).execute()
            headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}
            emails.append({
                "from": headers.get("From", ""),
                "subject": headers.get("Subject", ""),
                "snippet": msg.get("snippet", "")
            })
        return emails
