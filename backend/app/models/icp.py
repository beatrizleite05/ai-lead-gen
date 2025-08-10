from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base

class ICP(Base):
    __tablename__ = "icps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    target_type = Column(String(10), nullable=False)

    # B2B fields
    company_size_min = Column(Integer, nullable=True)
    company_size_max = Column(Integer, nullable=True)
    industries = Column(JSON, nullable=True)
    job_titles = Column(JSON, nullable=True)
    company_revenue_min = Column(Integer, nullable=True)
    company_revenue_max = Column(Integer, nullable=True)
    technologies = Column(JSON, nullable=True)
    geographic_locations = Column(JSON, nullable=True)

    # B2C fields
    age_min = Column(Integer, nullable=True)
    age_max = Column(Integer, nullable=True)
    income_min = Column(Integer, nullable=True)
    income_max = Column(Integer, nullable=True)
    interests = Column(JSON, nullable=True)
    demographics = Column(JSON, nullable=True)

    # Common fields
    keywords = Column(JSON, nullable=True)
    exclude_keywords = Column(JSON, nullable=True)
    additional_criteria = Column(JSON, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="icps")
    campaigns = relationship("Campaign", back_populates="icp", cascade="all, delete-orphan")
