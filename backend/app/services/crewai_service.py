"""
CrewAI Service Layer

This service provides the integration layer between FastAPI and the CrewAI agent system,
handling campaign execution, task management, and result processing.
"""

import asyncio
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from celery import Celery

from app.core.database import get_db
from app.models.campaign import Campaign, CampaignStatus
from app.models.lead import Lead, LeadStatus, LeadTemperature
from app.models.icp import ICP
from app.models.report import Report
from app.agents.crew_manager import CrewManager


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Celery for background tasks
celery_app = Celery(
    'crewai_service',
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/0'
)

class CrewAIService:
    """
    Service class for managing CrewAI agent workflows and campaign execution
    """

    def __init__(self):
        self.crew_manager = CrewManager()
        self.logger = logging.getLogger(__name__)

    async def start_campaign_crew(self, campaign_id: int, user_id: int) -> Dict[str, Any]:
        """
        Start a CrewAI workflow for a campaign
        
        Args:
            campaign_id: ID of the campaign to process
            user_id: ID of the user who owns the campaign
            
        Returns:
            Task initiation result
        """
        try:
            # Get campaign data from database
            db = next(get_db())
            campaign = db.query(Campaign).filter(
                Campaign.id == campaign_id,
                Campaign.user_id == user_id
            ).first()
            
            if not campaign:
                return {
                    "success": False,
                    "error": "Campaign not found or access denied"
                }
            
            # Get ICP data
            icp = db.query(ICP).filter(ICP.id == campaign.icp_id).first()
            if not icp:
                return {
                    "success": False,
                    "error": "ICP not found for campaign"
                }
            
            # Update campaign status to running
            campaign.status = CampaignStatus.RUNNING
            db.commit()
            
            # Prepare campaign data for CrewAI
            campaign_data = {
                "campaign_id": campaign.id,
                "campaign_type": campaign.campaign_type,
                "icp_description": icp.description or "",
                "icp_data": {
                    "target_type": icp.target_type,
                    "industries": icp.industries,
                    "job_titles": icp.job_titles,
                    "company_size_min": icp.company_size_min,
                    "company_size_max": icp.company_size_max,
                    "company_revenue_min": icp.company_revenue_min,
                    "company_revenue_max": icp.company_revenue_max,
                    "geographic_locations": icp.geographic_locations,
                    "technologies": icp.technologies,
                    "age_min": icp.age_min,
                    "age_max": icp.age_max,
                    "income_min": icp.income_min,
                    "income_max": icp.income_max,
                    "interests": icp.interests,
                    "demographics": icp.demographics,
                    "keywords": icp.keywords,
                    "exclude_keywords": icp.exclude_keywords
                },
                "objectives": {
                    "max_leads": campaign.max_leads,
                    "target_lead_score_min": campaign.target_lead_score_min / 100.0,  # Convert to 0-1 scale
                    "campaign_name": campaign.name,
                    "campaign_description": campaign.description
                }
            }
            
            # Start background task
            task = execute_campaign_crew.delay(campaign_data)
            
            self.logger.info(f"Started CrewAI campaign execution for campaign {campaign_id}, task ID: {task.id}")
            
            return {
                "success": True,
                "task_id": task.id,
                "campaign_id": campaign_id,
                "status": "started",
                "message": "Campaign crew execution started successfully"
            }
            
        except Exception as e:
            self.logger.error(f"Failed to start campaign crew: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to start campaign: {str(e)}"
            }
        finally:
            db.close()

    async def get_campaign_status(self, campaign_id: int, user_id: int) -> Dict[str, Any]:
        """
        Get the current status of a campaign execution
        
        Args:
            campaign_id: ID of the campaign
            user_id: ID of the user who owns the campaign
            
        Returns:
            Campaign status and progress information
        """
        try:
            db = next(get_db())
            campaign = db.query(Campaign).filter(
                Campaign.id == campaign_id,
                Campaign.user_id == user_id
            ).first()
            
            if not campaign:
                return {
                    "success": False,
                    "error": "Campaign not found or access denied"
                }
            
            # Get lead counts
            total_leads = db.query(Lead).filter(Lead.campaign_id == campaign_id).count()
            qualified_leads = db.query(Lead).filter(
                Lead.campaign_id == campaign_id,
                Lead.qualification_score >= campaign.target_lead_score_min / 100.0
            ).count()
            
            # Get temperature distribution
            hot_leads = db.query(Lead).filter(
                Lead.campaign_id == campaign_id,
                Lead.temperature == LeadTemperature.HOT
            ).count()
            warm_leads = db.query(Lead).filter(
                Lead.campaign_id == campaign_id,
                Lead.temperature == LeadTemperature.WARM
            ).count()
            cold_leads = db.query(Lead).filter(
                Lead.campaign_id == campaign_id,
                Lead.temperature == LeadTemperature.COLD
            ).count()
            
            return {
                "success": True,
                "campaign_id": campaign_id,
                "status": campaign.status,
                "progress": {
                    "total_leads_found": total_leads,
                    "qualified_leads": qualified_leads,
                    "hot_leads": hot_leads,
                    "warm_leads": warm_leads,
                    "cold_leads": cold_leads,
                    "target_leads": campaign.max_leads,
                    "completion_percentage": min(100, (total_leads / campaign.max_leads) * 100) if campaign.max_leads > 0 else 0
                },
                "updated_at": campaign.updated_at.isoformat() if campaign.updated_at else None
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get campaign status: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to get campaign status: {str(e)}"
            }
        finally:
            db.close()

    async def get_campaign_leads(self, campaign_id: int, user_id: int, 
                               skip: int = 0, limit: int = 100) -> Dict[str, Any]:
        """
        Get leads for a campaign with pagination
        
        Args:
            campaign_id: ID of the campaign
            user_id: ID of the user who owns the campaign
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of leads with pagination info
        """
        try:
            db = next(get_db())
            
            # Verify campaign ownership
            campaign = db.query(Campaign).filter(
                Campaign.id == campaign_id,
                Campaign.user_id == user_id
            ).first()
            
            if not campaign:
                return {
                    "success": False,
                    "error": "Campaign not found or access denied"
                }
            
            # Get leads with pagination
            leads_query = db.query(Lead).filter(Lead.campaign_id == campaign_id)
            total_count = leads_query.count()
            leads = leads_query.offset(skip).limit(limit).all()
            
            # Convert leads to dict format
            leads_data = []
            for lead in leads:
                lead_data = {
                    "id": lead.id,
                    "contact_name": lead.contact_name,
                    "company_name": lead.company_name,
                    "job_title": lead.job_title,
                    "email": lead.email,
                    "phone": lead.phone,
                    "linkedin_url": lead.linkedin_url,
                    "website": lead.website,
                    "industry": lead.industry,
                    "company_size": lead.company_size,
                    "location": lead.location,
                    "qualification_score": lead.qualification_score,
                    "temperature": lead.temperature,
                    "status": lead.status,
                    "action_plan": lead.action_plan,
                    "notes": lead.notes,
                    "created_at": lead.created_at.isoformat() if lead.created_at else None
                }
                leads_data.append(lead_data)
            
            return {
                "success": True,
                "leads": leads_data,
                "pagination": {
                    "total": total_count,
                    "skip": skip,
                    "limit": limit,
                    "has_more": (skip + limit) < total_count
                }
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get campaign leads: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to get campaign leads: {str(e)}"
            }
        finally:
            db.close()

    async def get_lead_action_plan(self, lead_id: int, user_id: int) -> Dict[str, Any]:
        """
        Get the action plan for a specific lead
        
        Args:
            lead_id: ID of the lead
            user_id: ID of the user who owns the campaign
            
        Returns:
            Lead action plan details
        """
        try:
            db = next(get_db())
            
            # Get lead with campaign ownership verification
            lead = db.query(Lead).join(Campaign).filter(
                Lead.id == lead_id,
                Campaign.user_id == user_id
            ).first()
            
            if not lead:
                return {
                    "success": False,
                    "error": "Lead not found or access denied"
                }
            
            return {
                "success": True,
                "lead_id": lead_id,
                "contact_name": lead.contact_name,
                "company_name": lead.company_name,
                "action_plan": lead.action_plan,
                "qualification_score": lead.qualification_score,
                "temperature": lead.temperature,
                "notes": lead.notes
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get lead action plan: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to get lead action plan: {str(e)}"
            }
        finally:
            db.close()

@celery_app.task(bind=True)
def execute_campaign_crew(self, campaign_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Celery task for executing CrewAI campaign workflow
    
    Args:
        campaign_data: Campaign configuration and data
        
    Returns:
        Campaign execution results
    """
    try:
        logger.info(f"Starting CrewAI execution for campaign {campaign_data.get('campaign_id')}")
        
        # Update campaign status
        campaign_id = campaign_data.get('campaign_id')
        _update_campaign_status(campaign_id, CampaignStatus.RUNNING)
        
        # Initialize CrewManager and execute campaign
        crew_manager = CrewManager()
        results = crew_manager.execute_full_campaign(campaign_data)
        
        # Process and store results
        if results.get('status') == 'completed':
            _store_campaign_results(campaign_id, results)
            _update_campaign_status(campaign_id, CampaignStatus.COMPLETED)
            logger.info(f"Campaign {campaign_id} completed successfully")
        else:
            _update_campaign_status(campaign_id, CampaignStatus.FAILED)
            logger.error(f"Campaign {campaign_id} failed: {results.get('error')}")
        
        return results
        
    except Exception as e:
        logger.error(f"Campaign execution failed: {str(e)}")
        campaign_id = campaign_data.get('campaign_id')
        if campaign_id:
            _update_campaign_status(campaign_id, CampaignStatus.FAILED)
        
        return {
            "status": "failed",
            "error": str(e),
            "campaign_id": campaign_id
        }
    
def _update_campaign_status(campaign_id: int, status: CampaignStatus):
    """Update campaign status in database"""
    try:
        db = next(get_db())
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if campaign:
            campaign.status = status
            campaign.updated_at = datetime.now()
            db.commit()
    except Exception as e:
        logger.error(f"Failed to update campaign status: {str(e)}")
    finally:
        db.close()


def _store_campaign_results(campaign_id: int, results: Dict[str, Any]):
    """Store campaign results in database"""
    try:
        db = next(get_db())
        
        # Update campaign with summary statistics
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if campaign:
            summary = results.get('summary', {})
            campaign.leads_found = summary.get('total_leads_found', 0)
            campaign.leads_qualified = summary.get('qualified_leads', 0)
            db.commit()
        
        # Store leads from qualification results
        qualification_results = results.get('phases', {}).get('lead_qualification', {})
        qualified_leads = qualification_results.get('qualified_leads', [])
        
        for lead_data in qualified_leads:
            # Create lead record
            lead = Lead(
                campaign_id=campaign_id,
                contact_name=lead_data.get('contact_name', ''),
                company_name=lead_data.get('company_name', ''),
                job_title=lead_data.get('job_title', ''),
                email=lead_data.get('email', ''),
                phone=lead_data.get('phone', ''),
                linkedin_url=lead_data.get('linkedin_url', ''),
                website=lead_data.get('website', ''),
                industry=lead_data.get('industry', ''),
                company_size=lead_data.get('company_size'),
                location=lead_data.get('location', ''),
                qualification_score=lead_data.get('qualification_score', 0.0),
                temperature=_convert_temperature(lead_data.get('temperature', 'cold')),
                status=LeadStatus.NEW,
                action_plan=lead_data.get('action_plan', {}),
                notes=lead_data.get('notes', '')
            )
            db.add(lead)
        
        # Store campaign report
        analysis_results = results.get('phases', {}).get('campaign_analysis', {})
        final_report = analysis_results.get('final_report', {})
        
        report = Report(
            campaign_id=campaign_id,
            report_type='campaign_analysis',
            content=final_report,
            generated_at=datetime.now()
        )
        db.add(report)
        
        db.commit()
        logger.info(f"Stored results for campaign {campaign_id}")
        
    except Exception as e:
        logger.error(f"Failed to store campaign results: {str(e)}")
        db.rollback()
    finally:
        db.close()


def _convert_temperature(temp_str: str) -> LeadTemperature:
    """Convert temperature string to enum"""
    temp_map = {
        'hot': LeadTemperature.HOT,
        'warm': LeadTemperature.WARM,
        'cold': LeadTemperature.COLD
    }
    return temp_map.get(temp_str.lower(), LeadTemperature.COLD)