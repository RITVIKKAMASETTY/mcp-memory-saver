# from pydantic import BaseModel
# from typing import List, Optional, Dict, Any
# from datetime import datetime
# import uuid

# class ProjectCreate(BaseModel):
#     name: str
#     description: Optional[str] = None
#     tags: Optional[List[str]] = []
#     tech_stack: Optional[List[str]] = []

# class ProjectDetailCreate(BaseModel):
#     category: str
#     title: str
#     content: str
#     metadata: Optional[Dict[str, Any]] = {}

# class ProjectDetailResponse(BaseModel):
#     id: uuid.UUID
#     category: str
#     title: str
#     content: str
#     metadata: Optional[Dict[str, Any]]
#     created_at: datetime

#     class Config:
#         from_attributes = True

# class ProjectResponse(BaseModel):
#     id: uuid.UUID
#     name: str
#     description: Optional[str]
#     tags: Optional[List[str]]
#     tech_stack: Optional[List[str]]
#     status: str
#     created_at: datetime
#     updated_at: datetime
#     details: List[ProjectDetailResponse] = []

#     class Config:
#         from_attributes = True

# class ProjectSuggestion(BaseModel):
#     project_id: uuid.UUID
#     name: str
#     confidence: float
#     reason: str
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    tags: Optional[List[str]] = []
    tech_stack: Optional[List[str]] = []

class ProjectDetailCreate(BaseModel):
    category: str
    title: str
    content: str
    extradata: Optional[Dict[str, Any]] = {}

class ProjectDetailResponse(BaseModel):
    id: uuid.UUID
    category: str
    title: str
    content: str
    extradata: Optional[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True

class ProjectResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: Optional[str]
    tags: Optional[List[str]]
    tech_stack: Optional[List[str]]
    status: str
    created_at: datetime
    updated_at: datetime
    details: List[ProjectDetailResponse] = []

    class Config:
        from_attributes = True

class ProjectSuggestion(BaseModel):
    project_id: uuid.UUID
    name: str
    confidence: float
    reason: str
