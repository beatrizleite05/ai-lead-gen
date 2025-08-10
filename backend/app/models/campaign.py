from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base

class CampaignStatus(str, enum.Enum):
    DRAFT = "draft"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"

class CampaignType(str, enum.Enum):
    B2B = "b2b"
    B2C = "b2c"

class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    campaign_type = Column(Enum(CampaignType), nullable=False)
    status = Column(Enum(CampaignStatus), default=CampaignStatus.DRAFT, nullable=False)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    icp_id = Column(Integer, ForeignKey("icps.id"), nullable=False)

    max_leads = Column(Integer, default=1000, nullable=False)
    target_lead_score_min = Column(Integer, default=50, nullable=False)  # Stored as percentage
    leads_found = Column(Integer, default=0, nullable=False)
    leads_qualified = Column(Integer, default=0, nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=False)

    user = relationship("User", back_populates="campaigns")
    icp = relationship("ICP", back_populates="campaigns")
    leads = relationship("Lead", back_populates="campaign", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="campaign")
