"""
CrewManager - Orchestrates the Multi-Agent Lead Generation Workflow

This module manages the coordination and execution of all CrewAI agents
in the lead generation pipeline, ensuring proper task sequencing and data flow.
"""

from crewai import Crew, Process
from typing import Dict, Any, List, Optional
import json
import logging
from datetime import datetime

from .icp_analyst import ICPAnalyst
from .data_scraper import DataScraper
from .contact_enricher import ContactEnricher
from .lead_qualifier import LeadQualifier
from .outreach_strategist import OutreachStrategist
from .campaign_analyst import CampaignAnalyst

class CrewManager:
    """
    Manages the orchestration of all Agents for lead generation campaigns
    """

    def __init__(self):
        self.logger = logging.getLogger(__name__)

        # Initialize all agents
        self.icp_analyst = ICPAnalyst()
        self.data_scraper = DataScraper()
        self.contact_enricher = ContactEnricher()
        self.lead_qualifier = LeadQualifier()
        self.outreach_strategist = OutreachStrategist()
        self.campaign_analyst = CampaignAnalyst()

        self.logger.info("CrewManager initialized with all agents")

    def execute_full_campaign(self, campaign_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the complete lead generation workflow for a campaign
        
        Args:
            campaign_data: Campaign configuration including ICP, objectives, etc.
            
        Returns:
            Complete campaign results with all agent outputs
        """
        try:
            self.logger.info(f"Starting full campaign execution for campaign {campaign_data.get('campaign_id')}")
            
            # Phase 1: ICP Analysis and Structuring
            icp_results = self._execute_icp_analysis_phase(campaign_data)
            
            # Phase 2: Data Scraping and Collection
            scraping_results = self._execute_data_scraping_phase(icp_results, campaign_data)
            
            # Phase 3: Contact Enrichment (B2B only)
            if campaign_data.get('campaign_type', '').lower() == 'b2b':
                enrichment_results = self._execute_contact_enrichment_phase(scraping_results, icp_results)
            else:
                enrichment_results = scraping_results  # Skip enrichment for B2C
            
            # Phase 4: Lead Qualification and Scoring
            qualification_results = self._execute_lead_qualification_phase(enrichment_results, icp_results)
            
            # Phase 5: Outreach Strategy Development
            outreach_results = self._execute_outreach_strategy_phase(qualification_results, campaign_data)
            
            # Phase 6: Campaign Analysis and Reporting
            analysis_results = self._execute_campaign_analysis_phase(
                campaign_data, icp_results, qualification_results, outreach_results
            )
            
            # Compile final results
            final_results = {
                "campaign_id": campaign_data.get('campaign_id'),
                "execution_timestamp": datetime.now().isoformat(),
                "status": "completed",
                "phases": {
                    "icp_analysis": icp_results,
                    "data_scraping": scraping_results,
                    "contact_enrichment": enrichment_results,
                    "lead_qualification": qualification_results,
                    "outreach_strategy": outreach_results,
                    "campaign_analysis": analysis_results
                },
                "summary": {
                    "total_leads_found": len(qualification_results.get('qualified_leads', [])),
                    "qualified_leads": len([l for l in qualification_results.get('qualified_leads', []) if l.get('qualification_score', 0) >= 0.5]),
                    "hot_leads": len([l for l in qualification_results.get('qualified_leads', []) if l.get('temperature') == 'hot']),
                    "warm_leads": len([l for l in qualification_results.get('qualified_leads', []) if l.get('temperature') == 'warm']),
                    "cold_leads": len([l for l in qualification_results.get('qualified_leads', []) if l.get('temperature') == 'cold'])
                }
            }
            
            self.logger.info(f"Campaign execution completed successfully for campaign {campaign_data.get('campaign_id')}")
            return final_results
            
        except Exception as e:
            self.logger.error(f"Campaign execution failed: {str(e)}")
            return {
                "campaign_id": campaign_data.get('campaign_id'),
                "status": "failed",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    def _execute_icp_analysis_phase(self, campaign_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the ICP analysis phase
        """
        self.logger.info("Executing ICP Analysis Phase")

        try:
            # Create ICP analysis task
            analysis_task = self.icp_analyst.create_analysis_task(
                icp_description=campaign_data.get('icp_description', ''),
                campaign_type=campaign_data.get('campaign_type', 'b2b')
            )

            # Create crew for ICP analysis
            icp_crew = Crew(
                agents=[self.icp_analyst.agent],
                tasks=[analysis_task],
                process=Process.sequential,
                verbose=True
            )

            # Execute the crew
            result = icp_crew.kickoff()

            # Parse and structure the result
            structured_icp = self._parse_icp_analysis_result(result)

            # Validate the structured ICP
            validation_task = self.icp_analyst.create_validation_task(structured_icp)
            validation_crew = Crew(
                agents=[self.icp_analyst.agent],
                tasks=[validation_task],
                process=Process.sequential,
                verbose=True
            )

            validation_result = validation_crew.kickoff()

            # Generate the search parameters
            search_task = self.icp_analyst.create_search_parameters_task(structured_icp)
            search_crew = Crew(
                agents=[self.icp_analyst.agent],
                tasks=[search_task],
                process=Process.sequential,
                verbose=True
            )

            search_parameters = search_crew.kickoff()
            
            return {
                "structured_icp": structured_icp,
                "validation_result": validation_result,
                "search_parameters": search_parameters,
                "status": "completed"
            }
            
        except Exception as e:
            self.logger.error(f"ICP Analysis phase failed: {str(e)}")
            return {"status": "failed", "error": str(e)}

    def _execute_data_scraping_phase(self, icp_results: Dict[str, Any], campaign_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute data scraping phase"""
        self.logger.info("Executing Data Scraping Phase")
        
        try:
            search_parameters = icp_results.get('search_parameters', {})
            campaign_id = campaign_data.get('campaign_id')
            
            # Create scraping task
            scraping_task = self.data_scraper.create_scraping_task(search_parameters, campaign_id)
            
            # Execute scraping
            scraping_crew = Crew(
                agents=[self.data_scraper.agent],
                tasks=[scraping_task],
                process=Process.sequential,
                verbose=True
            )
            
            scraping_result = scraping_crew.kickoff()
            raw_data = self._parse_scraping_result(scraping_result)
            
            # Normalize the scraped data
            normalization_task = self.data_scraper.create_data_normalization_task(raw_data)
            normalization_crew = Crew(
                agents=[self.data_scraper.agent],
                tasks=[normalization_task],
                process=Process.sequential,
                verbose=True
            )
            
            normalized_data = normalization_crew.kickoff()
            
            # Quality assessment
            quality_task = self.data_scraper.create_quality_assessment_task(
                normalized_data, icp_results.get('structured_icp', {})
            )
            quality_crew = Crew(
                agents=[self.data_scraper.agent],
                tasks=[quality_task],
                process=Process.sequential,
                verbose=True
            )
            
            quality_assessment = quality_crew.kickoff()
            
            return {
                "raw_scraped_data": raw_data,
                "normalized_data": normalized_data,
                "quality_assessment": quality_assessment,
                "status": "completed"
            }
            
        except Exception as e:
            self.logger.error(f"Data Scraping phase failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
        
    def _execute_contact_enrichment_phase(self, scraping_results: Dict[str, Any], icp_results: Dict[str, Any]) -> Dict[str, Any]:
        """Execute contact enrichment phase (B2B only)"""
        self.logger.info("Executing Contact Enrichment Phase")
        
        try:
            company_leads = scraping_results.get('normalized_data', [])
            icp_criteria = icp_results.get('structured_icp', {})
            
            # Contact identification
            identification_task = self.contact_enricher.create_contact_identification_task(company_leads, icp_criteria)
            identification_crew = Crew(
                agents=[self.contact_enricher.agent],
                tasks=[identification_task],
                process=Process.sequential,
                verbose=True
            )
            
            identified_contacts = identification_crew.kickoff()
            
            # Email discovery
            email_task = self.contact_enricher.create_email_discovery_task(identified_contacts)
            email_crew = Crew(
                agents=[self.contact_enricher.agent],
                tasks=[email_task],
                process=Process.sequential,
                verbose=True
            )
            
            contacts_with_emails = email_crew.kickoff()
            
            # Contact enrichment
            enrichment_task = self.contact_enricher.create_contact_enrichment_task(contacts_with_emails)
            enrichment_crew = Crew(
                agents=[self.contact_enricher.agent],
                tasks=[enrichment_task],
                process=Process.sequential,
                verbose=True
            )
            
            enriched_contacts = enrichment_crew.kickoff()
            
            # Contact validation
            validation_task = self.contact_enricher.create_contact_validation_task(enriched_contacts, icp_criteria)
            validation_crew = Crew(
                agents=[self.contact_enricher.agent],
                tasks=[validation_task],
                process=Process.sequential,
                verbose=True
            )
            
            validated_contacts = validation_crew.kickoff()
            
            return {
                "identified_contacts": identified_contacts,
                "contacts_with_emails": contacts_with_emails,
                "enriched_contacts": enriched_contacts,
                "validated_contacts": validated_contacts,
                "status": "completed"
            }
            
        except Exception as e:
            self.logger.error(f"Contact Enrichment phase failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
        
    def _execute_lead_qualification_phase(self, enrichment_results: Dict[str, Any], icp_results: Dict[str, Any]) -> Dict[str, Any]:
        """Execute lead qualification phase"""
        self.logger.info("Executing Lead Qualification Phase")
        
        try:
            # Get leads data (either enriched contacts for B2B or normalized data for B2C)
            if 'validated_contacts' in enrichment_results:
                leads_data = enrichment_results.get('validated_contacts', [])
            else:
                leads_data = enrichment_results.get('normalized_data', [])
            
            icp_criteria = icp_results.get('structured_icp', {})
            
            # Lead evaluation
            evaluation_task = self.lead_qualifier.create_lead_evaluation_task(leads_data, icp_criteria)
            evaluation_crew = Crew(
                agents=[self.lead_qualifier.agent],
                tasks=[evaluation_task],
                process=Process.sequential,
                verbose=True
            )
            
            evaluation_results = evaluation_crew.kickoff()
            
            # Scoring calibration
            calibration_task = self.lead_qualifier.create_scoring_calibration_task(evaluation_results)
            calibration_crew = Crew(
                agents=[self.lead_qualifier.agent],
                tasks=[calibration_task],
                process=Process.sequential,
                verbose=True
            )
            
            calibration_results = calibration_crew.kickoff()
            
            # Lead prioritization
            prioritization_task = self.lead_qualifier.create_lead_prioritization_task(evaluation_results)
            prioritization_crew = Crew(
                agents=[self.lead_qualifier.agent],
                tasks=[prioritization_task],
                process=Process.sequential,
                verbose=True
            )
            
            prioritization_results = prioritization_crew.kickoff()
            
            # Quality insights
            insights_task = self.lead_qualifier.create_quality_insights_task(evaluation_results, icp_criteria)
            insights_crew = Crew(
                agents=[self.lead_qualifier.agent],
                tasks=[insights_task],
                process=Process.sequential,
                verbose=True
            )
            
            quality_insights = insights_crew.kickoff()
            
            return {
                "qualified_leads": evaluation_results,
                "scoring_calibration": calibration_results,
                "lead_prioritization": prioritization_results,
                "quality_insights": quality_insights,
                "status": "completed"
            }
            
        except Exception as e:
            self.logger.error(f"Lead Qualification phase failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
        
    def _execute_outreach_strategy_phase(self, qualification_results: Dict[str, Any], campaign_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute outreach strategy phase"""
        self.logger.info("Executing Outreach Strategy Phase")
        
        try:
            qualified_leads = qualification_results.get('qualified_leads', [])
            campaign_objectives = campaign_data.get('objectives', {})
            
            # Strategy development
            strategy_task = self.outreach_strategist.create_strategy_development_task(qualified_leads, campaign_objectives)
            strategy_crew = Crew(
                agents=[self.outreach_strategist.agent],
                tasks=[strategy_task],
                process=Process.sequential,
                verbose=True
            )
            
            strategies = strategy_crew.kickoff()
            
            # Content generation
            content_task = self.outreach_strategist.create_content_generation_task(strategies)
            content_crew = Crew(
                agents=[self.outreach_strategist.agent],
                tasks=[content_task],
                process=Process.sequential,
                verbose=True
            )
            
            content = content_crew.kickoff()
            
            # Action plan compilation
            action_plan_task = self.outreach_strategist.create_action_plan_compilation_task(strategies, content)
            action_plan_crew = Crew(
                agents=[self.outreach_strategist.agent],
                tasks=[action_plan_task],
                process=Process.sequential,
                verbose=True
            )
            
            action_plans = action_plan_crew.kickoff()
            
            # Optimization recommendations
            optimization_task = self.outreach_strategist.create_optimization_recommendations_task(
                action_plans, qualification_results.get('quality_insights', {})
            )
            optimization_crew = Crew(
                agents=[self.outreach_strategist.agent],
                tasks=[optimization_task],
                process=Process.sequential,
                verbose=True
            )
            
            optimization_recommendations = optimization_crew.kickoff()
            
            return {
                "outreach_strategies": strategies,
                "generated_content": content,
                "action_plans": action_plans,
                "optimization_recommendations": optimization_recommendations,
                "status": "completed"
            }
            
        except Exception as e:
            self.logger.error(f"Outreach Strategy phase failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
        
    def _execute_campaign_analysis_phase(self, campaign_data: Dict[str, Any], icp_results: Dict[str, Any], 
                                       qualification_results: Dict[str, Any], outreach_results: Dict[str, Any]) -> Dict[str, Any]:
        """Execute campaign analysis phase"""
        self.logger.info("Executing Campaign Analysis Phase")
        
        try:
            campaign_id = campaign_data.get('campaign_id')
            
            # Data collection
            data_collection_task = self.campaign_analyst.create_data_collection_task(campaign_id)
            data_collection_crew = Crew(
                agents=[self.campaign_analyst.agent],
                tasks=[data_collection_task],
                process=Process.sequential,
                verbose=True
            )
            
            collected_data = data_collection_crew.kickoff()
            
            # Performance analysis
            performance_task = self.campaign_analyst.create_performance_analysis_task(collected_data)
            performance_crew = Crew(
                agents=[self.campaign_analyst.agent],
                tasks=[performance_task],
                process=Process.sequential,
                verbose=True
            )
            
            performance_analysis = performance_crew.kickoff()
            
            # Insights generation
            insights_task = self.campaign_analyst.create_insights_generation_task(
                performance_analysis, campaign_data.get('objectives', {})
            )
            insights_crew = Crew(
                agents=[self.campaign_analyst.agent],
                tasks=[insights_task],
                process=Process.sequential,
                verbose=True
            )
            
            strategic_insights = insights_crew.kickoff()
            
            # Report compilation
            report_task = self.campaign_analyst.create_report_compilation_task(performance_analysis, strategic_insights)
            report_crew = Crew(
                agents=[self.campaign_analyst.agent],
                tasks=[report_task],
                process=Process.sequential,
                verbose=True
            )
            
            final_report = report_crew.kickoff()
            
            return {
                "collected_data": collected_data,
                "performance_analysis": performance_analysis,
                "strategic_insights": strategic_insights,
                "final_report": final_report,
                "status": "completed"
            }
            
        except Exception as e:
            self.logger.error(f"Campaign Analysis phase failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
        
    def _parse_icp_result(self, result: Any) -> Dict[str, Any]:
        """Parse ICP analysis result into structured format"""
        try:
            if isinstance(result, str):
                # Try to extract JSON from the result
                import re
                json_match = re.search(r'\{.*\}', result, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
            elif isinstance(result, dict):
                return result
            
            # Fallback: return a basic structure
            return {
                "target_type": "b2b",
                "industries": [],
                "job_titles": [],
                "geographic_locations": [],
                "keywords": []
            }
        except Exception as e:
            self.logger.error(f"Failed to parse ICP result: {str(e)}")
            return {}
        
    def _parse_scraping_result(self, result: Any) -> List[Dict[str, Any]]:
        """Parse scraping result into list of leads"""
        try:
            if isinstance(result, list):
                return result
            elif isinstance(result, str):
                # Try to extract JSON array from the result
                import re
                json_match = re.search(r'\[.*\]', result, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
            
            # Fallback: return empty list
            return []
        except Exception as e:
            self.logger.error(f"Failed to parse scraping result: {str(e)}")
            return []
        
    def execute_single_phase(self, phase_name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a single phase of the campaign workflow
        
        Args:
            phase_name: Name of the phase to execute
            input_data: Input data for the phase
            
        Returns:
            Phase execution results
        """
        try:
            if phase_name == "icp_analysis":
                return self._execute_icp_analysis_phase(input_data)
            elif phase_name == "data_scraping":
                return self._execute_data_scraping_phase(
                    input_data.get('icp_results', {}), 
                    input_data.get('campaign_data', {})
                )
            elif phase_name == "contact_enrichment":
                return self._execute_contact_enrichment_phase(
                    input_data.get('scraping_results', {}),
                    input_data.get('icp_results', {})
                )
            elif phase_name == "lead_qualification":
                return self._execute_lead_qualification_phase(
                    input_data.get('enrichment_results', {}),
                    input_data.get('icp_results', {})
                )
            elif phase_name == "outreach_strategy":
                return self._execute_outreach_strategy_phase(
                    input_data.get('qualification_results', {}),
                    input_data.get('campaign_data', {})
                )
            elif phase_name == "campaign_analysis":
                return self._execute_campaign_analysis_phase(
                    input_data.get('campaign_data', {}),
                    input_data.get('icp_results', {}),
                    input_data.get('qualification_results', {}),
                    input_data.get('outreach_results', {})
                )
            else:
                return {"status": "failed", "error": f"Unknown phase: {phase_name}"}
                
        except Exception as e:
            self.logger.error(f"Single phase execution failed for {phase_name}: {str(e)}")
            return {"status": "failed", "error": str(e)}
