from pydantic import BaseModel
from typing import Optional, Dict

class QueryUnderstandingOutput(BaseModel):
    intent: str
    entities: Dict[str, str]
    confidence: float
    error: Optional[str] = None
