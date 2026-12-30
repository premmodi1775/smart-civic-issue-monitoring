
from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float, DateTime
from app.database import Base


class Issue(Base):
    __tablename__ = "issues"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(200), nullable=False)

    description = Column(Text, nullable=False)

    category = Column(String(100), nullable=False)

    location = Column(String(200), nullable=False)

    status = Column(String(50), default="To Do")

    department = Column(String(100), nullable=True)
    
    latitude = Column(Float, nullable=True)

    longitude = Column(Float, nullable=True)
    
    created_at = Column(DateTime, nullable=True)

    resolved_at = Column(DateTime, nullable=True)
    
    duplicate_of_id = Column(
        Integer,
        ForeignKey("issues.id"),
        nullable=True
    )
