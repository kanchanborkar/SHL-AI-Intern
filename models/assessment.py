from pydantic import BaseModel
from typing import Optional


class Assessment(BaseModel):
    name: str
    url: str
    test_type: Optional[str] = None
    description: Optional[str] = None
    duration: Optional[str] = None
    remote_testing: Optional[str] = None
    adaptive_irt: Optional[str] = None