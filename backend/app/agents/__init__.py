"""
CrewAI Agents Pachage

This package contains the implementation of specialized AI agents using the CrewAI framework
for the lead generation platform. Each agent has a specific role ans set of tools to
collaborate in the lead generation workflow.
"""

from .icp_analyst import ICPAnalyst
from .data_scraper import DataScraper
from .contact_enricher import ContactEnricher
from .lead_qualifier import LeadQualifier
from .outreach_strategist import OutreachStrategist
from .campaign_analyst import CampaignAnalyst
from .crew_manager import CrewManager

__all__ = [
    "ICPAnalyst",
    "DataScraper",
    "ContactEnricher",
    "LeadQualifier",
    "OutreachStrategist",
    "CampaignAnalyst",
    "CrewManager",
]