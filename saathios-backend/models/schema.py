from pydantic import BaseModel
from typing import Optional


class ChatRequest(BaseModel):
    query: str
    employee_id: Optional[str] = None
    candidate_id: Optional[str] = None
    job_id: Optional[str] = None