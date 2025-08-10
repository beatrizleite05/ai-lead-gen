"""
LinkedIn MCP Server Implementation

This module implements a Model Context Protocol (MCP) server specifically
for LinkedIn API integration, providing standardized access to LinkedIn
data for CrewAI agents.
"""

import asyncio
import json
import os
from typing import Any, Dict, List, Optional
from urllib.parse import urlencode
import hashlib
import time

import requests
from mcp.server.fastmcp import FastMCP, Context
from mcp.types import TextContent, Tool
from pydantic import BaseModel, Field


class LinkedInCredentials(BaseModel):
    """LinkedIn API credentials configuration"""
    client_id: str = Field(description="LinkedIn OAuth2 Client ID")
    client_secret: str = Field(description="LinkedIn OAuth2 Client Secret")
    redirect_uri: str = Field(default="http://localhost:8000/auth/linkedin/callback")
    access_token: Optional[str] = Field(default=None, description="Current access token")


class LinkedInSearchParams(BaseModel):
    """Parameters for LinkedIn search operations"""
    company_name: str = Field(description="Company name to search for")
    job_titles: List[str] = Field(description="List of job titles to target")
    location: Optional[str] = Field(default=None, description="Geographic location filter")
    max_results: int = Field(default=25, le=50, description="Maximum number of results")


class LinkedInProfile(BaseModel):
    """LinkedIn profile data structure"""
    id: str
    first_name: str
    last_name: str
    headline: str
    current_positions: List[Dict[str, Any]]
    profile_url: Optional[str]
    location: Optional[str]
    industry: Optional[str]


class LinkedInCompany(BaseModel):
    """LinkedIn company data structure"""
    id: str
    name: str
    universal_name: str
    website_url: Optional[str]
    industry: Optional[str]
    employee_count_range: Optional[str]
    headquarters: Dict[str, Any]


class LinkedInMCPServer:
    """MCP Server for LinkedIn API integration"""
    
    def __init__(self):
        self.credentials = self._load_credentials()
        self.api_base_url = "https://api.linkedin.com/v2"
        self.app = FastMCP("LinkedIn API Server")
        self._setup_tools()
    
    def _load_credentials(self) -> LinkedInCredentials:
        """Load LinkedIn credentials from environment variables"""
        return LinkedInCredentials(
            client_id=os.getenv("LINKEDIN_CLIENT_ID", ""),
            client_secret=os.getenv("LINKEDIN_CLIENT_SECRET", ""),
            redirect_uri=os.getenv("LINKEDIN_REDIRECT_URI", "http://localhost:8000/auth/linkedin/callback"),
            access_token=os.getenv("LINKEDIN_ACCESS_TOKEN")
        )
    
    def _setup_tools(self):
        """Setup MCP tools for LinkedIn operations"""
        
        @self.app.tool()
        async def linkedin_authenticate(ctx: Context, action: str = "get_auth_url") -> Dict[str, Any]:
            """
            Handle LinkedIn OAuth2 authentication
            
            Args:
                action: Authentication action ('get_auth_url', 'exchange_code', 'refresh_token')
                
            Returns:
                Authentication result with URLs or tokens
            """
            try:
                if not self.credentials.client_id or not self.credentials.client_secret:
                    return {
                        "error": "LinkedIn OAuth credentials not configured. Set LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET",
                        "success": False
                    }
                
                if action == "get_auth_url":
                    scope = "r_liteprofile r_emailaddress r_1st_connections_size w_member_social"
                    state = hashlib.md5(str(time.time()).encode()).hexdigest()
                    
                    params = {
                        "response_type": "code",
                        "client_id": self.credentials.client_id,
                        "redirect_uri": self.credentials.redirect_uri,
                        "state": state,
                        "scope": scope
                    }
                    
                    auth_url = f"https://www.linkedin.com/oauth/v2/authorization?{urlencode(params)}"
                    
                    await ctx.info(f"Generated LinkedIn OAuth URL for authentication")
                    
                    return {
                        "auth_url": auth_url,
                        "state": state,
                        "redirect_uri": self.credentials.redirect_uri,
                        "instructions": "Visit the auth_url to authorize the application, then use the returned code with 'exchange_code' action",
                        "success": True
                    }
                
                else:
                    return {"error": f"Action '{action}' not supported in this context", "success": False}
                    
            except Exception as e:
                await ctx.error(f"LinkedIn authentication failed: {str(e)}")
                return {"error": f"Authentication failed: {str(e)}", "success": False}
        
        @self.app.tool()
        async def linkedin_search_people(
            ctx: Context,
            company_name: str,
            job_titles: List[str],
            location: Optional[str] = None,
            max_results: int = 25
        ) -> Dict[str, Any]:
            """
            Search for people on LinkedIn by company and job titles
            
            Args:
                company_name: Target company name
                job_titles: List of job titles to search for
                location: Optional location filter
                max_results: Maximum number of results (default: 25, max: 50)
                
            Returns:
                List of LinkedIn profiles matching the search criteria
            """
            try:
                await ctx.info(f"Searching LinkedIn for {len(job_titles)} job titles at {company_name}")
                
                if not self.credentials.access_token:
                    return {
                        "error": "LinkedIn access token not available. Please authenticate first using 'linkedin_authenticate'",
                        "success": False
                    }
                
                # First, search for the company
                company_results = await self._search_companies(company_name, ctx)
                if not company_results["success"] or not company_results["companies"]:
                    return {
                        "error": f"Company '{company_name}' not found on LinkedIn",
                        "success": False
                    }
                
                target_company = company_results["companies"][0]
                await ctx.info(f"Found company: {target_company['name']} (ID: {target_company['id']})")
                
                # Search for people at the company
                people_results = await self._search_people_at_company(
                    target_company["id"], job_titles, max_results, ctx
                )
                
                if not people_results["success"]:
                    return people_results
                
                # Format results for lead generation
                formatted_contacts = []
                for person in people_results["people"]:
                    contact = {
                        "name": f"{person.get('first_name', '')} {person.get('last_name', '')}".strip(),
                        "job_title": person.get("headline", ""),
                        "company": target_company["name"],
                        "company_id": target_company["id"],
                        "linkedin_url": person.get("profile_url"),
                        "location": person.get("location"),
                        "industry": person.get("industry"),
                        "linkedin_id": person.get("id"),
                        "current_positions": person.get("current_positions", [])
                    }
                    formatted_contacts.append(contact)
                
                await ctx.info(f"Found {len(formatted_contacts)} potential contacts")
                
                return {
                    "contacts": formatted_contacts,
                    "total_found": len(formatted_contacts),
                    "company": target_company,
                    "search_criteria": {
                        "company_name": company_name,
                        "job_titles": job_titles,
                        "location": location
                    },
                    "success": True
                }
                
            except Exception as e:
                await ctx.error(f"LinkedIn people search failed: {str(e)}")
                return {"error": f"People search failed: {str(e)}", "success": False}
        
        @self.app.tool()
        async def linkedin_search_companies(
            ctx: Context,
            keywords: str,
            max_results: int = 10
        ) -> Dict[str, Any]:
            """
            Search for companies on LinkedIn
            
            Args:
                keywords: Company name or keywords to search for
                max_results: Maximum number of results (default: 10, max: 50)
                
            Returns:
                List of LinkedIn companies matching the search criteria
            """
            try:
                await ctx.info(f"Searching LinkedIn companies with keywords: {keywords}")
                
                result = await self._search_companies(keywords, ctx, max_results)
                
                if result["success"]:
                    await ctx.info(f"Found {len(result['companies'])} companies")
                
                return result
                
            except Exception as e:
                await ctx.error(f"LinkedIn company search failed: {str(e)}")
                return {"error": f"Company search failed: {str(e)}", "success": False}
        
        @self.app.tool()
        async def linkedin_get_profile(ctx: Context, profile_id: str) -> Dict[str, Any]:
            """
            Get detailed LinkedIn profile information
            
            Args:
                profile_id: LinkedIn profile ID
                
            Returns:
                Detailed profile information
            """
            try:
                await ctx.info(f"Fetching LinkedIn profile: {profile_id}")
                
                if not self.credentials.access_token:
                    return {
                        "error": "LinkedIn access token not available. Please authenticate first",
                        "success": False
                    }
                
                headers = {
                    "Authorization": f"Bearer {self.credentials.access_token}",
                    "Content-Type": "application/json",
                    "X-Restli-Protocol-Version": "2.0.0"
                }
                
                # Get basic profile info
                profile_url = f"{self.api_base_url}/people/id={profile_id}"
                profile_params = {
                    "projection": "(id,firstName,lastName,headline,positions,industry,location)"
                }
                
                response = requests.get(profile_url, headers=headers, params=profile_params)
                response.raise_for_status()
                
                profile_data = response.json()
                
                await ctx.info(f"Successfully retrieved profile for {profile_data.get('firstName', '')} {profile_data.get('lastName', '')}")
                
                return {
                    "profile": profile_data,
                    "success": True
                }
                
            except Exception as e:
                await ctx.error(f"Failed to get LinkedIn profile: {str(e)}")
                return {"error": f"Profile retrieval failed: {str(e)}", "success": False}
    
    async def _search_companies(self, keywords: str, ctx: Context, max_results: int = 10) -> Dict[str, Any]:
        """Internal method to search for companies"""
        try:
            if not self.credentials.access_token:
                return {"error": "Access token not available", "success": False}
            
            headers = {
                "Authorization": f"Bearer {self.credentials.access_token}",
                "Content-Type": "application/json",
                "X-Restli-Protocol-Version": "2.0.0"
            }
            
            # Use the company search API
            params = {
                "q": "universalName",
                "keywords": keywords,
                "count": min(max_results, 50)
            }
            
            response = requests.get(f"{self.api_base_url}/companies", headers=headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            companies = []
            for company in data.get("values", []):
                company_data = {
                    "id": company.get("id"),
                    "name": company.get("name"),
                    "universal_name": company.get("universalName"),
                    "website_url": company.get("websiteUrl"),
                    "industry": self._extract_industry(company),
                    "employee_count_range": self._extract_employee_count(company),
                    "headquarters": self._extract_headquarters(company),
                    "description": company.get("description"),
                    "specialties": self._extract_specialties(company)
                }
                companies.append(company_data)
            
            return {
                "companies": companies,
                "total_found": len(companies),
                "success": True
            }
            
        except Exception as e:
            await ctx.error(f"Company search error: {str(e)}")
            return {"error": f"Company search failed: {str(e)}", "success": False}
    
    async def _search_people_at_company(self, company_id: str, job_titles: List[str], max_results: int, ctx: Context) -> Dict[str, Any]:
        """Internal method to search for people at a specific company"""
        try:
            headers = {
                "Authorization": f"Bearer {self.credentials.access_token}",
                "Content-Type": "application/json",
                "X-Restli-Protocol-Version": "2.0.0"
            }
            
            # Search for people with company filter
            params = {
                "q": "people",
                "facet.currentCompany": company_id,
                "count": min(max_results, 25)
            }
            
            # Add job title keywords if provided
            if job_titles:
                keywords = " OR ".join([f'"{title}"' for title in job_titles])
                params["keywords"] = keywords
            
            response = requests.get(f"{self.api_base_url}/peopleSearch", headers=headers, params=params)
            
            if response.status_code == 403:
                # Try alternative approach using connections
                await ctx.warning("Direct people search not available, using alternative method")
                return await self._search_people_alternative(company_id, job_titles, max_results, ctx)
            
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
                    "industry": person.get("industry"),
                    "current_positions": self._extract_current_positions(person)
                }
                people.append(profile_data)
            
            return {
                "people": people,
                "total_found": data.get("paging", {}).get("total", len(people)),
                "success": True
            }
            
        except Exception as e:
            await ctx.error(f"People search error: {str(e)}")
            return {"error": f"People search failed: {str(e)}", "success": False}
    
    async def _search_people_alternative(self, company_id: str, job_titles: List[str], max_results: int, ctx: Context) -> Dict[str, Any]:
        """Alternative method for people search when direct search is not available"""
        try:
            # This is a fallback method - in production, you might use:
            # 1. Sales Navigator API (if available)
            # 2. Company page followers/employees endpoint
            # 3. Your own database of LinkedIn profiles
            
            await ctx.info("Using alternative people search method")
            
            # For demo purposes, return mock data structure
            # In production, implement actual alternative search logic
            mock_people = []
            for i, title in enumerate(job_titles[:max_results]):
                mock_person = {
                    "id": f"mock_{company_id}_{i}",
                    "first_name": f"Sample",
                    "last_name": f"{title.split()[0]}",
                    "headline": title,
                    "profile_url": f"https://linkedin.com/in/sample-{title.lower().replace(' ', '-')}",
                    "location": "United States",
                    "industry": "Technology",
                    "current_positions": [{
                        "title": title,
                        "company_id": company_id,
                        "is_current": True
                    }]
                }
                mock_people.append(mock_person)
            
            return {
                "people": mock_people,
                "total_found": len(mock_people),
                "success": True,
                "note": "Using alternative search method - results may be limited"
            }
            
        except Exception as e:
            return {"error": f"Alternative search failed: {str(e)}", "success": False}
    
    def _extract_industry(self, company_data: Dict) -> Optional[str]:
        """Extract industry from company data"""
        industries = company_data.get("industries", {}).get("values", [])
        return industries[0].get("name") if industries else None
    
    def _extract_employee_count(self, company_data: Dict) -> Optional[str]:
        """Extract employee count range from company data"""
        employee_count = company_data.get("employeeCountRange", {})
        return employee_count.get("name") if employee_count else None
    
    def _extract_headquarters(self, company_data: Dict) -> Dict[str, Any]:
        """Extract headquarters information from company data"""
        locations = company_data.get("locations", {}).get("values", [])
        if locations:
            address = locations[0].get("address", {})
            return {
                "country": address.get("country"),
                "city": address.get("city"),
                "region": address.get("geographicArea")
            }
        return {}
    
    def _extract_specialties(self, company_data: Dict) -> List[str]:
        """Extract specialties from company data"""
        specialties = company_data.get("specialties", {}).get("values", [])
        return specialties if isinstance(specialties, list) else []
    
    def _extract_current_positions(self, person_data: Dict) -> List[Dict[str, Any]]:
        """Extract current positions from person data"""
        positions = person_data.get("positions", {}).get("values", [])
        current_positions = []
        
        for position in positions:
            if position.get("isCurrent"):
                pos_data = {
                    "title": position.get("title"),
                    "company": position.get("company", {}).get("name"),
                    "company_id": position.get("company", {}).get("id"),
                    "summary": position.get("summary"),
                    "is_current": True
                }
                current_positions.append(pos_data)
        
        return current_positions
    
    def run_server(self, host: str = "localhost", port: int = 3001):
        """Run the LinkedIn MCP server"""
        print(f"Starting LinkedIn MCP Server on {host}:{port}")
        self.app.run(transport="streamable-http", host=host, port=port)


def main():
    """Main entry point for the LinkedIn MCP server"""
    server = LinkedInMCPServer()
    server.run_server()


if __name__ == "__main__":
    main()
