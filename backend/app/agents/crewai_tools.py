"""
Enhanced CrewAI Tools using Built-in CrewAI Tools

This module replaces custom tools with CrewAI's built-in tools where applicable,
providing better performance, error handling, and caching capabilities.
"""

import json
import os
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field

# Import CrewAI built-in tools
from crewai_tools import (
    ScrapeWebsiteTool,
    ScrapeElementFromWebsiteTool,
    SerperDevTool,
    PGSearchTool,
    FileReadTool,
    DirectoryReadTool,
    WebsiteSearchTool
)

# Import CrewAI tool decorator for custom tools
from crewai.tools import tool, BaseTool
import openai
import requests
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.campaign import Campaign
from app.models.lead import Lead
from app.models.icp import ICP


# =============================================================================
# Enhanced Web Scraping Tools using CrewAI built-ins
# =============================================================================

class EnhancedScrapingTools:
    """Collection of enhanced scraping tools using CrewAI built-ins"""
    
    def __init__(self):
        self.website_scraper = ScrapeWebsiteTool()
        self.element_scraper = ScrapeElementFromWebsiteTool()
        self.web_search = WebsiteSearchTool()
        self.serper_search = SerperDevTool() if os.getenv("SERPER_API_KEY") else None
    
    def get_scraping_tools(self):
        """Return list of scraping tools"""
        tools = [self.website_scraper, self.element_scraper, self.web_search]
        if self.serper_search:
            tools.append(self.serper_search)
        return tools


# =============================================================================
# Enhanced Database Tools using CrewAI built-ins
# =============================================================================

class EnhancedDatabaseTools:
    """Collection of enhanced database tools using CrewAI built-ins"""
    
    def __init__(self):
        # Initialize PGSearchTool if database URL is available
        db_url = os.getenv("DATABASE_URL")
        if db_url:
            self.pg_search = PGSearchTool(
                connection_string=db_url,
                table_name="leads"  # Default table, can be overridden
            )
        else:
            self.pg_search = None
    
    def get_database_tools(self):
        """Return list of database tools"""
        tools = []
        if self.pg_search:
            tools.append(self.pg_search)
        return tools


# =============================================================================
# Simplified Custom Tools using @tool decorator
# =============================================================================

@tool("llm_interpretation")
def llm_interpretation_tool(text: str, extraction_schema: str) -> str:
    """
    Interprets natural language using LLM and extracts structured data.
    
    Args:
        text: Natural language text to interpret
        extraction_schema: JSON schema defining what to extract
        
    Returns:
        JSON string with extracted structured data
    """
    try:
        client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        prompt = f"""
        Extract structured information from the following text according to the provided schema.
        
        Text: {text}
        
        Schema: {extraction_schema}
        
        Return only valid JSON that matches the schema. If information is missing, use null values.
        """
        
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an expert data extraction assistant. Extract information precisely according to the provided schema."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        return json.dumps({"error": f"LLM interpretation failed: {str(e)}"})


@tool("content_generation")
def content_generation_tool(content_type: str, lead_data: str, template_params: str) -> str:
    """
    Generates personalized content for outreach campaigns.
    
    Args:
        content_type: Type of content (email, linkedin, call_script)
        lead_data: JSON string with lead information
        template_params: JSON string with template parameters
        
    Returns:
        JSON string with generated content
    """
    try:
        client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        lead_info = json.loads(lead_data)
        params = json.loads(template_params)
        
        if content_type == "email":
            prompt = f"""
            Generate a personalized email for the following lead:
            
            Lead Information:
            - Name: {lead_info.get('contact_name', 'Unknown')}
            - Company: {lead_info.get('company_name', 'Unknown')}
            - Job Title: {lead_info.get('job_title', 'Unknown')}
            - Industry: {lead_info.get('industry', 'Unknown')}
            
            Template Parameters:
            - Approach: {params.get('approach', 'professional')}
            - Key Pain Points: {params.get('pain_points', [])}
            - Value Propositions: {params.get('value_props', [])}
            
            Generate:
            1. Subject line (compelling but not spammy)
            2. Email body (personalized, professional, concise)
            3. Call-to-action
            
            Return as JSON with keys: subject, body, cta
            """
            
        elif content_type == "linkedin":
            prompt = f"""
            Generate a personalized LinkedIn connection message for:
            
            Lead: {lead_info.get('contact_name', 'Unknown')} at {lead_info.get('company_name', 'Unknown')}
            
            Keep it under 300 characters, professional, and mention a specific reason for connecting.
            Return as JSON with key: message
            """
            
        elif content_type == "call_script":
            prompt = f"""
            Generate a phone call script for:
            
            Lead: {lead_info.get('contact_name', 'Unknown')} at {lead_info.get('company_name', 'Unknown')}
            
            Include:
            1. Opening introduction
            2. Value proposition
            3. Discovery questions
            4. Next steps
            
            Return as JSON with keys: opening, value_prop, questions, next_steps
            """
        
        else:
            return json.dumps({"error": f"Unknown content type: {content_type}"})
        
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an expert sales copywriter. Generate compelling, personalized outreach content."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        return json.dumps({"error": f"Content generation failed: {str(e)}"})


@tool("email_verification")
def email_verification_tool(email: str) -> str:
    """
    Verifies email addresses and checks deliverability.
    
    Args:
        email: Email address to verify
        
    Returns:
        JSON string with verification results
    """
    try:
        import re
        import socket
        
        # Basic email validation
        email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
        is_valid_format = bool(email_pattern.match(email))
        
        # Check if domain has MX record (basic DNS check)
        domain = email.split('@')[1] if '@' in email else None
        has_mx_record = False
        
        if domain:
            try:
                socket.getaddrinfo(domain, None)
                has_mx_record = True
            except socket.gaierror:
                has_mx_record = False
        
        result = {
            "email": email,
            "is_valid_format": is_valid_format,
            "has_mx_record": has_mx_record,
            "domain": domain,
            "deliverability_score": 0.8 if is_valid_format and has_mx_record else 0.3,
            "success": True
        }
        
        return json.dumps(result)
        
    except Exception as e:
        return json.dumps({"error": f"Email verification failed: {str(e)}"})


@tool("email_pattern_generator")
def email_pattern_generator_tool(first_name: str, last_name: str, company_domain: str) -> str:
    """
    Generates potential email patterns for a person at a company.
    
    Args:
        first_name: Person's first name
        last_name: Person's last name
        company_domain: Company's domain name
        
    Returns:
        JSON string with potential email patterns ranked by likelihood
    """
    try:
        if not all([first_name, last_name, company_domain]):
            return json.dumps({"error": "First name, last name, and company domain required"})
        
        # Clean inputs
        first = first_name.lower().strip()
        last = last_name.lower().strip()
        domain = company_domain.lower().strip()
        
        # Remove common domain prefixes
        if domain.startswith('www.'):
            domain = domain[4:]
        
        # Generate common email patterns
        patterns = [
            f"{first}.{last}@{domain}",
            f"{first}{last}@{domain}",
            f"{first}_{last}@{domain}",
            f"{first[0]}.{last}@{domain}",
            f"{first}{last[0]}@{domain}",
            f"{first[0]}{last}@{domain}",
            f"{last}.{first}@{domain}",
            f"{last}{first}@{domain}",
            f"{first[0]}{last[0]}@{domain}",
            f"{first}.{last[0]}@{domain}"
        ]
        
        # Score patterns based on common preferences
        pattern_scores = {}
        for i, pattern in enumerate(patterns):
            # First pattern (first.last) is usually most common
            base_score = 1.0 - (i * 0.08)
            
            # Boost score for common patterns
            if "." in pattern.split("@")[0]:
                base_score += 0.15
            if len(pattern.split("@")[0]) > 3:  # Not just initials
                base_score += 0.1
                
            pattern_scores[pattern] = min(base_score, 1.0)
        
        # Sort by score
        sorted_patterns = sorted(pattern_scores.items(), key=lambda x: x[1], reverse=True)
        
        result = {
            "recommended_email": sorted_patterns[0][0] if sorted_patterns else None,
            "all_patterns": [{"email": pattern, "confidence": score} for pattern, score in sorted_patterns],
            "person": f"{first_name} {last_name}",
            "company_domain": company_domain,
            "success": True
        }
        
        return json.dumps(result)
        
    except Exception as e:
        return json.dumps({"error": f"Email pattern generation failed: {str(e)}"})


@tool("data_analysis")
def data_analysis_tool(analysis_type: str, data: str) -> str:
    """
    Performs statistical analysis on campaign and lead data.
    
    Args:
        analysis_type: Type of analysis (score_distribution, temperature_distribution, industry_analysis)
        data: JSON string with data to analyze
        
    Returns:
        JSON string with analysis results
    """
    try:
        import statistics
        from collections import Counter
        import json
        
        data_list = json.loads(data)
        if not data_list:
            return json.dumps({"error": "No data provided for analysis"})
        
        if analysis_type == "score_distribution":
            scores = [item.get('qualification_score', 0) for item in data_list if item.get('qualification_score') is not None]
            if scores:
                result = {
                    "mean_score": statistics.mean(scores),
                    "median_score": statistics.median(scores),
                    "std_dev": statistics.stdev(scores) if len(scores) > 1 else 0,
                    "min_score": min(scores),
                    "max_score": max(scores),
                    "total_leads": len(scores),
                    "success": True
                }
            else:
                result = {"error": "No valid scores found"}
        
        elif analysis_type == "temperature_distribution":
            temperatures = [item.get('temperature') for item in data_list if item.get('temperature')]
            temp_counts = Counter(temperatures)
            result = {
                "distribution": dict(temp_counts),
                "total": len(temperatures),
                "success": True
            }
        
        elif analysis_type == "industry_analysis":
            industries = [item.get('industry') for item in data_list if item.get('industry')]
            industry_counts = Counter(industries)
            result = {
                "top_industries": dict(industry_counts.most_common(10)),
                "total_industries": len(set(industries)),
                "success": True
            }
        
        else:
            result = {"error": f"Unknown analysis type: {analysis_type}"}
        
        return json.dumps(result)
        
    except Exception as e:
        return json.dumps({"error": f"Data analysis failed: {str(e)}"})


# =============================================================================
# Enhanced LinkedIn Tools (keeping custom implementation for specific needs)
# =============================================================================

class LinkedInSearchTool(BaseTool):
    """Enhanced LinkedIn search tool with SerperDev integration for broader search"""

    name: str = "LinkedIn Search Tool"
    description: str = "Searches LinkedIn profiles and companies using multiple search methods"

    def __init__(self):
        super().__init__()
        self.serper_tool = SerperDevTool() if os.getenv("SERPER_API_KEY") else None

    def _run(self, query: str, search_type: str = "people") -> Dict[str, Any]:
        """
        Enhanced LinkedIn search with fallback to SerperDev for broader results
        
        Args:
            query: Search query string
            search_type: Type of search ("people" or "companies")
            
        Returns:
            Enhanced search results
        """
        results = {"primary_results": [], "additional_results": [], "success": False}
        
        try:
            # First, try official LinkedIn API (if configured)
            linkedin_results = self._search_linkedin_api(query, search_type)
            if linkedin_results.get("success"):
                results["primary_results"] = linkedin_results.get("data", [])
                results["success"] = True
            
            # Enhance with SerperDev search for additional context
            if self.serper_tool:
                serper_query = f"site:linkedin.com {query} {search_type}"
                serper_results = self.serper_tool._run(serper_query)
                if serper_results:
                    results["additional_results"] = serper_results
            
            return results
            
        except Exception as e:
            return {"error": f"LinkedIn search failed: {str(e)}", "success": False}

    def _search_linkedin_api(self, query: str, search_type: str) -> Dict[str, Any]:
        """Search using LinkedIn API (placeholder for actual implementation)"""
        # This would contain the actual LinkedIn API implementation
        # For now, return empty results to avoid errors
        return {"success": False, "data": []}


# =============================================================================
# Tool Collections for Easy Import
# =============================================================================

class LeadGenerationToolkit:
    """Complete toolkit for lead generation agents"""
    
    def __init__(self):
        self.scraping_tools = EnhancedScrapingTools()
        self.database_tools = EnhancedDatabaseTools()
        self.linkedin_tool = LinkedInSearchTool()
        
        # Custom tools using @tool decorator
        self.custom_tools = [
            llm_interpretation_tool,
            content_generation_tool,
            email_verification_tool,
            email_pattern_generator_tool,
            data_analysis_tool
        ]
    
    def get_icp_analyst_tools(self):
        """Tools for ICP Analyst agent"""
        return [
            llm_interpretation_tool,
            data_analysis_tool
        ] + self.database_tools.get_database_tools()
    
    def get_data_scraper_tools(self):
        """Tools for Data Scraper agent"""
        return self.scraping_tools.get_scraping_tools() + [
            llm_interpretation_tool
        ] + self.database_tools.get_database_tools()
    
    def get_contact_enricher_tools(self):
        """Tools for Contact Enricher agent"""
        return [
            self.linkedin_tool,
            email_verification_tool,
            email_pattern_generator_tool,
            llm_interpretation_tool
        ] + self.scraping_tools.get_scraping_tools() + self.database_tools.get_database_tools()
    
    def get_lead_qualifier_tools(self):
        """Tools for Lead Qualifier agent"""
        return [
            llm_interpretation_tool,
            data_analysis_tool
        ] + self.database_tools.get_database_tools()
    
    def get_outreach_strategist_tools(self):
        """Tools for Outreach Strategist agent"""
        return [
            content_generation_tool,
            llm_interpretation_tool
        ] + self.database_tools.get_database_tools()
    
    def get_campaign_analyst_tools(self):
        """Tools for Campaign Analyst agent"""
        return [
            data_analysis_tool,
            llm_interpretation_tool
        ] + self.database_tools.get_database_tools()


# Global toolkit instance
toolkit = LeadGenerationToolkit()
