from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from models import ItemType

class ItemBase(BaseModel):
    item_type: ItemType
    title: str
    description: str
    category: str
    color: str
    location_keyword: str
    contact_info: str
    image_filename: Optional[str] = None

class ItemCreate(ItemBase):
    pass

class ItemOut(ItemBase):
    id: int
    time_reported: datetime

    class Config:
        orm_mode = True
        from_attributes = True # Pydantic v2

class MatchResult(BaseModel):
    item: ItemOut
    confidence_score: float
    match_reasons: List[str]
