import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,declarative_base

load_dotenv()
DATABASE_URL=os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL environment variable is not set.")

engine = create_engine(DATABASE_URL)
Base=declarative_base()

SessionLocal = sessionmaker(
    expire_on_commit=False,
    autoflush=False,
    bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()