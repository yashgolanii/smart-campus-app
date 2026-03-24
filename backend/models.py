from sqlalchemy import Column, Integer, String, DateTime, Enum
import enum
from database import Base
import datetime

class ItemType(str, enum.Enum):
    LOST = "lost"
    FOUND = "found"

class Item(Base):
    __tablename__ = "items"
    
    id = Column(Integer, primary_key=True, index=True)
    item_type = Column(Enum(ItemType), index=True)
    title = Column(String, index=True)
    description = Column(String)
    category = Column(String, index=True)
    color = Column(String)
    location_keyword = Column(String)
    contact_info = Column(String, default="Not provided")
    image_filename = Column(String, nullable=True)
    time_reported = Column(DateTime, default=datetime.datetime.utcnow)
