# api/database.py
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy import create_engine
import datetime
import os
from dotenv import load_dotenv

load_dotenv()

# Use TiDB Cloud (MySQL)
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL") or os.getenv("URL_DO_BANCO_DE_DADOS")

if not SQLALCHEMY_DATABASE_URL:
    if os.getenv("VERCEL"):
        SQLALCHEMY_DATABASE_URL = "sqlite:////tmp/v42_database.db"
        print("Warning: DATABASE_URL not set. Using ephemeral /tmp/v42_database.db (Data will be lost on cold start).")
    else:
        SQLALCHEMY_DATABASE_URL = "sqlite:///./v42_database.db"
        print("Warning: DATABASE_URL not set. Using local SQLite.")

connect_args = {}

if SQLALCHEMY_DATABASE_URL.startswith("mysql://"):
    SQLALCHEMY_DATABASE_URL = SQLALCHEMY_DATABASE_URL.replace("mysql://", "mysql+pymysql://")
    
if "tidb" in SQLALCHEMY_DATABASE_URL or "aws" in SQLALCHEMY_DATABASE_URL:
    connect_args = {"ssl": {"ssl_mode": "PREFERRED"}}

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    connect_args=connect_args
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True)
    hashed_password = Column(String(255))
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True)

class Analysis(Base):
    __tablename__ = "analyses"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    company_name = Column(String(255))
    e_score = Column(Float)
    classification = Column(String(100))
    components_json = Column(String(1000)) # JSON string
    details_json = Column(String(4000)) # Full report JSON (synergies, market, etc)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
