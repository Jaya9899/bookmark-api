from sqlalchemy.orm import Session
from sqlalchemy import func, text
from models import Bookmark, Tag

def get_or_create_tag(db:Session,name:str)->Tag:
    tag=db.query(Tag).filter(Tag.name==name.lower().strip()).first()
    if not tag:
        tag=Tag(name=name.lower().strip())
        db.add(tag)
        db.flush()
    return tag
def create_bookmark(db:Session,url:str,tag_names:list[str],metadata:dict)->Bookmark:
    title=metadata.get("title") or ""
    description=metadata.get("description") or ""
    bookmark=Bookmark(
        url=url,
        title=title,
        description=description,
        favicon=metadata.get("favicon"),
    )
    db.add(bookmark)
    db.flush() # we need an ID before we can set the tsvector
    #building tsvector from title (A)+description(B)+url(C)
    #A-> highest priority and so on
    bookmark.search_vector=func.to_tsvector(
        'english',
        func.concat_ws(' ',title,description,url)
    )
    for name in tag_names:
        tag=get_or_create_tag(db,name)
        bookmark.tags.append(tag)
    
    db.commit()
    db.refresh(bookmark)
    return bookmark

def search_bookmarks(db:Session, q:str)->list[Bookmark]:
    #converting a search query string into tsquery
    return(
        db.query(Bookmark)
        .filter(
            Bookmark.search_vector.op('@@')(func.plainto_tsquery('english',q))
        )
        .order_by(
            func.ts_rank(Bookmark.search_vector,func.plainto_tsquery('english',q)).desc()
        )
        .all()
    )

def get_all_bookmarks(db:Session,tag:str|None=None)->list[Bookmark]:
    query=db.query(Bookmark)
    if tag:
        query=query.filter(Bookmark.tags.any(Tag.name==tag.lower().strip()))
    return query.order_by(Bookmark.created_at.desc()).all()

def get_bookmark(db:Session,bookmark_id:int)->Bookmark|None:
    return db.query(Bookmark).filter(Bookmark.id==bookmark_id).first()  

def delete_bookmark(db:Session,bookmark_id:int)->bool:
    bookmark=get_bookmark(db,bookmark_id)
    if not bookmark:
        return False
    db.delete(bookmark)
    db.commit()
    return True
    
def get_all_tags(db:Session)->list[Tag]:
    return db.query(Tag).order_by(Tag.name).all()

def update_tags(db:Session,bookmark_id:int,tag_names:list[str])->Bookmark|None:
    bookmark=get_bookmark(db,bookmark_id)
    if not bookmark:
        return None
    bookmark.tags=[get_or_create_tag(db,name) for name in tag_names]
    db.commit()
    db.refresh(bookmark)
    return bookmark