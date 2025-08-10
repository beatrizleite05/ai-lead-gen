"""
Data Scraper Agent

This agent specializes in efficiently and reliably collecting raw lead data from various 
web sources based on structured ICP criteria, using enhanced CrewAI built-in tools.
"""

from crewai import Agent, Task
from typing import Dict, Any, List
from .crewai_tools import toolkit

class DataScraper:
    """
    Enhanced Data Scraper Agent using CrewAI built-in tools
    """

    def __init__(self):
        # Get enhanced tools from the toolkit
        self.tools = toolkit.get_data_scraper_tools()

        self.agent = Agent(
            role="Data Scraper",
            goal="""To efficiently and reliably collect raw lead data from various
            web sources based on the structured ICP criteria, ensuring high data volume and quality.
            Use built-in CrewAI tools for better performance, caching, and error handling.
            """,
            backstory="""I am a master of web data extraction, equipped with the latest CrewAI tools 
            for seamless web scraping. I can scrape entire websites or specific elements, search across 
            multiple platforms, and leverage advanced search capabilities through SerperDev. My toolkit 
            includes intelligent caching and error handling, making me highly efficient at gathering 
            vast amounts of information while adhering to ethical scraping practices and rate limits. 
            I dynamically adjust my scraping strategies based on website structures and data requirements.""",
            tools=self.tools,
            verbose=True,
            allow_delegation=False
        )

    def create_scraping_task(self, search_parameters: Dict[str, Any], campaign_id: int) -> Task:
        """
        Create a task for executing targeted web scraping
        
        Args:
            search_parameters: Search parameters from ICP Analyst
            campaign_id: ID of the campaign
            
        Returns:
            CrewAI Task for web scraping
        """
        
        task_description = f"""
        Execute targeted web scraping using enhanced CrewAI tools based on these search parameters:
        
        Search Parameters: {search_parameters}
        Campaign ID: {campaign_id}
        
        Your enhanced scraping tasks:
        1. Use ScrapeWebsiteTool for comprehensive website data collection
        2. Use ScrapeElementFromWebsiteTool for targeted element extraction
        3. Leverage WebsiteSearchTool for content-specific searches
        4. Utilize SerperDevTool for broader web search and discovery
        5. Apply llm_interpretation tool for intelligent data extraction
        6. Store results using database tools for persistence
        
        Tools available to you:
        - ScrapeWebsiteTool: Full website scraping with intelligent parsing
        - ScrapeElementFromWebsiteTool: Extract specific page elements
        - WebsiteSearchTool: RAG-enabled website content search
        - SerperDevTool: Google search API for discovery (if configured)
        - llm_interpretation_tool: AI-powered data interpretation
        - PGSearchTool: Database search and storage (if configured)
        
        Focus on collecting:
        - Company names and websites
        - Basic contact information
        - Industry indicators
        - Company size indicators
        - Location information
        - Social media profiles
        - Any other relevant data points from the ICP
        
        Enhanced capabilities:
        - Intelligent caching to avoid redundant requests
        - Built-in error handling and retry mechanisms
        - Automatic rate limiting and ethical scraping
        - Advanced data extraction using AI interpretation
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Enhanced scraping results including:
            1. Comprehensive lead data extracted using AI-powered tools
            2. Intelligent data quality assessment and automated cleaning
            3. Detailed scraping statistics with success rates and performance metrics
            4. Source attribution with confidence scores for each lead
            5. AI-generated recommendations for additional scraping targets
            6. Normalized data ready for enrichment with built-in caching benefits"""
        )
    
    def create_data_normalization_task(self, raw_scraped_data: List[Dict[str, Any]]) -> Task:
        """
        Create a task for normalizing and cleaning scraped data
        
        Args:
            raw_scraped_data: Raw data from scraping operations
            
        Returns:
            CrewAI Task for data normalization
        """
        
        task_description = f"""
        Normalize and clean the following raw scraped data:
        
        Raw Data Count: {len(raw_scraped_data)} records
        
        Your normalization tasks:
        1. Standardize company names and remove duplicates
        2. Validate and format contact information (emails, phones)
        3. Normalize industry classifications
        4. Standardize location formats
        5. Extract and structure website information
        6. Identify and merge duplicate entries
        7. Flag incomplete or low-quality records
        8. Create confidence scores for data quality
        
        Data quality requirements:
        - Valid email formats
        - Consistent company name formatting
        - Standardized location formats
        - Industry classification alignment
        - Minimum required fields present
        
        Use the LLM Interpretation Tool to help with:
        - Industry classification
        - Company name standardization
        - Data validation and quality assessment
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Normalized dataset including:
            1. Clean, standardized lead records
            2. Data quality scores for each record
            3. Duplicate detection and merge results
            4. Validation report with flagged issues
            5. Statistics on data completeness and quality
            6. Recommendations for data enrichment needs"""
        )
    
    def create_source_diversification_task(self, initial_results: Dict[str, Any], search_parameters: Dict[str, Any]) -> Task:
        """
        Create a task for diversifying data sources to improve lead volume
        
        Args:
            initial_results: Results from initial scraping
            search_parameters: Original search parameters
            
        Returns:
            CrewAI Task for source diversification
        """
        
        task_description = f"""
        Diversify data sources to improve lead volume and quality:
        
        Initial Results: {initial_results}
        Search Parameters: {search_parameters}
        
        Your diversification tasks:
        1. Analyze initial scraping performance and identify gaps
        2. Research additional relevant data sources
        3. Adapt search parameters for different platforms
        4. Execute scraping on alternative sources
        5. Compare data quality across different sources
        6. Optimize scraping strategies based on performance
        
        Consider these additional sources:
        - Industry-specific directories
        - Professional association websites
        - Company listing platforms
        - Social media platforms
        - News and press release sites
        - Government databases (if applicable)
        
        For each new source:
        - Assess data quality and relevance
        - Adapt extraction patterns
        - Monitor success rates
        - Ensure compliance with terms of service
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Source diversification results including:
            1. Analysis of initial scraping performance gaps
            2. List of additional sources identified and tested
            3. Comparative analysis of data quality by source
            4. Optimized scraping strategies for each source
            5. Expanded dataset with improved coverage
            6. Recommendations for ongoing source monitoring"""
        )
    
    def create_quality_assessment_task(self, scraped_data: List[Dict[str, Any]], icp_criteria: Dict[str, Any]) -> Task:
        """
        Create a task for assessing scraped data quality against ICP criteria
        
        Args:
            scraped_data: Normalized scraped data
            icp_criteria: Original ICP criteria for comparison
            
        Returns:
            CrewAI Task for quality assessment
        """
        
        task_description = f"""
        Assess the quality of scraped data against ICP criteria:
        
        Scraped Data Count: {len(scraped_data)} records
        ICP Criteria: {icp_criteria}
        
        Your quality assessment tasks:
        1. Compare scraped data against ICP requirements
        2. Calculate alignment scores for each lead
        3. Identify data completeness gaps
        4. Assess geographic and industry distribution
        5. Evaluate contact information quality
        6. Flag potential data quality issues
        7. Recommend data enrichment priorities
        
        Quality metrics to evaluate:
        - ICP alignment percentage
        - Data completeness scores
        - Contact information validity
        - Geographic distribution match
        - Industry relevance scores
        - Duplicate detection accuracy
        
        Provide recommendations for:
        - Additional scraping targets
        - Data enrichment needs
        - Quality improvement strategies
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Quality assessment report including:
            1. Overall data quality score and ICP alignment
            2. Detailed quality metrics for each data field
            3. Geographic and industry distribution analysis
            4. Contact information validity assessment
            5. Identified data gaps and enrichment needs
            6. Recommendations for improving data quality
            7. Prioritized list of leads ready for further processing"""
        )