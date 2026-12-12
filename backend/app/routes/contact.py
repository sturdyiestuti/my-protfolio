from fastapi import APIRouter, HTTPException, status

from app.schemas.contact import ContactSubmission, ContactSubmissionResult
from app.services.contact_service import ContactDeliveryError, accept_contact_submission

router = APIRouter(prefix="/contact", tags=["contact"])


@router.post(
    "",
    response_model=ContactSubmissionResult,
    status_code=status.HTTP_202_ACCEPTED,
)
def submit_contact(submission: ContactSubmission) -> ContactSubmissionResult:
    try:
        return accept_contact_submission(submission)
    except ContactDeliveryError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to send your message right now. Please try again later.",
        ) from None
