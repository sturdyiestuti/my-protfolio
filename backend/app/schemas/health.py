from pydantic import BaseModel


class HealthStatus(BaseModel):
    status: str
    backend_name: str
    api_version: str
