from pydantic import BaseModel
from datetime import datetime

# pydantic is a lib that powers FastAPI's validation
# every schema inherits from the BaseModel

class TagOut(BaseModel):
    id: int
    name: str
    
    class Config:
        # this is so that pydantic can read data from SQLAlchemy models 
        # and not plain dictionaries and convert them into our schema 
        from_attributes = True

class BookmarkCreate(BaseModel):
    url: str
    tags: list[str] = []

class BookmarkOut(BaseModel):
    id: int
    url: str
    title: str | None
    description: str | None
    favicon: str | None
    created_at: datetime
    tags: list[TagOut]
    
    class Config:
        from_attributes = True