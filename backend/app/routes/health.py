from fastapi import APIRouter, Request

from app.schemas.health import HealthStatus

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthStatus)
def get_health(request: Request) -> HealthStatus:
    settings = request.app.state.settings
    return HealthStatus(
        status="ok",
        backend_name=settings.app_name,
        api_version=settings.api_version,
    )
