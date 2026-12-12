import logging
import smtplib
from email.message import EmailMessage

from app.config import settings
from app.schemas.contact import ContactSubmission, ContactSubmissionResult

logger = logging.getLogger(__name__)


class ContactDeliveryError(Exception):
    pass


def _safe_response_code(response: object) -> int | None:
    """Extract only a numeric SMTP response code. Never returns response text."""
    code = None
    if isinstance(response, tuple) and response:
        code = response[0]
    elif isinstance(response, int):
        code = response
    return code if type(code) is int else None


def accept_contact_submission(
    submission: ContactSubmission,
) -> ContactSubmissionResult:
    if submission.website:
        return ContactSubmissionResult(
            accepted=False,
            message="Submission ignored by the spam filter. It was not emailed or stored.",
        )

    configuration = (
        ("SMTP_HOST", settings.smtp_host),
        ("SMTP_PORT", settings.smtp_port),
        ("EMAIL_ADDRESS", settings.email_address),
        ("EMAIL_APP_PASSWORD", settings.email_app_password),
        ("CONTACT_TO_EMAIL", settings.contact_to_email),
    )
    missing_variables = [name for name, value in configuration if not value]
    if missing_variables:
        logger.error(
            "Contact email delivery failed stage=%s exception_class=%s "
            "missing_variables=%s",
            "configuration",
            ContactDeliveryError.__name__,
            ",".join(missing_variables),
        )
        raise ContactDeliveryError

    email = EmailMessage()
    email["From"] = settings.email_address
    email["To"] = settings.contact_to_email
    email["Subject"] = submission.subject.replace("\r", " ").replace("\n", " ")
    email["Reply-To"] = str(submission.email)
    email.set_content(
        f"Name: {submission.name}\n"
        f"Email: {submission.email}\n\n"
        f"{submission.message}"
    )

    stage = "smtp_connection"
    post_tls_ehlo_code: int | None = None
    post_tls_noop_code: int | None = None
    try:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as smtp:
            stage = "starttls"
            smtp.starttls()

            # Re-identify after STARTTLS and confirm the connection is usable
            # before attempting authentication. Log only numeric response codes.
            stage = "post_tls_ehlo"
            ehlo_response = smtp.ehlo()
            post_tls_ehlo_code = _safe_response_code(ehlo_response)
            logger.info("Contact SMTP post-TLS EHLO response_code=%s", post_tls_ehlo_code)

            stage = "post_tls_noop"
            noop_response = smtp.noop()
            post_tls_noop_code = _safe_response_code(noop_response)
            logger.info("Contact SMTP post-TLS NOOP response_code=%s", post_tls_noop_code)

            stage = "authentication"
            smtp.login(settings.email_address, settings.email_app_password)
            stage = "sending"
            smtp.send_message(email)
    except (OSError, smtplib.SMTPException) as error:
        smtp_code = getattr(error, "smtp_code", None)
        if type(smtp_code) is not int:
            smtp_code = None

        os_error_number = getattr(error, "errno", None)
        if type(os_error_number) is not int:
            os_error_number = None

        logger.error(
            "Contact email delivery failed stage=%s exception_class=%s "
            "smtp_code=%s os_error_number=%s post_tls_ehlo_code=%s "
            "post_tls_noop_code=%s",
            stage,
            type(error).__name__,
            smtp_code,
            os_error_number,
            post_tls_ehlo_code,
            post_tls_noop_code,
        )
        raise ContactDeliveryError from error

    return ContactSubmissionResult(
        accepted=True,
        message="Your message was sent successfully.",
    )
