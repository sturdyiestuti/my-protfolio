from app.schemas.contact import ContactSubmission, ContactSubmissionResult


def accept_contact_submission(
    submission: ContactSubmission,
) -> ContactSubmissionResult:
    if submission.website:
        return ContactSubmissionResult(
            accepted=False,
            message="Submission ignored by the spam filter. It was not emailed or stored.",
        )

    return ContactSubmissionResult(
        accepted=True,
        message="Submission received by the demo API. It was not emailed or stored.",
    )
