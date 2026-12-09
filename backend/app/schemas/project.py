from pydantic import BaseModel, ConfigDict, HttpUrl


class Project(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    category: str
    description: str
    technologies: list[str]
    features: list[str]
    github_url: HttpUrl
    image: str | None = None
    image_alt: str | None = None
