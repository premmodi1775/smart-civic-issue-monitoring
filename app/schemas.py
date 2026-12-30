from datetime import datetime
from pydantic import BaseModel, ConfigDict


class IssueCreate(BaseModel):
    title: str
    description: str
    category: str
    location: str
    
    latitude: float | None = None
    longitude: float | None = None


class IssueResponse(BaseModel):
    id: int
    title: str
    description: str
    category: str
    location: str
    status: str
    department: str | None = None
    duplicate_of_id: int | None = None
    
    latitude: float | None = None
    longitude: float | None = None
    created_at: datetime | None = None
    resolved_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
