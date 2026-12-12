import logging
import smtplib
from email.message import EmailMessage

from app.config import settings
from app.schemas.contact import ContactSubmission, ContactSubmissionResult

logger = logging.getLogger(__name__)


class ContactDeliveryError(Exception):
    pass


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
    try:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as smtp:
            stage = "starttls"
            smtp.starttls()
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
            "smtp_code=%s os_error_number=%s",
            stage,
            type(error).__name__,
            smtp_code,
            os_error_number,
        )
        raise ContactDeliveryError from error

    return ContactSubmissionResult(
        accepted=True,
        message="Your message was sent successfully.",
    )
