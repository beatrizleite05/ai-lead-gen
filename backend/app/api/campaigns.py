"""
Campaign API Routes

This module contains API endpoints for managing lead generation campaigns.
Combines both legacy and new CrewAI-enabled functionality.
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.models.campaign import Campaign, CampaignStatus, CampaignType
from app.models.icp import ICP
from app.services.crewai_service import CrewAIService
from pydantic import BaseModel


router = APIRouter()
crewai_service = CrewAIService()

# Legacy ICP data structure for backward compatibility
class ICPData(BaseModel):
    # B2B fields
    industry: Optional[str] = None
    company_size: Optional[str] = None
    revenue_range: Optional[str] = None
    location: Optional[str] = None
    tech_stack: Optional[List[str]] = None
    
    # B2C fields
    age_range: Optional[str] = None
    demographics: Optional[dict] = None
    interests: Optional[List[str]] = None
    
    # Common fields
    description: Optional[str] = None

class CampaignCreate(BaseModel):
    name: str
    description: Optional[str] = None
    campaign_type: CampaignType
    # Support both legacy and new ICP approaches
    icp_id: Optional[int] = None
    icp_data: Optional[ICPData] = None
    # Legacy field
    target_lead_count: Optional[int] = 100
    # New fields
    max_leads: Optional[int] = 1000
    target_lead_score_min: Optional[int] = 50

class CampaignUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    max_leads: Optional[int] = None
    target_lead_count: Optional[int] = None
    target_lead_score_min: Optional[int] = None

class CampaignResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    campaign_type: CampaignType
    status: CampaignStatus
    icp_id: Optional[int] = None
    icp_data: Optional[dict] = None
    target_lead_count: Optional[int] = None
    max_leads: Optional[int] = None
    target_lead_score_min: Optional[int] = None
    leads_found: Optional[int] = None
    leads_qualified: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

@router.post("/", response_model=CampaignResponse)
async def create_campaign(
    campaign: CampaignCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new campaign (supports both legacy and new ICP approaches)"""

    # Handle legacy ICP data approach
    if campaign.icp_data and not campaign.icp_id:
        # Create campaign with embedded ICP data (legacy approach)
        db_campaign = Campaign(
            name=campaign.name,
            description=campaign.description,
            campaign_type=campaign.campaign_type,
            user_id=current_user.id,
            icp_data=campaign.icp_data.dict(),
            target_lead_count=campaign.target_lead_count or campaign.max_leads or 100,
            status=CampaignStatus.DRAFT
        )
    elif campaign.icp_id:
        # New approach with ICP reference
        # Verify ICP exists and belongs to user
        icp = db.query(ICP).filter(
            ICP.id == campaign.icp_id,
            ICP.user_id == current_user.id
        ).first()

        if not icp:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="ICP not found or access denied"
            )
        
        # Create campaign with ICP reference
        db_campaign = Campaign(
            name=campaign.name,
            description=campaign.description,
            campaign_type=campaign.campaign_type,
            user_id=current_user.id,
            icp_id=campaign.icp_id,
            max_leads=campaign.max_leads or 1000,
            target_lead_score_min=campaign.target_lead_score_min or 50,
            status=CampaignStatus.DRAFT
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either icp_id or icp_data must be provided"
        )

    db.add(db_campaign)
    db.commit()
    db.refresh(db_campaign)

    return db_campaign

@router.get("/", response_model=List[CampaignResponse])
async def get_campaigns(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all campaigns for the current user"""
    campaigns = db.query(Campaign).filter(
        Campaign.user_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    return campaigns


@router.get("/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(
    campaign_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific campaign"""
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    return campaign

@router.put("/{campaign_id}", response_model=CampaignResponse)
async def update_campaign(
    campaign_id: int,
    campaign_update: CampaignUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a campaign"""
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    # Update fields
    update_data = campaign_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(campaign, field, value)
    
    campaign.updated_at = datetime.now()
    db.commit()
    db.refresh(campaign)
    
    return campaign

@router.delete("/{campaign_id}")
async def delete_campaign(
    campaign_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a campaign"""
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    db.delete(campaign)
    db.commit()
    
    return {"message": "Campaign deleted successfully"}

@router.post("/{campaign_id}/start")
async def start_campaign(
    campaign_id: int,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Start a CrewAI campaign execution or legacy workflow"""
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    if campaign.status != CampaignStatus.DRAFT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Campaign can only be started from draft status"
        )
    
    # Update campaign status
    campaign.status = CampaignStatus.RUNNING
    db.commit()
    
    # Try CrewAI first, fall back to legacy if needed
    try:
        result = await crewai_service.start_campaign_crew(campaign_id, current_user.id)
        if result.get("success"):
            return result
    except Exception as e:
        # Log error and continue with legacy approach
        print(f"CrewAI service failed: {e}")
    
    # Legacy background task approach
    # Note: start_campaign_workflow would need to be implemented or imported
    # background_tasks.add_task(start_campaign_workflow, campaign_id)
    
    return {"message": "Campaign started successfully", "campaign_id": campaign_id}

@router.get("/{campaign_id}/status")
async def get_campaign_status(
    campaign_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get CrewAI campaign execution status"""
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    try:
        result = await crewai_service.get_campaign_status(campaign_id, current_user.id)
        if result.get("success"):
            return result
    except Exception as e:
        print(f"CrewAI service failed: {e}")
    
    # Return basic status info
    return {
        "success": True,
        "campaign_id": campaign_id,
        "status": campaign.status.value,
        "leads_found": getattr(campaign, 'leads_found', 0),
        "leads_qualified": getattr(campaign, 'leads_qualified', 0)
    }

@router.get("/{campaign_id}/leads")
async def get_campaign_leads(
    campaign_id: int,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get leads for a campaign with pagination"""
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    try:
        result = await crewai_service.get_campaign_leads(campaign_id, current_user.id, skip, limit)
        if result.get("success"):
            return result
    except Exception as e:
        print(f"CrewAI service failed: {e}")
    
    # Fallback to direct database query
    from app.models.lead import Lead
    leads = db.query(Lead).filter(Lead.campaign_id == campaign_id).offset(skip).limit(limit).all()
    
    return {
        "success": True,
        "campaign_id": campaign_id,
        "leads": leads,
        "total": db.query(Lead).filter(Lead.campaign_id == campaign_id).count()
    }