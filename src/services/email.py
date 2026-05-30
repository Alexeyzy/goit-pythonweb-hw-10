from src.conf.config import settings
from src.services.auth import create_email_token


def send_verification_email(email: str) -> None:
    token = create_email_token(email)
    verification_url = f"{settings.base_url}/api/auth/confirmed_email/{token}"

    # For homework/testing we output the link to console.
    # In a real project, this place should send email through SMTP.
    print(f"Verification email for {email}: {verification_url}")
