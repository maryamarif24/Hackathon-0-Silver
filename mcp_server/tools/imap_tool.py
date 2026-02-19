import imaplib
import email
from typing import Dict, Any


class IMAPTool:
    def __init__(self, config: Dict[str, Any]):
        self.email = config.get("username")
        self.password = config.get("password")
        self.host = config.get("host", "imap.gmail.com")
        self.port = config.get("port", 993)

    def get_description(self) -> str:
        return "Read unread emails from inbox"

    def get_input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {},
            "required": []
        }

    def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        try:
            imap = imaplib.IMAP4_SSL(self.host, self.port)
            imap.login(self.email, self.password)

            imap.select("inbox")
            status, messages = imap.search(None, "UNSEEN")

            emails = []

            for num in messages[0].split():
                status, data = imap.fetch(num, "(RFC822)")
                msg = email.message_from_bytes(data[0][1])

                emails.append({
                    "from": msg["from"],
                    "subject": msg["subject"]
                })

            imap.logout()

            return {
                "unread_count": len(emails),
                "emails": emails
            }

        except Exception as e:
            raise Exception(f"IMAP error: {str(e)}")
