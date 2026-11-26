from datetime import datetime
from sqlalchemy import Column,DateTime, Integer, String, Text,ForeignKey
from sqlalchemy.sql import func
from database import Base

class UserDB(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False,index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="engineer")
    created_at = Column(DateTime(timezone=True), server_default=func.now(),nullable=False)
class IncidentDB(Base):
    __tablename__ = "incidents"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    severity = Column(String(50), nullable=False)
    status = Column(String(50), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(),nullable=False)
    assigned_to_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Foreign key to users table (optional)