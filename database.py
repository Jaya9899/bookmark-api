from sqlalchemy import create_engine #the create engine makes the connection interface between python and the db
from sqlalchemy.ext.declarative import declarative_base #lets us define db tables as python classes
from sqlalchemy.orm import sessionmaker  #creates db sessions
#session-> temp workspace to query data, insert rows, update, delete etc
from dotenv import load_dotenv #loads env variables from .env file, so we can access them using os.getenv()
import os

load_dotenv()
#loads variables from .env into the prog
engine=create_engine(os.getenv("DATABASE_URL"))
SessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)
Base=declarative_base()

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()
        