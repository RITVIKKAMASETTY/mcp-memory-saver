# import os
# import uuid
# from sqlalchemy import create_engine, Column, String, Text, DateTime, ForeignKey, func
# from sqlalchemy.dialects.postgresql import UUID, JSON, ARRAY
# from sqlalchemy.ext.declarative import declarative_base
# from sqlalchemy.orm import sessionmaker, relationship
# from dotenv import load_dotenv
# load_dotenv()
# DATABASE_URL = os.getenv("DB_API")  # neon connection string
# engine = create_engine(DATABASE_URL)
# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base = declarative_base()

# # Database Models
# class Project(Base):
#     __tablename__ = "projects"
    
#     id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
#     name = Column(String(255), unique=True, nullable=False, index=True)
#     description = Column(Text)
#     tags = Column(ARRAY(String))  # For project matching
#     tech_stack = Column(ARRAY(String))  # Technologies used
#     status = Column(String(50), default="active")
#     created_at = Column(DateTime(timezone=True), server_default=func.now())
#     updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
#     # Relationship to project details
#     details = relationship("ProjectDetail", back_populates="project", cascade="all, delete-orphan")

# class ProjectDetail(Base):
#     __tablename__ = "project_details"
    
#     id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
#     project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
#     category = Column(String(100))  # backend, frontend, database, deployment
#     title = Column(String(255), nullable=False)
#     content = Column(Text, nullable=False)  # Code, configs, notes
#     metadata = Column(JSON)  # Additional flexible data
#     created_at = Column(DateTime(timezone=True), server_default=func.now())
    
#     # Relationship back to project
#     project = relationship("Project", back_populates="details")

# # Database dependency
# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()
import os
import uuid
from sqlalchemy import create_engine, Column, String, Text, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID, JSON, ARRAY
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from dotenv import load_dotenv
from typing import Optional, Dict, Any
load_dotenv()

# Ensure the connection string uses psycopg2 and SSL
DB_API = os.getenv("DB_API")  # Example: postgres://user:pass@host:port/dbname
if DB_API.startswith("postgres://"):
    # SQLAlchemy >= 1.4 requires postgresql+psycopg2
    DB_API = DB_API.replace("postgres://", "postgresql+psycopg2://")

# Add SSL mode for Neon
if "sslmode" not in DB_API:
    DB_API += "?sslmode=require"

DATABASE_URL = DB_API

# Create SQLAlchemy engine
engine = create_engine(DATABASE_URL, echo=True)  # echo=True for debug logs
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# -------------------- MODELS --------------------

class Project(Base):
    __tablename__ = "projects"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(Text)
    tags = Column(ARRAY(String))  # For project matching
    tech_stack = Column(ARRAY(String))  # Technologies used
    status = Column(String, default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    details = relationship("ProjectDetail", back_populates="project", cascade="all, delete-orphan")

class ProjectDetail(Base):
    __tablename__ = "project_details"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    category = Column(String)  
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    
    # Correct JSON column with default empty dict
    extradata = Column(JSON, default={})  
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    project = relationship("Project", back_populates="details")

# -------------------- DEPENDENCY --------------------

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
