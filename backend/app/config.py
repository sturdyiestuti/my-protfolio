import os
from dataclasses import dataclass, field


def _read_allowed_origins() -> list[str]:
    configured_origins = os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:4321,http://127.0.0.1:4321",
    )
    return [origin.strip().rstrip("/") for origin in configured_origins.split(",") if origin.strip()]


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "Stuti Khatiwada Portfolio API")
    api_version: str = os.getenv("API_VERSION", "1.0.0")
    allowed_origins: list[str] = field(default_factory=_read_allowed_origins)
    max_request_body_bytes: int = int(os.getenv("MAX_REQUEST_BODY_BYTES", "16384"))
    smtp_host: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    email_address: str = os.getenv("EMAIL_ADDRESS", "")
    email_app_password: str = os.getenv("EMAIL_APP_PASSWORD", "")
    contact_to_email: str = os.getenv("CONTACT_TO_EMAIL", "")


settings = Settings()
