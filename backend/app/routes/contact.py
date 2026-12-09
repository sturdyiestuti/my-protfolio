from fastapi import APIRouter, status

from app.schemas.contact import ContactSubmission, ContactSubmissionResult
from app.services.contact_service import accept_contact_submission

router = APIRouter(prefix="/contact", tags=["contact"])


@router.post(
    "",
    response_model=ContactSubmissionResult,
    status_code=status.HTTP_202_ACCEPTED,
)
def submit_contact(submission: ContactSubmission) -> ContactSubmissionResult:
    return accept_contact_submission(submission)
