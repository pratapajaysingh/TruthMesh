from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict

class HealRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    correction_ids: list[UUID] = Field(min_length=1, max_length=100)
