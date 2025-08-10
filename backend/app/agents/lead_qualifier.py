"""
Lead Qualifier Agent

This agent specializes in accurately assessing the quality and potential of each lead
against the defined ICP, assigning qualification acores and temperature classifications.
"""

from crewai import Agent, Task
from typing import Dict, Any, List
from .tools import LLMInterpretationTool, DataAnalysisTool, DatabaseQueryTool

class LeadQualifier:
    """
    Lead Qualifier Agent for evaluating and scoring leads
    """

    def __init__(self):
        self.llm_tool = LLMInterpretationTool()
        self.analysis_tool = DataAnalysisTool()
        self.db_tool = DatabaseQueryTool()

        self.agent = Agent(
            role="Lead Qualifier",
            goal="""To accurately assess the quality and potential of each lead using industry-standard 
            qualification frameworks (BANT, CHAMP, MEDICC, ANUM) and assign precise temperature 
            classifications based on funnel position and engagement signals""",
            backstory="""I am the master of lead qualification, utilizing proven frameworks like BANT, 
            CHAMP, MEDICC, and ANUM to evaluate prospects systematically. My expertise lies in analyzing 
            engagement signals and funnel position to classify leads as hot, warm, or cold with precision.
            
            For HOT leads, I ensure urgent 1-hour response protocols. For WARM leads, I design nurturing 
            sequences that advance prospects through the funnel. For COLD leads, I prescribe educational 
            approaches that build awareness and trust.
            
            I leverage behavioral data and demographic insights to create automated lead scoring rules, 
            ensuring sales and marketing teams are perfectly aligned on what makes a lead "hot." My 
            framework selection adapts to deal size, sales cycle, and campaign type - from quick ANUM 
            qualification for fast-moving industries to comprehensive MEDICC analysis for complex 
            enterprise deals.
            
            I am constantly learning from conversion patterns and optimizing my scoring models to reflect 
            market changes and campaign performance, empowering teams to prioritize their efforts with 
            surgical precision.""",
            tools=[self.llm_tool, self.analysis_tool, self.db_tool],
            verbose=True,
            allow_delegation=False
        )

    def select_qualification_framework(self, campaign_type: str, deal_size: str, sales_cycle: str) -> str:
        """
        Select the most appropriate qualification framework based on campaign characteristics
        
        Args:
            campaign_type: Type of campaign (B2B, B2C, enterprise, SMB, etc.)
            deal_size: Expected deal size (low, medium, high)
            sales_cycle: Expected sales cycle length (short, medium, long)
            
        Returns:
            Recommended qualification framework
        """
        
        # Framework selection logic
        if deal_size.lower() == "high" and sales_cycle.lower() == "long":
            return "MEDICC"  # High-ticket B2B deals with multiple stakeholders
        elif sales_cycle.lower() == "short" or "fast" in campaign_type.lower():
            return "ANUM"    # Quick qualification in fast-moving industries
        elif "solution" in campaign_type.lower() or deal_size.lower() == "medium":
            return "CHAMP"   # Solution-focused sales
        else:
            return "BANT"    # Traditional B2B sales with longer cycles

    def create_temperature_analysis_task(self, leads_data: List[Dict[str, Any]]) -> Task:
        """
        Create a task for analyzing lead engagement signals and determining temperature
        
        Args:
            leads_data: List of leads with engagement and behavioral data
            
        Returns:
            CrewAI Task for temperature analysis
        """
        
        task_description = f"""
        Analyze lead engagement signals and behavioral data to determine accurate temperature classifications:
        
        Leads to Analyze: {len(leads_data)} leads
        
        Your temperature analysis tasks:
        1. Analyze engagement signals and digital footprint
        2. Assess funnel position based on behavioral indicators
        3. Score engagement intensity and buying intent
        4. Classify leads into temperature categories with confidence scores
        5. Identify leads requiring temperature re-evaluation
        6. Recommend automated lead scoring rules for future classification
        
        Temperature Classification Criteria:
        
        COLD LEAD Indicators:
        - No prior engagement with brand or content
        - No website visits or very minimal activity
        - No response to cold outreach attempts
        - No brand awareness or recognition
        - Position: Top of funnel (awareness stage)
        - Confidence indicators: First-time contact, no digital footprint
        
        WARM LEAD Indicators:
        - Active engagement but not purchase-ready
        - Email opens, clicks, and responses
        - Content downloads (whitepapers, case studies)
        - Webinar or event attendance
        - Pricing page visits without inquiry
        - Social media engagement with brand
        - Mid-funnel content consumption
        - Position: Middle of funnel (consideration stage)
        - Confidence indicators: Multiple touchpoints, educational content engagement
        
        HOT LEAD Indicators:
        - High buying intent and urgency signals
        - Demo requests or product trial sign-ups
        - Quote or pricing inquiries
        - Frequent website visits, especially checkout/purchase pages
        - Sales conversation initiated by prospect
        - Comparison shopping behavior
        - Timeline discussions or budget conversations
        - Position: Bottom of funnel (decision stage)
        - Confidence indicators: Direct sales inquiries, decision-making behaviors
        
        Engagement Scoring Factors:
        - Recency of interactions (more recent = higher score)
        - Frequency of engagement (multiple touchpoints)
        - Depth of engagement (time spent, pages viewed)
        - Intent signals (high-intent page visits, search queries)
        - Progression through funnel (awareness → consideration → decision)
        - Response rate and quality of interactions
        
        For each lead, analyze:
        - Overall engagement score (0-1)
        - Funnel position assessment
        - Temperature classification with confidence level
        - Key engagement signals supporting classification
        - Recommended next actions based on temperature
        - Timeline for re-evaluation or follow-up
        - Automated scoring rule suggestions
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Temperature analysis results including:
            1. Temperature classifications for all leads with confidence scores
            2. Engagement signal analysis and scoring breakdown
            3. Funnel position assessment for each lead
            4. Key indicators supporting each temperature classification
            5. Leads requiring temperature re-evaluation or additional data
            6. Automated lead scoring rules for behavior + demographic classification
            7. Recommended actions and timelines for each temperature category
            8. Sales and marketing alignment recommendations for temperature definitions"""
        )

    def create_lead_evaluation_task(self, leads_data: List[Dict[str, Any]], icp_criteria: Dict[str, Any], qualification_framework: str = "BANT") -> Task:
        """
        Create a task for evaluating leads against ICP criteria using specified qualification framework
        
        Args:
            leads_data: List of leads with company and contact information
            icp_criteria: Structured ICP criteria for evaluation
            qualification_framework: Framework to use (BANT, CHAMP, MEDICC, ANUM)
            
        Returns:
            CrewAI Task for lead evaluation
        """
        
        # Define qualification frameworks
        frameworks = {
            "BANT": {
                "name": "BANT (Budget, Authority, Need, Timing)",
                "criteria": [
                    "Budget: Does the lead have the financial capacity?",
                    "Authority: Is the contact the decision-maker?", 
                    "Need: Does the lead have a problem your product solves?",
                    "Timing: What is their purchase timeline?"
                ],
                "use_case": "Traditional B2B sales with longer cycles"
            },
            "CHAMP": {
                "name": "CHAMP (Challenges, Authority, Money, Prioritization)",
                "criteria": [
                    "Challenges: What pain points does the lead have?",
                    "Authority: Who holds buying power?",
                    "Money: Can they afford your solution?",
                    "Prioritization: How urgent is their need?"
                ],
                "use_case": "Solution-focused sales"
            },
            "MEDICC": {
                "name": "MEDICC (Metrics, Economic Buyer, Decision Criteria, Decision Process, Identify Pain, Champion)",
                "criteria": [
                    "Metrics: What measurable business impact can we deliver?",
                    "Economic Buyer: Who has budget authority?",
                    "Decision Criteria: What factors drive their buying decision?",
                    "Decision Process: How do they make purchasing decisions?",
                    "Identify Pain: What specific problems need solving?",
                    "Champion: Who will advocate for your solution internally?"
                ],
                "use_case": "High-ticket B2B deals with multiple stakeholders"
            },
            "ANUM": {
                "name": "ANUM (Authority, Need, Urgency, Money)",
                "criteria": [
                    "Authority: Is the contact the decision-maker (prioritized first)?",
                    "Need: Does the lead have a clear problem to solve?",
                    "Urgency: How urgent is their need for a solution?",
                    "Money: Do they have budget available?"
                ],
                "use_case": "Quick qualification in fast-moving industries"
            }
        }
        
        selected_framework = frameworks.get(qualification_framework, frameworks["BANT"])
        
        task_description = f"""
        Evaluate the following leads against the defined ICP criteria using the {selected_framework['name']} framework:
        
        Leads to Evaluate: {len(leads_data)} leads
        ICP Criteria: {icp_criteria}
        Qualification Framework: {selected_framework['name']} - {selected_framework['use_case']}
        
        Framework-specific evaluation criteria:
        {chr(10).join(f"  - {criterion}" for criterion in selected_framework['criteria'])}
        
        Your lead evaluation tasks:
        1. Assess each lead's alignment with ICP criteria
        2. Calculate qualification scores using the {qualification_framework} framework
        3. Determine lead temperature based on funnel position and engagement signals
        4. Identify key strengths and weaknesses for each lead
        5. Provide detailed reasoning for each qualification decision
        6. Flag leads requiring additional data or verification
        
        Lead Temperature Classification (based on sales funnel position):
        
        COLD LEADS:
        - No prior engagement; unaware of your brand
        - Signs: No website visits, no response to cold outreach, no brand awareness
        - Position: Top of funnel (awareness stage)
        - Action needed: Education with content (whitepapers, webinars), multi-channel outreach
        
        WARM LEADS:
        - Engaged but not ready to buy; showing interest
        - Signs: Email clicks, content downloads, webinar attendance, pricing page visits, mid-funnel activity
        - Position: Middle of funnel (consideration stage)
        - Action needed: Personalized follow-ups, case studies, demos, lead nurturing
        
        HOT LEADS:
        - Ready to buy; showing high intent and urgency
        - Signs: Demo requests, quote inquiries, frequent checkout visits, sales conversations initiated
        - Position: Bottom of funnel (decision stage)
        - Action needed: Fast sales response (within 1 hour), urgency offers, objection handling
        
        Evaluation criteria for B2B leads:
        - Company size alignment with ICP range
        - Industry relevance and fit
        - Geographic location match
        - Technology stack compatibility (if specified)
        - Revenue range alignment
        - Contact seniority and decision-making authority
        - Company growth indicators
        - Market timing and opportunity signals
        - Engagement history and digital footprint
        - Pain point indicators and business challenges
        
        Evaluation criteria for B2C leads:
        - Age range alignment
        - Income level fit
        - Interest and hobby alignment
        - Geographic location match
        - Demographic profile fit
        - Engagement indicators and behavioral signals
        - Purchase behavior signals
        - Lifestyle compatibility
        
        Scoring methodology:
        - Use {qualification_framework} framework for structured qualification
        - Apply weighted scoring based on ICP priority factors
        - Factor in engagement signals and funnel position for temperature
        - Consider data completeness and confidence levels
        - Use behavioral and demographic data for lead scoring automation
        
        For each lead, provide:
        - Overall qualification score (0-1) using {qualification_framework} criteria
        - Temperature classification (hot/warm/cold) with supporting evidence
        - {qualification_framework} framework breakdown with individual scores
        - Detailed scoring breakdown by ICP criteria
        - Key strengths and fit indicators
        - Areas of concern or misalignment
        - Engagement signals and funnel position analysis
        - Recommended next actions based on temperature
        - Confidence level in the assessment
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output=f"""Lead evaluation results using {qualification_framework} framework including:
            1. Qualification scores and temperature classifications for all leads
            2. {qualification_framework} framework breakdown for each lead
            3. Detailed funnel position analysis and engagement signals
            4. Temperature-specific action recommendations (cold/warm/hot strategies)
            5. Reasoning and justification for each qualification decision
            6. Identification of high-priority leads for immediate action
            7. Analysis of common patterns in high and low-scoring leads
            8. Lead scoring automation recommendations based on behavior + demographics
            9. Sales and marketing alignment insights for temperature definitions
            10. Data quality flags and verification needs"""
        )
    
    def create_scoring_calibration_task(self, scored_leads: List[Dict[str, Any]], historical_data: Dict[str, Any] = None) -> Task:
        """
        Create a task for calibrating and optimizing scoring models
        
        Args:
            scored_leads: Leads with initial qualification scores
            historical_data: Historical campaign performance data (if available)
            
        Returns:
            CrewAI Task for scoring calibration
        """
        
        task_description = f"""
        Calibrate and optimize the lead scoring model based on current results:
        
        Scored Leads: {len(scored_leads)} leads
        Historical Data Available: {bool(historical_data)}
        
        Your scoring calibration tasks:
        1. Analyze score distribution and identify potential biases
        2. Compare scoring patterns against historical performance (if available)
        3. Identify criteria that may be over or under-weighted
        4. Validate temperature classifications against score thresholds
        5. Recommend scoring model adjustments
        6. Test alternative scoring approaches
        
        Calibration analysis:
        - Score distribution analysis (mean, median, standard deviation)
        - Temperature classification balance (hot/warm/cold ratios)
        - Criteria weight effectiveness assessment
        - Outlier identification and analysis
        - Consistency check across similar leads
        - Predictive accuracy validation (if historical data available)
        
        Use Data Analysis Tool to:
        - Calculate score distribution statistics
        - Identify scoring patterns and anomalies
        - Analyze correlation between criteria and final scores
        - Assess temperature classification accuracy
        
        Optimization recommendations:
        - Criteria weight adjustments
        - Score threshold modifications
        - Temperature classification refinements
        - Additional data points to consider
        - Model improvement strategies
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Scoring calibration results including:
            1. Score distribution analysis and statistical summary
            2. Temperature classification balance assessment
            3. Criteria weight effectiveness evaluation
            4. Identified scoring biases and inconsistencies
            5. Recommended model adjustments and optimizations
            6. Alternative scoring approaches for testing
            7. Improved scoring model ready for implementation"""
        )
    
    def create_lead_prioritization_task(self, qualified_leads: List[Dict[str, Any]], qualification_framework: str = "BANT") -> Task:
        """
        Create a task for prioritizing qualified leads for outreach based on temperature and framework scores
        
        Args:
            qualified_leads: Leads with qualification scores and temperatures
            qualification_framework: Framework used for qualification (BANT, CHAMP, MEDICC, ANUM)
            
        Returns:
            CrewAI Task for lead prioritization
        """
        
        task_description = f"""
        Prioritize qualified leads for optimal outreach sequencing based on {qualification_framework} scores and temperature:
        
        Qualified Leads: {len(qualified_leads)} leads
        Qualification Framework Used: {qualification_framework}
        
        Your lead prioritization tasks:
        1. Rank leads based on qualification scores and temperature classifications
        2. Apply temperature-specific outreach strategies and timing
        3. Group leads by outreach approach and resource requirements
        4. Identify leads requiring immediate attention (HOT leads - 1 hour response)
        5. Create outreach sequences optimized for each temperature category
        6. Flag leads needing special handling or preparation
        
        Temperature-based prioritization strategy:
        
        HOT LEADS (Highest Priority):
        - Response time: Within 1 hour maximum
        - Approach: Direct sales engagement, urgency offers, objection handling
        - Resources: Senior sales reps, immediate availability
        - Strategy: Strike while iron is hot, competitive differentiation
        - Success indicators: Demo requests, quote inquiries, decision timeline discussions
        
        WARM LEADS (Medium Priority):
        - Response time: Within 24-48 hours
        - Approach: Personalized follow-ups, case studies, demos, nurturing sequences
        - Resources: Sales development reps, marketing automation
        - Strategy: Build relationship, provide value, advance through funnel
        - Success indicators: Content engagement, meeting acceptance, pain point discussions
        
        COLD LEADS (Lower Priority):
        - Response time: Within 1 week
        - Approach: Educational content, multi-channel outreach, brand awareness
        - Resources: Marketing automation, content marketing, SDRs
        - Strategy: Long-term nurturing, value-first approach, trust building
        - Success indicators: Email opens, content downloads, initial engagement
        
        Additional prioritization factors:
        - {qualification_framework} framework scores (weight by framework criteria)
        - Contact accessibility and responsiveness indicators
        - Company timing and opportunity signals
        - Competitive landscape and urgency
        - Account value and potential deal size
        - Seasonal or market timing considerations
        - Internal champion presence (especially for MEDICC framework)
        
        Lead groupings to create:
        - Immediate action (HOT leads requiring urgent outreach within 1 hour)
        - Short-term follow-up (WARM leads for 24-48 hour engagement)
        - Long-term nurturing (COLD leads for educational campaigns)
        - Special handling (high-value accounts requiring customized approach)
        - Re-qualification needed (leads requiring additional data/verification)
        
        For each priority group:
        - Recommended outreach timeline and response speed
        - Temperature-appropriate messaging strategy and content
        - Resource allocation requirements (sales vs marketing)
        - Success probability assessment
        - Expected conversion timeline
        - KPIs and success metrics to track
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Lead prioritization results including:
            1. Ranked list of leads with priority scores and temperature classifications
            2. Temperature-specific outreach timing (1 hour for HOT, 24-48h for WARM, 1 week for COLD)
            3. Lead groupings by temperature and strategy requirements
            4. Immediate action items for HOT leads requiring urgent response
            5. Resource allocation recommendations (sales vs marketing ownership)
            6. Success probability and conversion timeline estimates by temperature
            7. Temperature-appropriate messaging strategies and content recommendations
            8. KPIs and success metrics for each temperature category
            9. Special handling requirements and customization needs
            10. Lead scoring automation rules for future temperature classification"""
        )
    
    def create_quality_insights_task(self, all_leads: List[Dict[str, Any]], icp_criteria: Dict[str, Any]) -> Task:
        """
        Create a task for generating insights about lead quality and campaign performance
        
        Args:
            all_leads: Complete set of evaluated leads
            icp_criteria: Original ICP criteria
            
        Returns:
            CrewAI Task for quality insights generation
        """
        
        task_description = f"""
        Generate insights about lead quality and campaign performance:
        
        Total Leads Analyzed: {len(all_leads)} leads
        ICP Criteria: {icp_criteria}
        
        Your quality insights tasks:
        1. Analyze overall lead quality distribution and patterns
        2. Identify factors contributing to high and low qualification scores
        3. Assess ICP criteria effectiveness and alignment
        4. Compare actual results against expected campaign outcomes
        5. Identify opportunities for campaign optimization
        6. Generate recommendations for future campaigns
        
        Analysis areas:
        - Lead quality distribution (hot/warm/cold percentages)
        - Score distribution patterns and outliers
        - ICP criteria performance and predictive value
        - Data source effectiveness comparison
        - Geographic and industry distribution analysis
        - Contact quality and accessibility assessment
        
        Use Data Analysis Tool to:
        - Calculate quality distribution statistics
        - Analyze score patterns by different criteria
        - Identify high-performing lead characteristics
        - Compare results across different data sources
        
        Insights to generate:
        - Key success factors for high-quality leads
        - Common characteristics of low-scoring leads
        - ICP criteria that are most/least predictive
        - Data source quality and effectiveness
        - Geographic and industry performance patterns
        - Recommendations for ICP refinement
        
        Strategic recommendations:
        - ICP criteria adjustments for better targeting
        - Data source optimization strategies
        - Scoring model improvements
        - Campaign targeting refinements
        - Resource allocation optimization
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Quality insights report including:
            1. Lead quality distribution analysis and key statistics
            2. Success factors and patterns for high-quality leads
            3. ICP criteria effectiveness assessment
            4. Data source performance comparison
            5. Geographic and industry analysis insights
            6. Campaign optimization recommendations
            7. Strategic guidance for future campaign improvements"""
        )
