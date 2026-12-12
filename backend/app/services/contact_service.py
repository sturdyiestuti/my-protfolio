import smtplib
from email.message import EmailMessage

from app.config import settings
from app.schemas.contact import ContactSubmission, ContactSubmissionResult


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

    if not all(
        (
            settings.smtp_host,
            settings.smtp_port,
            settings.email_address,
            settings.email_app_password,
            settings.contact_to_email,
        )
    ):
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

    try:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as smtp:
            smtp.starttls()
            smtp.login(settings.email_address, settings.email_app_password)
            smtp.send_message(email)
    except (OSError, smtplib.SMTPException) as error:
        raise ContactDeliveryError from error

    return ContactSubmissionResult(
        accepted=True,
        message="Your message was sent successfully.",
    )
