"""
MCP-enabled Tools for CrewAI Agents

This module defines tools that can be used by CrewAI agents, implementing
the Model Context Protocol (MCP) for standardized tool access.
"""

import json
import requests
import openai
from typing import Dict, List, Any, Optional
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
import os
import hashlib
import time
from urllib.parse import urlencode
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.campaign import Campaign
from app.models.lead import Lead
from app.models.icp import ICP

class LLMInterpretationTool(BaseTool):
    """Tool for interpreting natural language using LLM via MCP."""

    name: str = "LLM Interpretation Tool"
    description: str = "Interprets natural language descriptions and extracts data using an LLM."

    def _run(self, text: str, extraction_schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        Use GPT-4 to interpret natural language and extract structured data
        
        Args:
            text: Natural language text to interpret
            extraction_schema: Schema defining what to extract
            
        Returns:
            Structured data extracted from the text
        """
        try:
            client = openai.OpenAI(
                api_key=os.getenv("OPENAI_API_KEY"),
                base_url=os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
            )
            
            prompt = f"""
            Extract structured information from the following text according to the provided schema.
            
            Text: {text}
            
            Schema: {json.dumps(extraction_schema, indent=2)}
            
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
            
            result = response.choices[0].message.content
            return json.loads(result)
            
        except Exception as e:
            return {"error": f"LLM interpretation failed: {str(e)}"}
        

class ScraperAPITool(BaseTool):
    """Tool for web scraping using ScraperAPI via MCP"""

    name: str = "Scraper API Tool"
    description: str = "Performs web scraping using ScraperAPI with proxy rotation and CAPTCHA solving."

    def _run(self, url: str, render_js: bool = True, country_code: str = "us") -> Dict[str, Any]:
        """
        Scrape a URL using ScraperAPI
        
        Args:
            url: URL to scrape
            render_js: Whether to render JavaScript
            country_code: Country code for proxy location
            
        Returns:
            Scraped content and metadata
        """
        try:
            api_key = os.getenv("SCRAPERAPI_KEY")
            if not api_key:
                return {"error": "ScraperAPI key not configured"}
            
            payload = {
                'api_key': api_key,
                'url': url,
                'render': str(render_js).lower(),
                'country_code': country_code
            }
            
            response = requests.get('http://api.scraperapi.com/', params=payload, timeout=60)
            
            if response.status_code == 200:
                return {
                    "content": response.text,
                    "status_code": response.status_code,
                    "url": url,
                    "success": True
                }
            else:
                return {
                    "error": f"Scraping failed with status {response.status_code}",
                    "status_code": response.status_code,
                    "success": False
                }
                
        except Exception as e:
            return {"error": f"Scraping error: {str(e)}", "success": False}
        
class LinkedInSearchTool(BaseTool):
    """MCP-enabled LinkedIn API Tool for searching profiles and companies"""

    name: str = "LinkedIn Search Tool"
    description: str = "Searches LinkedIn profiles and companies using official LinkedIn API with OAuth authentication."

    def _run(self, query: str, search_type: str = "people") -> Dict[str, Any]:
        """
        Search LinkedIn for profiles or companies using the official API
        
        Args:
            query: Search query string
            search_type: Type of search ("people" or "companies")
            
        Returns:
            Search results with profile/company information
        """
        try:
            # Initialize client configuration
            api_base_url = "https://api.linkedin.com/v2"
            client_id = os.getenv("LINKEDIN_CLIENT_ID")
            client_secret = os.getenv("LINKEDIN_CLIENT_SECRET")
            redirect_uri = os.getenv("LINKEDIN_REDIRECT_URI", "http://localhost:8000/auth/linkedin/callback")
            access_token = os.getenv("LINKEDIN_ACCESS_TOKEN")
            
            if not client_id or not client_secret:
                return {
                    "error": "LinkedIn API credentials not configured. Please set LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET",
                    "success": False
                }
            
            if not access_token:
                return {
                    "error": "LinkedIn access token not available. Please authenticate first.",
                    "success": False,
                    "auth_url": self._get_auth_url(client_id, redirect_uri)
                }
            
            # Perform the search based on type
            if search_type == "people":
                return self._search_people(api_base_url, access_token, query)
            elif search_type == "companies":
                return self._search_companies(api_base_url, access_token, query)
            else:
                return {
                    "error": f"Unsupported search type: {search_type}. Use 'people' or 'companies'",
                    "success": False
                }
                
        except Exception as e:
            return {
                "error": f"LinkedIn search error: {str(e)}",
                "success": False
            }

    def _get_auth_url(self, client_id: str, redirect_uri: str) -> str:
        """Generate LinkedIn OAuth2 authorization URL"""
        base_url = "https://www.linkedin.com/oauth/v2/authorization"
        params = {
            "response_type": "code",
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "scope": "r_liteprofile r_emailaddress w_member_social",
            "state": hashlib.sha256(f"{client_id}{int(time.time())}".encode()).hexdigest()[:16]
        }
        return f"{base_url}?{urlencode(params)}"

    def _search_people(self, api_base_url: str, access_token: str, query: str) -> Dict[str, Any]:
        """Search for people on LinkedIn"""
        try:
            params = {
                "q": "people",
                "keywords": query,
                "count": 25
            }
            
            url = f"{api_base_url}/peopleSearch"
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
                "X-Restli-Protocol-Version": "2.0.0"
            }
            
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            people = []
            
            for person in data.get("elements", []):
                profile_data = {
                    "id": person.get("id"),
                    "first_name": person.get("firstName"),
                    "last_name": person.get("lastName"),
                    "headline": person.get("headline"),
                    "profile_url": f"https://linkedin.com/in/{person.get('publicIdentifier', '')}" if person.get('publicIdentifier') else None,
                    "location": person.get("geoLocation", {}).get("name"),
                    "industry": person.get("industry")
                }
                people.append(profile_data)
            
            return {
                "people": people,
                "total_found": data.get("paging", {}).get("total", len(people)),
                "success": True
            }
            
        except Exception as e:
            return {"error": f"People search failed: {str(e)}", "success": False}

    def _search_companies(self, api_base_url: str, access_token: str, query: str) -> Dict[str, Any]:
        """Search for companies on LinkedIn"""
        try:
            params = {
                "q": "universalName",
                "keywords": query,
                "count": 10
            }
            
            url = f"{api_base_url}/companies"
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
                "X-Restli-Protocol-Version": "2.0.0"
            }
            
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            companies = []
            
            for company in data.get("values", []):
                company_data = {
                    "id": company.get("id"),
                    "name": company.get("name"),
                    "universal_name": company.get("universalName"),
                    "website_url": company.get("websiteUrl"),
                    "industry": company.get("industries", {}).get("values", [{}])[0].get("name") if company.get("industries") else None,
                    "employee_count_range": company.get("employeeCountRange", {}).get("name"),
                    "description": company.get("description")
                }
                companies.append(company_data)
            
            return {
                "companies": companies,
                "total_found": len(companies),
                "success": True
            }
            
        except Exception as e:
            return {"error": f"Company search failed: {str(e)}", "success": False}


class LinkedInOAuthTool(BaseTool):
    """MCP-enabled LinkedIn OAuth authentication tool"""

    name: str = "LinkedIn OAuth Tool"
    description: str = "Handles LinkedIn OAuth2 authentication flow for API access."

    def _run(self, action: str, **kwargs) -> Dict[str, Any]:
        """
        Handle LinkedIn OAuth operations
        
        Args:
            action: OAuth action ('get_auth_url', 'exchange_code', 'refresh_token')
            **kwargs: Additional parameters for each action
            
        Returns:
            OAuth operation result
        """
        try:
            client_id = os.getenv("LINKEDIN_CLIENT_ID")
            client_secret = os.getenv("LINKEDIN_CLIENT_SECRET")
            redirect_uri = os.getenv("LINKEDIN_REDIRECT_URI", "http://localhost:8000/auth/linkedin/callback")
            
            if not client_id or not client_secret:
                return {"error": "LinkedIn OAuth credentials not configured", "success": False}
            
            if action == "get_auth_url":
                # Generate OAuth authorization URL
                scope = kwargs.get("scope", "r_liteprofile r_emailaddress r_1st_connections_size")
                state = kwargs.get("state", hashlib.md5(str(time.time()).encode()).hexdigest())
                
                params = {
                    "response_type": "code",
                    "client_id": client_id,
                    "redirect_uri": redirect_uri,
                    "state": state,
                    "scope": scope
                }
                
                auth_url = f"https://www.linkedin.com/oauth/v2/authorization?{urlencode(params)}"
                
                return {
                    "auth_url": auth_url,
                    "state": state,
                    "redirect_uri": redirect_uri,
                    "success": True
                }
                
            elif action == "exchange_code":
                # Exchange authorization code for access token
                code = kwargs.get("code")
                if not code:
                    return {"error": "Authorization code required", "success": False}
                
                token_url = "https://www.linkedin.com/oauth/v2/accessToken"
                data = {
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": redirect_uri,
                    "client_id": client_id,
                    "client_secret": client_secret
                }
                
                response = requests.post(token_url, data=data)
                response.raise_for_status()
                
                return {**response.json(), "success": True}
                
            elif action == "refresh_token":
                # Refresh access token
                refresh_token = kwargs.get("refresh_token")
                if not refresh_token:
                    return {"error": "Refresh token required", "success": False}
                
                token_url = "https://www.linkedin.com/oauth/v2/accessToken"
                data = {
                    "grant_type": "refresh_token",
                    "refresh_token": refresh_token,
                    "client_id": client_id,
                    "client_secret": client_secret
                }
                
                response = requests.post(token_url, data=data)
                response.raise_for_status()
                
                return {**response.json(), "success": True}
                
            else:
                return {"error": f"Unknown OAuth action: {action}", "success": False}
                
        except Exception as e:
            return {"error": f"OAuth operation failed: {str(e)}", "success": False}


class EmailVerificationTool(BaseTool):
    """MCP-enabled email verification and generation tool"""

    name: str = "Email Verification Tool"
    description: str = "Verifies email addresses and generates potential email patterns for domains."

    def _run(self, action: str, **kwargs) -> Dict[str, Any]:
        """
        Handle email verification operations
        
        Args:
            action: Action type ('verify', 'generate_patterns', 'find_email')
            **kwargs: Additional parameters
            
        Returns:
            Email operation result
        """
        try:
            if action == "verify":
                email = kwargs.get("email")
                if not email:
                    return {"error": "Email address required", "success": False}
                
                # Basic email validation
                import re
                email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
                is_valid_format = bool(email_pattern.match(email))
                
                # Check if domain has MX record (basic DNS check)
                domain = email.split('@')[1] if '@' in email else None
                has_mx_record = False
                
                if domain:
                    try:
                        import socket
                        socket.getaddrinfo(domain, None)
                        has_mx_record = True
                    except socket.gaierror:
                        has_mx_record = False
                
                return {
                    "email": email,
                    "is_valid_format": is_valid_format,
                    "has_mx_record": has_mx_record,
                    "domain": domain,
                    "deliverability_score": 0.8 if is_valid_format and has_mx_record else 0.3,
                    "success": True
                }
                
            elif action == "find_email":
                # Attempt to find the most likely email for a person at a company
                first_name = kwargs.get("first_name")
                last_name = kwargs.get("last_name")
                company_domain = kwargs.get("company_domain")
                
                if not all([first_name, last_name, company_domain]):
                    return {"error": "First name, last name, and company domain required", "success": False}
                
                # Generate patterns
                patterns_result = self._run("generate_patterns", 
                                          first_name=first_name, 
                                          last_name=last_name, 
                                          domain=company_domain)
                
                if not patterns_result["success"]:
                    return patterns_result
                
                # Score patterns based on common preferences
                pattern_scores = {}
                patterns = patterns_result["email_patterns"]
                
                for i, pattern in enumerate(patterns):
                    # First pattern (first.last) is usually most common
                    base_score = 1.0 - (i * 0.1)  # Decrease score for later patterns
                    
                    # Boost score for common patterns
                    if "." in pattern.split("@")[0]:
                        base_score += 0.2
                    if len(pattern.split("@")[0]) > 3:  # Not just initials
                        base_score += 0.1
                        
                    pattern_scores[pattern] = min(base_score, 1.0)
                
                # Sort by score
                sorted_patterns = sorted(pattern_scores.items(), key=lambda x: x[1], reverse=True)
                
                return {
                    "recommended_email": sorted_patterns[0][0] if sorted_patterns else None,
                    "all_patterns": [{"email": pattern, "confidence": score} for pattern, score in sorted_patterns],
                    "person": f"{first_name} {last_name}",
                    "company_domain": company_domain,
                    "success": True
                }
                
            else:
                return {"error": f"Unknown email action: {action}", "success": False}
                
        except Exception as e:
            return {"error": f"Email operation failed: {str(e)}", "success": False}
        

class DatabaseQueryTool(BaseTool):
    """Tool for querying the database via MCP"""
    
    name: str = "Database Query Tool"
    description: str = "Queries the PostgreSQL database for campaign, lead, and ICP data"
    
    def _run(self, query_type: str, **kwargs) -> Dict[str, Any]:
        """
        Query the database for various data types
        
        Args:
            query_type: Type of query (campaign, leads, icp, etc.)
            **kwargs: Additional parameters for the query
            
        Returns:
            Query results
        """
        try:
            db = next(get_db())
            
            if query_type == "campaign":
                campaign_id = kwargs.get("campaign_id")
                campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
                if campaign:
                    return {
                        "campaign": {
                            "id": campaign.id,
                            "name": campaign.name,
                            "campaign_type": campaign.campaign_type,
                            "status": campaign.status,
                            "max_leads": campaign.max_leads,
                            "leads_found": campaign.leads_found,
                            "leads_qualified": campaign.leads_qualified
                        },
                        "success": True
                    }
                else:
                    return {"error": "Campaign not found", "success": False}
            
            elif query_type == "leads":
                campaign_id = kwargs.get("campaign_id")
                leads = db.query(Lead).filter(Lead.campaign_id == campaign_id).all()
                lead_data = []
                for lead in leads:
                    lead_data.append({
                        "id": lead.id,
                        "contact_name": lead.contact_name,
                        "company_name": lead.company_name,
                        "email": lead.email,
                        "qualification_score": lead.qualification_score,
                        "temperature": lead.temperature,
                        "status": lead.status
                    })
                
                return {
                    "leads": lead_data,
                    "total": len(lead_data),
                    "success": True
                }
            
            elif query_type == "icp":
                icp_id = kwargs.get("icp_id")
                icp = db.query(ICP).filter(ICP.id == icp_id).first()
                if icp:
                    return {
                        "icp": {
                            "id": icp.id,
                            "name": icp.name,
                            "target_type": icp.target_type,
                            "industries": icp.industries,
                            "company_size_min": icp.company_size_min,
                            "company_size_max": icp.company_size_max,
                            "geographic_locations": icp.geographic_locations,
                            "job_titles": icp.job_titles
                        },
                        "success": True
                    }
                else:
                    return {"error": "ICP not found", "success": False}
            
            else:
                return {"error": f"Unknown query type: {query_type}", "success": False}
                
        except Exception as e:
            return {"error": f"Database query failed: {str(e)}", "success": False}
        finally:
            db.close()

class ContentGenerationTool(BaseTool):
    """Tool for generating personalized content using LLMs via MCP"""
    
    name: str = "Content Generation Tool"
    description: str = "Generates personalized email templates, LinkedIn messages, and outreach content"
    
    def _run(self, content_type: str, lead_data: Dict[str, Any], template_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate personalized content for outreach
        
        Args:
            content_type: Type of content (email, linkedin, call_script)
            lead_data: Information about the lead
            template_params: Parameters for content generation
            
        Returns:
            Generated content
        """
        try:
            client = openai.OpenAI(
                api_key=os.getenv("OPENAI_API_KEY"),
                base_url=os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
            )
            
            if content_type == "email":
                prompt = f"""
                Generate a personalized email for the following lead:
                
                Lead Information:
                - Name: {lead_data.get('contact_name', 'Unknown')}
                - Company: {lead_data.get('company_name', 'Unknown')}
                - Job Title: {lead_data.get('job_title', 'Unknown')}
                - Industry: {lead_data.get('industry', 'Unknown')}
                
                Template Parameters:
                - Approach: {template_params.get('approach', 'professional')}
                - Key Pain Points: {template_params.get('pain_points', [])}
                - Value Propositions: {template_params.get('value_props', [])}
                
                Generate:
                1. Subject line (compelling but not spammy)
                2. Email body (personalized, professional, concise)
                3. Call-to-action
                
                Return as JSON with keys: subject, body, cta
                """
                
            elif content_type == "linkedin":
                prompt = f"""
                Generate a personalized LinkedIn connection message for:
                
                Lead: {lead_data.get('contact_name', 'Unknown')} at {lead_data.get('company_name', 'Unknown')}
                
                Keep it under 300 characters, professional, and mention a specific reason for connecting.
                Return as JSON with key: message
                """
                
            elif content_type == "call_script":
                prompt = f"""
                Generate a phone call script for:
                
                Lead: {lead_data.get('contact_name', 'Unknown')} at {lead_data.get('company_name', 'Unknown')}
                
                Include:
                1. Opening introduction
                2. Value proposition
                3. Discovery questions
                4. Next steps
                
                Return as JSON with keys: opening, value_prop, questions, next_steps
                """
            
            else:
                return {"error": f"Unknown content type: {content_type}", "success": False}
            
            response = client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert sales copywriter. Generate compelling, personalized outreach content."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            result = response.choices[0].message.content
            content = json.loads(result)
            content["success"] = True
            return content
            
        except Exception as e:
            return {"error": f"Content generation failed: {str(e)}", "success": False}


class DataAnalysisTool(BaseTool):
    """Tool for performing statistical analysis on campaign data via MCP"""
    
    name: str = "Data Analysis Tool"
    description: str = "Performs statistical analysis on lead and campaign data to identify patterns and insights"
    
    def _run(self, analysis_type: str, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Perform statistical analysis on data
        
        Args:
            analysis_type: Type of analysis (distribution, correlation, trends)
            data: Data to analyze
            
        Returns:
            Analysis results
        """
        try:
            import statistics
            from collections import Counter
            
            if not data:
                return {"error": "No data provided for analysis", "success": False}
            
            if analysis_type == "score_distribution":
                scores = [item.get('qualification_score', 0) for item in data if item.get('qualification_score') is not None]
                if scores:
                    return {
                        "mean_score": statistics.mean(scores),
                        "median_score": statistics.median(scores),
                        "std_dev": statistics.stdev(scores) if len(scores) > 1 else 0,
                        "min_score": min(scores),
                        "max_score": max(scores),
                        "total_leads": len(scores),
                        "success": True
                    }
                else:
                    return {"error": "No valid scores found", "success": False}
            
            elif analysis_type == "temperature_distribution":
                temperatures = [item.get('temperature') for item in data if item.get('temperature')]
                temp_counts = Counter(temperatures)
                return {
                    "distribution": dict(temp_counts),
                    "total": len(temperatures),
                    "success": True
                }
            
            elif analysis_type == "industry_analysis":
                industries = [item.get('industry') for item in data if item.get('industry')]
                industry_counts = Counter(industries)
                return {
                    "top_industries": dict(industry_counts.most_common(10)),
                    "total_industries": len(set(industries)),
                    "success": True
                }
            
            else:
                return {"error": f"Unknown analysis type: {analysis_type}", "success": False}
                
        except Exception as e:
            return {"error": f"Data analysis failed: {str(e)}", "success": False}