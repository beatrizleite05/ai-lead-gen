"""
Outreach Strategist Agent

This agent specializes in creating highly personalized and actionable outreach plans
for qualified leads, maximizing engagement and conversion potential.
"""

from crewai import Agent, Task
from typing import Dict, Any, List
from .tools import ContentGenerationTool, LLMInterpretationTool, DatabaseQueryTool

class OutreachStrategist:
    """
    Outreach Strategist Agent for creating personalized outreach plans
    """

    def __init__(self):
        self.content_tool = ContentGenerationTool()
        self.llm_tool = LLMInterpretationTool()
        self.db_tool = DatabaseQueryTool()

        self.agent = Agent(
            role="Outreach Strategist",
            goal="""To create highly personalized and actionable outreach plans for qualified leads,
            maximizing engagement and conversion potential.""",
            backstory="""I am a creative and strategic thinker, specializing in crafting compelling
            outreach strategies that resonate with target audiences. My expertise lies in translating
            lead insights into pratical, step-by-step action plans, complete with tailored messaging
            and channel recommendations. I ensure that every outreach effort is designed to capture attention, 
            address specific pain points, and drive desired outcomes, wether it's a B2B sales meeting or a 
            B2C product trial. I stay updated on the latest sales and marketing techniques to provide cutting-edge strategies.""",
            tools=[self.content_tool, self.llm_tool, self.db_tool],
            verbose=True,
            allow_delegation=False
        )

    def create_strategy_development_task(self, qualified_leads: List[Dict[str, Any]], campaign_objectives: Dict[str, Any]) -> Task:
        """
        Create a task for developing outreach strategies for qualified leads
        
        Args:
            qualified_leads: List of qualified leads with scores and temperatures
            campaign_objectives: Campaign goals and objectives
            
        Returns:
            CrewAI Task for outreach strategy development
        """
        
        task_description = f"""
        Develop personalized outreach strategies for qualified leads:
        
        Qualified Leads: {len(qualified_leads)} leads
        Campaign Objectives: {campaign_objectives}
        
        Your strategy development tasks:
        1. Analyze each lead's profile and qualification details
        2. Determine optimal outreach approach based on lead temperature and characteristics
        3. Identify key pain points and value propositions for each lead
        4. Select appropriate communication channels and timing
        5. Define messaging strategy and personalization elements
        6. Create multi-touch outreach sequences
        
        Strategy considerations by lead temperature:
        
        Hot Leads (High Priority):
        - Direct, immediate outreach approach
        - Focus on scheduling meetings or demos
        - Emphasize urgency and immediate value
        - Use multiple channels for rapid engagement
        - Prepare for quick follow-up and objection handling
        
        Warm Leads (Medium Priority):
        - Educational and consultative approach
        - Build relationship and trust gradually
        - Provide valuable insights and resources
        - Focus on problem identification and solution fit
        - Plan nurturing sequence over several touchpoints
        
        Cold Leads (Long-term):
        - Awareness and education-focused approach
        - Establish thought leadership and credibility
        - Provide industry insights and trends
        - Build long-term relationship foundation
        - Plan extended nurturing campaign
        
        For each lead, determine:
        - Primary outreach approach (direct, consultative, educational)
        - Optimal communication channels (email, LinkedIn, phone, social)
        - Key messaging themes and value propositions
        - Personalization opportunities and elements
        - Outreach timing and sequence planning
        - Success metrics and conversion goals
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Outreach strategy development results including:
            1. Personalized outreach approach for each qualified lead
            2. Channel selection and timing recommendations
            3. Key messaging themes and value propositions
            4. Personalization opportunities and elements identified
            5. Multi-touch sequence planning and timeline
            6. Success metrics and conversion goal definition
            7. Resource requirements and preparation needs"""
        )
    
    def create_content_generation_task(self, outreach_strategies: List[Dict[str, Any]]) -> Task:
        """
        Create a task for generating personalized outreach content
        
        Args:
            outreach_strategies: Developed outreach strategies for leads
            
        Returns:
            CrewAI Task for content generation
        """
        
        task_description = f"""
        Generate personalized outreach content based on developed strategies:
        
        Strategies to Execute: {len(outreach_strategies)} lead strategies
        
        Your content generation tasks:
        1. Create personalized email templates for each lead
        2. Generate LinkedIn connection and message templates
        3. Develop phone call scripts and talking points
        4. Create follow-up message sequences
        5. Generate social media engagement content
        6. Prepare objection handling responses
        
        Content types to generate:
        
        Email Content:
        - Compelling subject lines (multiple options)
        - Personalized email body with lead-specific details
        - Clear call-to-action and next steps
        - Follow-up email sequences (2-3 emails)
        - Value-driven content and resources
        
        LinkedIn Content:
        - Connection request messages
        - Direct message templates
        - Comment and engagement suggestions
        - Profile interaction strategies
        
        Phone Scripts:
        - Opening introduction and rapport building
        - Value proposition delivery
        - Discovery questions and conversation flow
        - Objection handling responses
        - Meeting scheduling and next steps
        
        Use Content Generation Tool to create:
        - Personalized email templates for each lead
        - LinkedIn messaging content
        - Phone call scripts and talking points
        
        Personalization elements to include:
        - Lead name and company details
        - Industry-specific pain points and challenges
        - Recent company news or achievements
        - Mutual connections or shared interests
        - Relevant case studies or success stories
        - Specific value propositions for their situation
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Personalized content generation results including:
            1. Custom email templates with multiple subject line options
            2. LinkedIn connection and messaging templates
            3. Phone call scripts with conversation flow
            4. Follow-up sequence content for each channel
            5. Objection handling responses and rebuttals
            6. Social media engagement content and strategies
            7. Value-driven resources and content recommendations"""
        )
    
    def create_action_plan_compilation_task(self, strategies: List[Dict[str, Any]], content: List[Dict[str, Any]]) -> Task:
        """
        Create a task for compiling comprehensive action plans
        
        Args:
            strategies: Developed outreach strategies
            content: Generated personalized content
            
        Returns:
            CrewAI Task for action plan compilation
        """
        
        task_description = f"""
        Compile comprehensive action plans combining strategies and content:
        
        Strategies: {len(strategies)} lead strategies
        Content: {len(content)} content sets
        
        Your action plan compilation tasks:
        1. Combine strategy and content into actionable plans
        2. Create step-by-step execution guides for each lead
        3. Define timing and sequencing for all touchpoints
        4. Specify resource requirements and preparation needs
        5. Set success metrics and tracking requirements
        6. Create contingency plans for different response scenarios
        
        Action plan components for each lead:
        
        Executive Summary:
        - Lead profile and qualification summary
        - Recommended approach and strategy rationale
        - Expected outcomes and success probability
        - Resource requirements and timeline
        
        Detailed Execution Plan:
        - Step-by-step outreach sequence
        - Timing and scheduling recommendations
        - Channel-specific tactics and content
        - Personalization elements and talking points
        - Success metrics and tracking methods
        
        Content Library:
        - Email templates with subject lines
        - LinkedIn messaging content
        - Phone scripts and talking points
        - Follow-up sequences and timing
        - Objection handling responses
        
        Contingency Planning:
        - Response scenario planning (positive, neutral, negative)
        - Alternative approaches for non-responsive leads
        - Escalation strategies for high-value opportunities
        - Re-engagement tactics for cold responses
        
        Success Tracking:
        - Key performance indicators (KPIs)
        - Response rate expectations
        - Conversion milestone definitions
        - ROI and value metrics
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Comprehensive action plans including:
            1. Executive summary for each lead with strategy rationale
            2. Detailed step-by-step execution guides
            3. Complete content library with all templates and scripts
            4. Timing and sequencing recommendations
            5. Success metrics and tracking requirements
            6. Contingency plans for various response scenarios
            7. Resource allocation and preparation checklists"""
        )
    
    def create_optimization_recommendations_task(self, action_plans: List[Dict[str, Any]], lead_analysis: Dict[str, Any]) -> Task:
        """
        Create a task for generating optimization recommendations
        
        Args:
            action_plans: Compiled action plans for all leads
            lead_analysis: Analysis of lead characteristics and patterns
            
        Returns:
            CrewAI Task for optimization recommendations
        """
        
        task_description = f"""
        Generate optimization recommendations for outreach effectiveness:
        
        Action Plans: {len(action_plans)} complete plans
        Lead Analysis: {lead_analysis}
        
        Your optimization tasks:
        1. Analyze outreach strategies across all leads for patterns
        2. Identify opportunities for efficiency improvements
        3. Recommend A/B testing strategies for content optimization
        4. Suggest automation opportunities and workflows
        5. Provide guidance for scaling successful approaches
        6. Create feedback loops for continuous improvement
        
        Optimization analysis areas:
        
        Strategy Effectiveness:
        - Approach success patterns by lead type
        - Channel effectiveness by industry and role
        - Timing optimization opportunities
        - Personalization impact assessment
        - Content performance predictions
        
        Efficiency Improvements:
        - Template standardization opportunities
        - Automation workflow recommendations
        - Resource allocation optimization
        - Process streamlining suggestions
        - Technology integration opportunities
        
        A/B Testing Recommendations:
        - Subject line variations to test
        - Messaging approach alternatives
        - Channel timing experiments
        - Personalization level testing
        - Call-to-action optimization
        
        Scaling Strategies:
        - Successful pattern replication
        - Template library expansion
        - Team training and enablement
        - Process documentation and standardization
        - Performance monitoring and optimization
        
        Continuous Improvement:
        - Feedback collection mechanisms
        - Performance tracking and analysis
        - Strategy refinement processes
        - Content optimization workflows
        - Success pattern identification
        """
        
        return Task(
            description=task_description,
            agent=self.agent,
            expected_output="""Optimization recommendations including:
            1. Strategy effectiveness analysis and patterns
            2. Efficiency improvement opportunities and recommendations
            3. A/B testing strategies for content and approach optimization
            4. Automation and workflow recommendations
            5. Scaling strategies for successful approaches
            6. Continuous improvement framework and feedback loops
            7. Performance monitoring and optimization guidelines"""
        )