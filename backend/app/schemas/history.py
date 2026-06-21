from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class HistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    analysis_id: int
    action: str
    payload: dict[str, Any]
    created_at: datetime

