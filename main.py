#the api ROUTES WOOOOOPP
from fastapi import FastAPI, Depends, HTTPException,Query
from sqlalchemy.orm import Session
from database import engine, get_db, Base
import schemas,models,crud,metadata

Base.metadata.create_all(bind=engine)
app=FastAPI(title="Smart Bookmark API",description="A simple API to manage your bookmarks with metadata and tags")

@app.post("/bookmarks",response_model=schemas.BookmarkOut,status_code=201)
async def create_bookmark(payload: schemas.BookmarkCreate,db:Session=Depends(get_db)):
    existing=db.query(models.Bookmark).filter(models.Bookmark.url==payload.url).first()
    if existing:
        raise HTTPException(status_code=409, detail="URL already bookmarked")
    meta=await metadata.fetch_metadata(payload.url)
    
    tags=payload.tags
    if not tags:
        text=" ".join(filter(None,[meta.get("title"),meta.get("description"),meta.get("body_text")]))
        tags=metadata.extract_tags(text)

    bookmark=crud.create_bookmark(
        db=db,
        url=payload.url,
        tag_names=tags,
        metadata=meta,
    )
    return bookmark

@app.get("/bookmarks",response_model=list[schemas.BookmarkOut])
def list_bookmarks(
    tag:str|None = Query(default=None,description="Filter by tag name"),
    db:Session=Depends(get_db)
):
    return crud.get_all_bookmarks(db,tag=tag)
@app.get("/bookmarks/search",response_model=list[schemas.BookmarkOut])
def search(
    q: str=Query(...,min_length=2, description="Search query"),
    db:Session=Depends(get_db)
):
    results=crud.search_bookmarks(db,q)
    if not results:
        raise HTTPException(status_code=404,detail="No bookmarks found")
    return results

@app.get("/bookmarks/suggest-tags")
async def suggest_tags(url:str=Query(...,description="URL to suggest tags from")):
    meta=await metadata.fetch_metadata(url)
    text_to_analyze=" ".join(filter(None,[
        meta.get("title"),
        meta.get("description"),
        meta.get("body_text"),
    ]))
    suggestions=metadata.extract_tags(text_to_analyze)
    return{
        "url": url,
        "title": meta.get("title"),
        "suggested_tags": suggestions
    }

@app.get("/bookmarks/{bookmark_id}",response_model=schemas.BookmarkOut)
def get_bookmark(bookmark_id:int,db:Session=Depends(get_db)):
    bookmark=crud.get_bookmark(db,bookmark_id)
    if not bookmark:
        raise HTTPException(status_code=404,detail="Bookmark not found")
    return bookmark

@app.patch("/bookmarks/{bookmark_id}/tags",response_model=schemas.BookmarkOut)
def update_tags(bookmark_id:int,payload:schemas.BookmarkCreate,db:Session=Depends(get_db)):
    bookmark=crud.update_tags(db,bookmark_id,payload.tags)
    if not bookmark:
        raise HTTPException(status_code=404,detail="Bookmark not found")
    return bookmark

@app.delete("/bookmarks/{bookmark_id}",status_code=204)
def delete_bookmark(bookmark_id:int,db:Session=Depends(get_db)):
    deleted=crud.delete_bookmark(db,bookmark_id)
    if not deleted:
        raise HTTPException(status_code=404,detail="Bookmark not found")
    
@app.get("/tags",response_model=list[schemas.TagOut])
def list_tags(db:Session=Depends(get_db)):
    return crud.get_all_tags(db)
