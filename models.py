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
    
    #time for some info dump
    #TSVECTOR
    #its a special datatype in postgres its basically used to define a column.
    #it is used to perform full text search FTS with postgres
"""
To implement basic search we use the SQL LIKE operator.
this is like simple pattern matching. for stuff like username autocomplete, this is good enuf.
but there's no feasibility to search based on synonyms or derived words using patterns
you cant also provide ranking or search results which becomes tough when we match with over 1000 records
and they're SLOW

so we have tsquery and tsvector.
tsvector is a sorted list of distinct lexemes (words) that are extracted from a document and stored in a column.
tsquery is a representation of a search query that can be used to match against tsvector columns.

and now to speed up the search we have to pre compute the ts vectors and store then in a gin index.
GiN or Generlized Inverted Index is a trype of index used for full search.
It works like a glossary. where the inverted index says where each word is in the doc

"""
    
    