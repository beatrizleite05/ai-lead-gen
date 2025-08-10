"""
Leads API Routes with Agent System

This module contains API endpoints for managing leads generated
by the agent system. Combines both legacy and new functionality.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.models.lead import Lead, LeadStatus, LeadTemperature
from app.models.campaign import Campaign
from app.services.crewai_service import CrewAIService
from pydantic import BaseModel


router = APIRouter()
crewai_service = CrewAIService()

class LeadUpdate(BaseModel):
    status: Optional[LeadStatus] = None
    temperature: Optional[LeadTemperature] = None
    notes: Optional[str] = None

class LeadResponse(BaseModel):
    id: int
    campaign_id: int
    # Contact information
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    # Company information
    company_name: Optional[str]
    job_title: Optional[str] = None
    industry: Optional[str]
    company_size: Optional[str] = None
    revenue: Optional[str] = None
    website: Optional[str] = None
    # Location and demographics
    location: Optional[str]
    age: Optional[int] = None
    demographics: Optional[dict] = None
    interests: Optional[dict] = None
    # Social/professional profiles
    linkedin_url: Optional[str] = None
    # Lead qualification and status
    qualification_score: Optional[float] = None
    temperature: Optional[LeadTemperature] = None
    status: LeadStatus
    action_plan: Optional[dict] = None
    notes: Optional[str] = None
    description: Optional[str] = None
    # Timestamps
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class LeadActionPlanResponse(BaseModel):
    lead_id: int
    contact_name: str
    company_name: Optional[str]
    action_plan: dict
    qualification_score: float
    temperature: LeadTemperature
    notes: Optional[str]

@router.get("/", response_model=List[LeadResponse])
async def get_leads(
    campaign_id: Optional[int] = None,
    temperature: Optional[LeadTemperature] = None,
    status: Optional[LeadStatus] = None,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get leads with optional filtering"""
    
    # Build query
    query = db.query(Lead).join(Campaign).filter(Campaign.user_id == current_user.id)
    
    if campaign_id:
        query = query.filter(Lead.campaign_id == campaign_id)
    
    if temperature:
        query = query.filter(Lead.temperature == temperature)
    
    if status:
        query = query.filter(Lead.status == status)
    
    leads = query.offset(skip).limit(limit).all()
    return leads

@router.get("/campaign/{campaign_id}", response_model=List[LeadResponse])
def get_campaign_leads(
    campaign_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    temperature: Optional[LeadTemperature] = None,
    status: Optional[LeadStatus] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get leads for a specific campaign (legacy endpoint)"""
    # Verify campaign belongs to user
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    # Build query
    query = db.query(Lead).filter(Lead.campaign_id == campaign_id)
    
    if temperature:
        query = query.filter(Lead.temperature == temperature)
    
    if status:
        query = query.filter(Lead.status == status)
    
    leads = query.offset(skip).limit(limit).all()
    return leads

@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(
    lead_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific lead"""
    lead = db.query(Lead).join(Campaign).filter(
        Lead.id == lead_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    return lead


@router.put("/{lead_id}", response_model=LeadResponse)
async def update_lead(
    lead_id: int,
    lead_update: LeadUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a lead"""
    lead = db.query(Lead).join(Campaign).filter(
        Lead.id == lead_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    # Update fields
    update_data = lead_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(lead, field, value)
    
    lead.updated_at = datetime.now()
    db.commit()
    db.refresh(lead)
    
    return lead

@router.put("/{lead_id}/status")
def update_lead_status(
    lead_id: int,
    status: LeadStatus,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update lead status (legacy endpoint)"""
    lead = db.query(Lead).join(Campaign).filter(
        Lead.id == lead_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    lead.status = status
    lead.updated_at = datetime.now()
    db.commit()
    
    return {"message": "Lead status updated successfully"}

@router.delete("/{lead_id}")
async def delete_lead(
    lead_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a lead"""
    lead = db.query(Lead).join(Campaign).filter(
        Lead.id == lead_id,
        Campaign.user_id == current_user.id
    ).first()
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    db.delete(lead)
    db.commit()
    
    return {"message": "Lead deleted successfully"}

@router.get("/{lead_id}/action-plan", response_model=LeadActionPlanResponse)
async def get_lead_action_plan(
    lead_id: int,
    current_user: User = Depends(get_current_active_user)
):
    """Get the action plan for a specific lead"""
    try:
        result = await crewai_service.get_lead_action_plan(lead_id, current_user.id)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=result.get("error", "Lead not found")
            )
        
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get action plan: {str(e)}"
        )


@router.get("/stats/summary")
async def get_leads_summary(
    campaign_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get summary statistics for leads"""
    
    # Build base query
    query = db.query(Lead).join(Campaign).filter(Campaign.user_id == current_user.id)
    
    if campaign_id:
        query = query.filter(Lead.campaign_id == campaign_id)
    
    # Get total count
    total_leads = query.count()
    
    # Get temperature distribution
    hot_leads = query.filter(Lead.temperature == LeadTemperature.HOT).count()
    warm_leads = query.filter(Lead.temperature == LeadTemperature.WARM).count()
    cold_leads = query.filter(Lead.temperature == LeadTemperature.COLD).count()
    
    # Get status distribution
    new_leads = query.filter(Lead.status == LeadStatus.NEW).count()
    contacted_leads = query.filter(Lead.status == LeadStatus.CONTACTED).count()
    qualified_leads = query.filter(Lead.status == LeadStatus.QUALIFIED).count()
    converted_leads = query.filter(Lead.status == LeadStatus.CONVERTED).count()
    rejected_leads = query.filter(Lead.status == LeadStatus.REJECTED).count()
    
    # Calculate average qualification score
    leads = query.all()
    avg_score = sum(lead.qualification_score or 0 for lead in leads) / len(leads) if leads else 0
    
    return {
        "total_leads": total_leads,
        "temperature_distribution": {
            "hot": hot_leads,
            "warm": warm_leads,
            "cold": cold_leads
        },
        "status_distribution": {
            "new": new_leads,
            "contacted": contacted_leads,
            "qualified": qualified_leads,
            "converted": converted_leads,
            "rejected": rejected_leads
        },
        "average_qualification_score": round(avg_score, 2),
        "campaign_id": campaign_id
    }