from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float, JSON, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base

class LeadStatus(str, enum.Enum):
    NEW = "new"
    QUALIFIED = "qualified"
    UNQUALIFIED = "unqualified"
    CONTACTED = "contacted"
    RESPONDED = "responded"
    CONVERTED = "converted"
    REJECTED = "rejected"

class LeadTemperature(str, enum.Enum):
    COLD = "cold"
    WARM = "warm"
    HOT = "hot"

class Lead(Base):
    __tablename__ = "leads"
    
    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=False)
    
    # B2B fields
    company_name = Column(String(255), nullable=True)

    company_website = Column(String(255), nullable=True)
    industry = Column(String(100), nullable=True)
    company_size = Column(Integer, nullable=True)
    revenue = Column(Float, nullable=True)
    location = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    
    contact_name = Column(String(255), nullable=True)
    contact_title = Column(String(100), nullable=True)
    contact_email = Column(String(255), nullable=True)
    contact_linkedin = Column(String(255), nullable=True)
    contact_phone = Column(String(50), nullable=True)

    # B2C fields
    age = Column(Integer, nullable=True)
    interests = Column(JSON, nullable=True)
    demographics = Column(JSON, nullable=True)

    # Scraped data
    scraped_data = Column(JSON, nullable=True)
    tech_stack = Column(JSON, nullable=True) # for B2B
    social_media_data = Column(JSON, nullable=True) # for B2C

    # Lead Qualification
    qualification_score = Column(Float, nullable=True)  # Stored as a percentage
    temperature = Column(Enum(LeadTemperature), default=LeadTemperature.COLD, nullable=False)
    status = Column(Enum(LeadStatus), default=LeadStatus.NEW, nullable=False)

    # Action Plan
    action_plan = Column(Text, nullable=True) 

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=False)

    campaign = relationship("Campaign", back_populates="leads")