from fastapi import APIRouter, HTTPException, status

from app.data.projects import PROJECTS
from app.schemas.project import Project

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=list[Project])
def list_projects() -> list[Project]:
    return [Project.model_validate(project) for project in PROJECTS]


@router.get("/{project_id}", response_model=Project)
def get_project(project_id: str) -> Project:
    for project_data in PROJECTS:
        if project_data["id"] == project_id:
            return Project.model_validate(project_data)

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Project not found",
    )
