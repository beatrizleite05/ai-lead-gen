"""
Contact Enricher Agent (B2B Contact Enricher)

This agent specializes in identifying and extracting key contact information 
using enhanced CrewAI tools with LinkedIn integration and email verification.
"""

from crewai import Agent, Task
from typing import Dict, Any, List
from .crewai_tools import toolkit

class ContactEnricher:
    """
    Enhanced B2B Contact Enricher Agent using CrewAI built-in tools
    """

    def __init__(self):
        # Get enhanced tools from the toolkit
        self.tools = toolkit.get_contact_enricher_tools()

        self.agent = Agent(
            role="B2B Contact Enricher",
            goal="""To identify and extract key contact information (names, job titles,
            emails, LinkedIn profiles) for decision-makers within B2B companies using 
            enhanced CrewAI tools with intelligent search and verification capabilities""",
            backstory="""My specialty is uncovering key decision-makers within organizations using
            the most advanced AI-powered tools available. I leverage enhanced LinkedIn search with
            SerperDev integration, intelligent email pattern generation, robust verification systems,
            and sophisticated web scraping tools. My enhanced toolkit includes built-in caching,
            error handling, and AI-powered interpretation to ensure I always find the right contacts
            with the highest accuracy and efficiency.""",
            tools=self.tools,
            verbose=False,
            allow_delegation=False
        )

    def create_contact_identification_task(self, company_leads: List[Dict[str, Any]], icp_criteria: Dict[str, Any]) -> Task:
        """
        Create a task for identifying key contacts within companies
        
        Args:
            company_leads: List of company leads from scraping
            icp_criteria: ICP criteria including target job titles
            
        Returns:
            CrewAI Task for contact identification
        """
        
        task_description = f"""
        Identify key contacts within the following companies based on ICP criteria:
        
        Company Leads: {len(company_leads)} companies
        Target Job Titles: {icp_criteria.get('job_titles', [])}
        
        Your contact identification tasks:
        1. For each company, identify potential decision-makers based on target job titles
        2. Use LinkedIn Search Tool to find professionals at each company
        3. Prioritize contacts based on seniority and relevance to ICP
        4. Extract contact information including names, titles, and LinkedIn profiles
        5. Assess contact relevance and decision-making authority
        6. Create contact profiles with confidence scores
        
        Focus on finding contacts with these characteristics:
        - Job titles matching ICP criteria: {icp_criteria.get('job_titles', [])}
        - Decision-making authority in relevant areas
        - Active professional presence (recent LinkedIn activity)
        - Appropriate seniority level for the offering
        
        For each contact, gather:
        - Full name and job title
        - LinkedIn profile URL
        - Company and department
        - Seniority level assessment
        - Contact relevance score (0-1)
        - Any additional professional information
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Contact identification results including:
            1. List of identified contacts for each company
            2. Contact profiles with relevance and confidence scores
            3. Job title and seniority analysis
            4. LinkedIn profile information and activity assessment
            5. Decision-making authority evaluation
            6. Prioritized contact list for each company
            7. Coverage analysis (contacts found vs. companies processed)"""
        )

    def create_email_discovery_task(self, identified_contacts: List[Dict[str, Any]]) -> Task:
        """
        Create a task for discovering and verifying email addresses
        
        Args:
            identified_contacts: List of contacts with basic information
            
        Returns:
            CrewAI Task for email discovery
        """
        
        task_description = f"""
        Discover and verify email addresses for the identified contacts:
        
        Contacts to Process: {len(identified_contacts)} contacts
        
        Your email discovery tasks:
        1. For each contact, attempt to find their email address
        2. Use Email Verification Tool to suggest email patterns for each company domain
        3. Verify email addresses using validation techniques
        4. Generate likely email patterns based on company conventions
        5. Assess email deliverability and validity
        6. Create confidence scores for each email address
        
        Email discovery strategies:
        - Common email patterns (firstname.lastname@company.com, etc.)
        - Company-specific email conventions
        - Professional directory lookups
        - Social media profile analysis
        - Email pattern validation against company domain
        
        For each contact, provide:
        - Primary email address (if found)
        - Alternative email suggestions
        - Email pattern confidence score
        - Verification status
        - Deliverability assessment
        - Source of email discovery
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Email discovery results including:
            1. Email addresses found for each contact
            2. Email pattern analysis by company
            3. Verification and deliverability scores
            4. Alternative email suggestions for each contact
            5. Company email convention patterns identified
            6. Success rate analysis and improvement recommendations
            7. Prioritized contact list with verified email addresses"""
        )
    
    def create_contact_enrichment_task(self, contacts_with_emails: List[Dict[str, Any]]) -> Task:
        """
        Create a task for enriching contact profiles with additional information
        
        Args:
            contacts_with_emails: Contacts with discovered email addresses
            
        Returns:
            CrewAI Task for contact enrichment
        """
        
        task_description = f"""
        Enrich contact profiles with additional professional information:
        
        Contacts to Enrich: {len(contacts_with_emails)} contacts
        
        Your contact enrichment tasks:
        1. Gather additional professional information for each contact
        2. Analyze LinkedIn profiles for recent activity and interests
        3. Identify shared connections or mutual contacts
        4. Research recent company news or achievements
        5. Find personalization opportunities for outreach
        6. Assess contact engagement likelihood
        
        Additional information to gather:
        - Recent LinkedIn posts or activity
        - Professional background and experience
        - Education and certifications
        - Shared connections or mutual contacts
        - Recent company news or achievements
        - Industry involvement and thought leadership
        - Contact preferences and communication style
        
        Use LLM Interpretation Tool to:
        - Analyze LinkedIn profile content
        - Identify personalization opportunities
        - Assess professional interests and priorities
        - Generate contact insights for outreach
        
        For each contact, provide:
        - Enriched professional profile
        - Recent activity and engagement indicators
        - Personalization opportunities
        - Outreach timing recommendations
        - Engagement likelihood score
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Contact enrichment results including:
            1. Comprehensive contact profiles with professional background
            2. Recent activity and engagement analysis
            3. Personalization opportunities for each contact
            4. Shared connections and mutual contact identification
            5. Company news and achievement correlation
            6. Engagement likelihood scores and timing recommendations
            7. Outreach strategy suggestions for each contact"""
        )
    
    def create_contact_validation_task(self, enriched_contacts: List[Dict[str, Any]], icp_criteria: Dict[str, Any]) -> Task:
        """
        Create a task for validating contact quality and relevance
        
        Args:
            enriched_contacts: Fully enriched contact profiles
            icp_criteria: Original ICP criteria for validation
            
        Returns:
            CrewAI Task for contact validation
        """
        
        task_description = f"""
        Validate contact quality and relevance against ICP criteria:
        
        Enriched Contacts: {len(enriched_contacts)} contacts
        ICP Criteria: {icp_criteria}
        
        Your contact validation tasks:
        1. Assess each contact's alignment with ICP criteria
        2. Validate decision-making authority and influence
        3. Evaluate contact accessibility and engagement potential
        4. Check for data quality and completeness
        5. Identify high-priority contacts for immediate outreach
        6. Flag any data quality issues or concerns
        
        Validation criteria:
        - Job title alignment with ICP requirements
        - Seniority level appropriate for decision-making
        - Company fit with ICP criteria
        - Contact information completeness and accuracy
        - Professional activity and engagement indicators
        - Accessibility for outreach efforts
        
        Quality assessment factors:
        - Email deliverability confidence
        - LinkedIn profile completeness and activity
        - Professional relevance to offering
        - Decision-making authority indicators
        - Engagement likelihood based on profile analysis
        
        Provide for each contact:
        - Overall quality score (0-1)
        - ICP alignment assessment
        - Decision-making authority confidence
        - Outreach priority ranking
        - Data quality flags and recommendations
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Contact validation results including:
            1. Quality scores and ICP alignment for each contact
            2. Decision-making authority assessment
            3. Outreach priority rankings
            4. Data quality evaluation and flags
            5. High-priority contact identification
            6. Recommendations for contact list optimization
            7. Final validated contact database ready for qualification"""
        )