"""
ICP Analyst Agent

This agent specializes in interpreting and structuring user-defined Ideal Customer
Profiles (ICPs) into actionable, machine-readable criteria for lead generation.
"""

from crewai import Agent, Task
from typing import List, Dict, Any
from .tools import LLMInterpretationTool, DatabaseQueryTool

class ICPAnalyst():
    """
    ICP Analyst Agent for interpreting and structuring Ideal Customer Profiles.
    """

    def __init__(self):
        self.llm_tool = LLMInterpretationTool()
        self.db_tool = DatabaseQueryTool()

        self.agent = Agent(
            role="ICP Analyst",
            goal="To accurately interpret and structure user-defined Ideal Customer Profiles (ICPs) into actionable, machine-readable criteria for lead generation.",
            backstory="""As an expert in market research and data structuring, 
            I excel at transforming vague business requirements into precise, quantifiable data points. My mission is
            to ensure that every lead generation campaign starts with a crystal-clear understanding of the target audience, wether it's a B2B company
            or a B2C consumer. I am meticulous in identifying key attributes like industry, company size, revenue, demographics,
            and interests, ensuring that the subsequent lead discovery and qualification processes are highly targeted and efficient.""",
            tools=[self.llm_tool, self.db_tool],
            verbose=True,
            allow_delegation=False
        )

    def create_analysis_task(self, icp_description: str, campaign_type: str) -> Task:
        """
        Create a task for analyzing and structuring an ICP
        
        Args:
            icp_description: Natural language description of the ICP
            campaign_type: Type of campaign (B2B or B2C)
            
        Returns:
            CrewAI Task for ICP analysis
        """

        if campaign_type.lower() == "b2b":
            extraction_schema = {
                "target_type": "b2b",
                "industries": ["list of relevant industries"],
                "company_size_min": "minimum number of employees",
                "company_size_max": "maximum number of employees", 
                "company_revenue_min": "minimum annual revenue in USD",
                "company_revenue_max": "maximum annual revenue in USD",
                "job_titles": ["list of target job titles/roles"],
                "technologies": ["list of technologies they might use"],
                "geographic_locations": ["list of countries/regions"],
                "keywords": ["list of relevant keywords for searching"],
                "exclude_keywords": ["list of keywords to exclude"],
                "additional_criteria": "any other specific requirements"
            }
        else:  # B2C
            extraction_schema = {
                "target_type": "b2c",
                "age_min": "minimum age",
                "age_max": "maximum age",
                "income_min": "minimum annual income in USD",
                "income_max": "maximum annual income in USD",
                "interests": ["list of interests and hobbies"],
                "demographics": {
                    "gender": "target gender if specified",
                    "education_level": "education level",
                    "occupation": "occupation or job type",
                    "family_status": "family status if relevant"
                },
                "geographic_locations": ["list of countries/regions"],
                "keywords": ["list of relevant keywords for searching"],
                "exclude_keywords": ["list of keywords to exclude"],
                "additional_criteria": "any other specific requirements"
            }

        task_description = f"""
        Analyze the following ICP description and extract structured data:

        ICP Description: {icp_description}
        Campaign Type: {campaign_type}

        Your tasks:
        1. Use the LLM Interpretation Tool to extract structured data from the ICP description
        2. Validate that all extracted criteria are realistic and actionable
        3. Generate optimized search parameters for web scraping
        4. Identify any ambiguities or missing information that might affect campaign success
        5. Provide recommendations for improving the ICP if needed
        
        Return a comprehensive analysis including:
        - Structured ICP data in JSON format
        - Search parameters for lead discovery
        - Validation notes and recommendations
        - Confidence score for the ICP clarity (0-1)
        """

        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""A comprehensive ICP analysis containing:
            1. Structured ICP data in JSON format matching the schema
            2. Optimized search parameters for lead discovery
            3. Validation notes highlighting any issues or ambiguities
            4. Recommendations for ICP improvement
            5. Confidence score (0-1) indicating ICP clarity and completeness
        """
        )

    def create_validation_task(self, structured_icp: Dict[str, Any]) -> Task:
        """
        Create a task for validating a structured ICP
        
        Args:
            structured_icp: Previously structured ICP data
            
        Returns:
            CrewAI Task for ICP validation
        """
        
        task_description = f"""
        Validate the following structured ICP data for completeness and accuracy:
        
        Structured ICP: {structured_icp}
        
        Your validation tasks:
        1. Check that all required fields are present and valid
        2. Verify that numeric ranges are logical (min < max)
        3. Ensure geographic locations are properly formatted
        4. Validate that industries and job titles are standard terms
        5. Check for potential conflicts or contradictions in criteria
        6. Assess the specificity level - too broad or too narrow
        
        Provide detailed feedback on:
        - Missing or invalid data points
        - Logical inconsistencies
        - Recommendations for optimization
        - Expected lead volume based on criteria
        """

    def create_search_parameters_task(self, validated_icp: Dict[str, Any]) -> Task:
        """
        Create a task for generating search parameters from validated ICP
        
        Args:
            validated_icp: Validated ICP data
            
        Returns:
            CrewAI Task for search parameter generation
        """
        
        task_description = f"""
        Generate optimized search parameters for lead discovery based on this validated ICP:
        
        Validated ICP: {validated_icp}
        
        Your tasks:
        1. Create search queries for different platforms (LinkedIn, company directories, etc.)
        2. Define scraping targets and data extraction patterns
        3. Set up filtering criteria for lead qualification
        4. Establish priority levels for different search sources
        5. Create fallback strategies for low-yield searches
        
        Generate:
        - Platform-specific search queries
        - URL patterns for targeted scraping
        - Data extraction schemas
        - Quality filters and thresholds
        - Search strategy recommendations
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Comprehensive search parameters including:
            1. Platform-specific search queries (LinkedIn, Google, directories)
            2. Target URL patterns and scraping strategies
            3. Data extraction schemas for each source
            4. Lead filtering and qualification criteria
            5. Search prioritization and fallback strategies
            6. Expected data quality and volume estimates"""
        )
