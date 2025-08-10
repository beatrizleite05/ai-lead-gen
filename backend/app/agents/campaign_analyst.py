"""
Campaign Analyst Agent

This agent specialized in synthesing all campaign data into comprehensive,
insightful reports that highlight performance, identify trends, and provide
actionable recommendations for optimization.
"""

from crewai import Agent, Task
from typing import Dict, Any, List
from .tools import DataAnalysisTool, LLMInterpretationTool, DatabaseQueryTool

class CampaignAnalyst:
    """
    Campaign Analyst Agent for generating comprehensive campaign reports and insights
    """

    def __init__(self):
        self.analysis_tool = DataAnalysisTool()
        self.llm_tool = LLMInterpretationTool()
        self.db_tool = DatabaseQueryTool()

        self.agent = Agent(
            role="Campaign Analyst",
            goal="""To synthesize campaign data into comprehensive, insightful reports that highlight
            performance, identify trends, and provide actionable recommendations for optimization""",
            backstory="""I am a data-driven storyteller, transforming raw campaign metrics into compelling
            narratives that inform strategic decisions. My analytical skills allow me to identify key 
            performance indicators, uncover hidden patterns, and translate complex data into clear, 
            actionable insights. I am dedicated to providing stakeholders with a holistic view of campaign 
            effectiveness, empowering them to make informed adjustments and maximize ROI. I am proficient 
            in data visualization and executive summary creation.""",
            tools=[self.analysis_tool, self.llm_tool, self.db_tool],
            verbose=True,
            allow_delegation=False
        )

    def create_data_collection_task(self, campaign_id: int) -> Task:
        """
        Create a task for collecting and aggregating all campaign data
        
        Args:
            campaign_id: ID of the campaign to analyze
            
        Returns:
            CrewAI Task for data collection
        """
        
        task_description = f"""
        Collect and aggregate all data related to campaign {campaign_id}:
        
        Your data collection tasks:
        1. Retrieve campaign configuration and objectives
        2. Gather all lead data with qualification scores and temperatures
        3. Collect ICP criteria and targeting parameters
        4. Aggregate outreach strategies and action plans
        5. Compile performance metrics and statistics
        6. Gather timing and execution data
        
        Data sources to collect from:
        - Campaign configuration and settings
        - ICP definition and criteria
        - Lead discovery and scraping results
        - Contact enrichment and validation data
        - Lead qualification scores and reasoning
        - Outreach strategies and action plans
        - Performance metrics and KPIs
        
        Use Database Query Tool to retrieve:
        - Campaign details and configuration
        - Complete lead dataset with all attributes
        - ICP criteria and targeting parameters
        
        Organize data into categories:
        - Campaign overview and objectives
        - Lead generation performance
        - Lead quality and qualification results
        - Outreach strategy effectiveness
        - Data source performance
        - Timeline and execution metrics
        
        Data quality assessment:
        - Completeness of data collection
        - Accuracy and consistency checks
        - Identification of missing or incomplete data
        - Data validation and verification
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Comprehensive data collection results including:
            1. Complete campaign configuration and objectives
            2. Full lead dataset with all qualification and enrichment data
            3. ICP criteria and targeting parameters
            4. Outreach strategies and action plans
            5. Performance metrics and execution timeline
            6. Data quality assessment and validation results
            7. Organized data structure ready for analysis"""
        )

    def create_insights_generation_task(self, performance_data: Dict[str, Any], campaign_objectives: Dict[str, Any]) -> Task:
        """
        Create a task for generating strategic insights and recommendations
        
        Args:
            performance_data: Analyzed performance metrics
            campaign_objectives: Original campaign objectives
            
        Returns:
            CrewAI Task for insights generation
        """
        
        task_description = f"""
        Generate strategic insights and actionable recommendations:
        
        Performance Data: {performance_data}
        Campaign Objectives: {campaign_objectives}
        
        Your insights generation tasks:
        1. Identify key success factors and performance drivers
        2. Analyze gaps between objectives and actual results
        3. Uncover hidden patterns and correlations
        4. Generate strategic recommendations for optimization
        5. Identify opportunities for future campaigns
        6. Provide tactical guidance for immediate improvements
        
        Insight areas to explore:
        
        Success Factor Analysis:
        - Characteristics of high-performing leads
        - Most effective data sources and channels
        - Optimal ICP criteria and targeting
        - Best-performing geographic and industry segments
        - Quality indicators and predictive factors
        
        Gap Analysis:
        - Volume shortfalls and their causes
        - Quality gaps and improvement opportunities
        - Process inefficiencies and bottlenecks
        - Data quality issues and their impact
        - Resource allocation and optimization needs
        
        Pattern Recognition:
        - Lead quality patterns by source and criteria
        - Geographic and industry performance correlations
        - Timing and seasonal impact factors
        - Data completeness impact on qualification
        - Outreach strategy effectiveness patterns
        
        Use LLM Interpretation Tool to:
        - Analyze qualitative patterns in lead data
        - Generate insights from performance correlations
        - Identify strategic opportunities and threats
        - Formulate actionable recommendations
        
        Strategic recommendations to provide:
        - ICP refinement and optimization strategies
        - Data source prioritization and expansion
        - Process improvements and efficiency gains
        - Quality enhancement initiatives
        - Resource allocation optimization
        - Future campaign planning guidance
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Strategic insights and recommendations including:
            1. Key success factors and performance drivers identified
            2. Gap analysis with specific improvement opportunities
            3. Hidden patterns and correlations uncovered
            4. Strategic recommendations for campaign optimization
            5. Tactical guidance for immediate improvements
            6. Future campaign planning and strategy guidance
            7. Resource allocation and process optimization recommendations"""
        )
    
    def create_report_compilation_task(self, analysis_results: Dict[str, Any], insights: Dict[str, Any]) -> Task:
        """
        Create a task for compiling the comprehensive campaign report
        
        Args:
            analysis_results: Performance analysis results
            insights: Generated insights and recommendations
            
        Returns:
            CrewAI Task for report compilation
        """
        
        task_description = f"""
        Compile a comprehensive campaign report with all analysis and insights:
        
        Analysis Results: {analysis_results}
        Strategic Insights: {insights}
        
        Your report compilation tasks:
        1. Create executive summary with key findings
        2. Organize performance metrics and visualizations
        3. Present insights and recommendations clearly
        4. Provide actionable next steps and priorities
        5. Include supporting data and detailed analysis
        6. Format for executive and operational audiences
        
        Report structure to create:
        
        Executive Summary:
        - Campaign overview and objectives
        - Key performance highlights
        - Major findings and insights
        - Critical recommendations
        - Success metrics and ROI assessment
        
        Performance Dashboard:
        - Lead generation metrics and KPIs
        - Quality distribution and scoring analysis
        - Data source effectiveness comparison
        - Geographic and industry performance
        - Timeline and execution efficiency
        
        Detailed Analysis:
        - Lead qualification deep dive
        - ICP effectiveness assessment
        - Data quality and completeness analysis
        - Outreach strategy evaluation
        - Process performance review
        
        Strategic Insights:
        - Success factor identification
        - Performance pattern analysis
        - Opportunity and threat assessment
        - Competitive positioning insights
        - Market timing and trend analysis
        
        Recommendations:
        - Immediate action items (next 30 days)
        - Short-term optimizations (next 90 days)
        - Long-term strategic initiatives (6+ months)
        - Resource allocation guidance
        - Process improvement priorities
        
        Next Steps:
        - Prioritized action plan
        - Resource requirements and timeline
        - Success metrics and tracking
        - Follow-up and monitoring plan
        - Future campaign planning guidance
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Comprehensive campaign report including:
            1. Executive summary with key findings and recommendations
            2. Performance dashboard with all metrics and KPIs
            3. Detailed analysis of all campaign components
            4. Strategic insights and pattern analysis
            5. Prioritized recommendations with timelines
            6. Actionable next steps and implementation guidance
            7. Professional formatting suitable for stakeholder presentation"""
        )

    def create_benchmarking_task(self, current_campaign: Dict[str, Any], historical_campaigns: List[Dict[str, Any]] = None) -> Task:
        """
        Create a task for benchmarking campaign performance
        
        Args:
            current_campaign: Current campaign data and results
            historical_campaigns: Historical campaign data for comparison
            
        Returns:
            CrewAI Task for benchmarking analysis
        """
        
        task_description = f"""
        Benchmark current campaign performance against historical data and industry standards:
        
        Current Campaign: {current_campaign}
        Historical Data Available: {bool(historical_campaigns)}
        
        Your benchmarking tasks:
        1. Compare performance against historical campaigns (if available)
        2. Assess performance against industry benchmarks
        3. Identify performance trends and improvements
        4. Evaluate ROI and efficiency metrics
        5. Benchmark data quality and process efficiency
        6. Provide competitive positioning assessment
        
        Benchmarking categories:
        
        Volume and Quality Metrics:
        - Lead generation volume comparison
        - Qualification rate benchmarking
        - Score distribution analysis
        - Temperature classification effectiveness
        - Data completeness and accuracy
        
        Efficiency and Process Metrics:
        - Time to completion comparison
        - Resource utilization efficiency
        - Cost per qualified lead
        - Data source ROI analysis
        - Process automation effectiveness
        
        Strategic Performance:
        - ICP targeting effectiveness
        - Market penetration assessment
        - Competitive positioning analysis
        - Innovation and methodology advancement
        - Scalability and growth potential
        
        Industry Benchmarks (if available):
        - Lead generation volume standards
        - Qualification rate industry averages
        - Cost efficiency benchmarks
        - Quality score distributions
        - Process timing standards
        
        Trend Analysis:
        - Performance improvement over time
        - Methodology evolution and impact
        - Market condition influence
        - Seasonal and cyclical patterns
        - Technology and tool effectiveness
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Benchmarking analysis including:
            1. Historical performance comparison and trends
            2. Industry benchmark assessment and positioning
            3. ROI and efficiency metric evaluation
            4. Competitive positioning and market analysis
            5. Performance improvement opportunities identified
            6. Strategic guidance for maintaining competitive advantage
            7. Long-term performance trajectory and growth potential"""
        )