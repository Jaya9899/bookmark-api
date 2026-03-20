from sqlalchemy import Column, Integer, String, DateTime, Table, ForeignKey, Text
from sqlalchemy.orm import relationship 
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.sql import func
from database import Base

#now we create the join table that combines the bookmark and tag
bookmark_tags=Table(
    "bookmark_tags",
    Base.metadata,
    Column("bookmark_id", Integer, ForeignKey("bookmarks.id"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id"), primary_key=True)
)

class Tag(Base):
    __tablename__="tags"
    id=Column(Integer, primary_key=True)
    name=Column(String(50),unique=True,nullable=False,index=True)
    bookmarks=relationship("Bookmark", secondary=bookmark_tags,back_populates="tags")
class Bookmark(Base):
    __tablename__="bookmarks"
    id=Column(Integer, primary_key=True)
    url=Column(String(100), nullable=False, unique=True)
    title=Column(String(50), nullable=True)
    description=Column(Text, nullable=True)
    favicon=Column(String,nullable=True)
    created_at=Column(DateTime(timezone=True),server_default=func.now())
    search_vector=Column(TSVECTOR,nullable=True)
    tags=relationship("Tag", secondary=bookmark_tags,back_populates="bookmarks")
    
    # TSVECTOR is a PostgreSQL data type for full-text search
    # It stores a sorted list of lexemes (words) extracted from documents
    # Used with GIN indexes for efficient full-text search queries
    