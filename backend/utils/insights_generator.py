"""
Insights Generation Utilities
Centralized LLM-based insights generation and data preparation
"""
from typing import Dict, Any, List, Optional
import logging
from backend.ai.llm_service import llm_service
from backend.utils.data_analyzer import DataAnalyzer

logger = logging.getLogger(__name__)


class InsightsGenerator:
    """Centralized insights generation utilities"""
    
    def __init__(self):
        self.llm_service = llm_service
        self.data_analyzer = DataAnalyzer()
    
    async def generate_insights_response(self, data: List[Dict[str, Any]], count: int, 
                                       user_query: str, filter_info: str = "", 
                                       sql_result: Dict[str, Any] = None) -> str:
        """Generate analytical insights response using LLM to analyze visible data"""
        
        # Check if this is a CAPA-focused query
        is_capa_focused = sql_result and sql_result.get("is_capa_focused", False)
        
        # Check if this is a filtered query and handle accordingly
        is_filtered_query = self.data_analyzer.detect_filtered_query(user_query, data)
        
        if is_filtered_query:
            # For filtered insights queries, use the filtered analysis approach
            data_summary = self._prepare_filtered_data_for_insights(data, count, user_query, is_capa_focused)
        else:
            # For regular insights queries, use standard data preparation
            data_summary = self._prepare_data_for_analysis(data, count, is_capa_focused)
        
        # Use LLM to generate natural language insights
        insights = await self._generate_dynamic_insights(data_summary, user_query, is_capa_focused)
        
        if insights:
            focus_indicator = "**CAPA-Focused Analysis** - " if is_capa_focused else ""
            
            # Format the insights with proper HTML structure
            from backend.utils.response_formatter import ResponseFormatter
            formatted_insights = ResponseFormatter.format_insights_for_html(insights)
            
            response = f"**Key Insights from {count} records{filter_info}:**||{focus_indicator}{formatted_insights}"
        else:
            response = f"Analysis of {count} records shows the data patterns{filter_info}. The results provide a comprehensive view of the current situation and can help guide decision-making."
        
        return response
    
    def _prepare_filtered_data_for_insights(self, data: List[Dict[str, Any]], count: int, 
                                          user_query: str, is_capa_focused: bool = False) -> str:
        """Prepare filtered data summary for LLM insights analysis"""
        
        if not data:
            return "No data available for analysis."
        
        # Get column names from first row
        columns = list(data[0].keys()) if data else []
        
        # Pre-calculate all aggregations and statistics here
        aggregated_insights = []
        
        # 1. Basic data overview with filter acknowledgment
        focus_note = " (CAPA-focused analysis)" if is_capa_focused else ""
        aggregated_insights.append(f"Dataset contains {count} records with {len(columns)} columns{focus_note}.")
        
        # 2. Identify and acknowledge the filtered dimension
        query_lower = user_query.lower()
        filter_acknowledgment = ""
        
        # Check what dimension is filtered
        root_causes = set(row.get('ROOT_CAUSE_CATEGORY') for row in data if row.get('ROOT_CAUSE_CATEGORY'))
        risks = set(row.get('FINAL_RISK_CLASSIFICATION') for row in data if row.get('FINAL_RISK_CLASSIFICATION'))
        statuses = set(row.get('DEVIATION_STATUS') for row in data if row.get('DEVIATION_STATUS'))
        
        if len(root_causes) == 1:
            cause = list(root_causes)[0]
            filter_acknowledgment = f"FILTER APPLIED: All cases are {cause} root cause as requested by user."
            aggregated_insights.append(filter_acknowledgment)
        elif len(risks) == 1:
            risk = list(risks)[0]
            filter_acknowledgment = f"FILTER APPLIED: All cases are {risk} risk level as requested by user."
            aggregated_insights.append(filter_acknowledgment)
        elif len(statuses) == 1:
            status = list(statuses)[0]
            filter_acknowledgment = f"FILTER APPLIED: All cases are {status} status as requested by user."
            aggregated_insights.append(filter_acknowledgment)
        
        # 3. Focus analysis on dimensions with variety (not filtered)
        meaningful_insights = []
        
        # Analyze sites if they have variety
        sites = set(row.get('SITE_NAME') for row in data if row.get('SITE_NAME'))
        if len(sites) > 1:
            site_analysis = self.data_analyzer.analyze_site_performance(data)
            meaningful_insights.extend(site_analysis['insights'])
        
        # Analyze risk if not filtered and has variety
        if len(risks) > 1:
            risk_analysis = self.data_analyzer.analyze_risk_distribution(data)
            meaningful_insights.extend(risk_analysis['insights'])
        
        # Analyze CAPA effectiveness if available
        capa_analysis = self.data_analyzer.analyze_capa_effectiveness(data)
        meaningful_insights.extend(capa_analysis['insights'])
        
        # Add meaningful insights
        aggregated_insights.extend(meaningful_insights)
        
        # 4. Add instruction for LLM about filtered analysis
        if filter_acknowledgment:
            aggregated_insights.append("ANALYSIS INSTRUCTION: Focus insights on dimensions with variety, not the filtered dimension.")
        
        return "\n".join(aggregated_insights)
    
    def _prepare_data_for_analysis(self, data: List[Dict[str, Any]], count: int, 
                                 is_capa_focused: bool = False) -> str:
        """Prepare aggregated data summary for LLM analysis"""
        
        if not data:
            return "No data available for analysis."
        
        # Get column names from first row
        columns = list(data[0].keys()) if data else []
        
        # Pre-calculate all aggregations and statistics here
        aggregated_insights = []
        
        # 1. Basic data overview
        focus_note = " (CAPA-focused analysis)" if is_capa_focused else ""
        aggregated_insights.append(f"Dataset contains {count} records with {len(columns)} columns{focus_note}.")
        
        # 2. CAPA-specific analysis (if CAPA focused)
        if is_capa_focused:
            capa_insights = self._analyze_capa_specific_data(data)
            aggregated_insights.extend(capa_insights)
        
        # 3. Analyze the specific dimensions present in the data
        dimension_insights = self._analyze_data_dimensions(data)
        aggregated_insights.extend(dimension_insights)
        
        # 4. Pre-calculate key metrics and ratios
        key_metrics = self.data_analyzer.calculate_key_metrics(data, is_capa_focused)
        for metric_name, metric_value in key_metrics.items():
            if isinstance(metric_value, (int, float)):
                aggregated_insights.append(f"{metric_name}: {metric_value}")
        
        return "\n".join(aggregated_insights)
    
    def _analyze_data_dimensions(self, data: List[Dict[str, Any]]) -> List[str]:
        """Analyze the specific dimensions present in the data to focus insights"""
        
        insights = []
        
        # Check what dimensions are present in the data
        sample_row = data[0] if data else {}
        
        # Root cause analysis
        if any(col for col in sample_row.keys() if 'root_cause' in col.lower() or 'cause' in col.lower()):
            root_cause_analysis = self.data_analyzer.analyze_root_cause_patterns(data)
            insights.extend(root_cause_analysis['insights'])
        
        # Site analysis
        if any(col for col in sample_row.keys() if 'site' in col.lower() or 'location' in col.lower()):
            site_analysis = self.data_analyzer.analyze_site_performance(data)
            insights.extend(site_analysis['insights'])
        
        # Risk analysis
        if any(col for col in sample_row.keys() if 'risk' in col.lower() or 'classification' in col.lower()):
            risk_analysis = self.data_analyzer.analyze_risk_distribution(data)
            insights.extend(risk_analysis['insights'])
        
        # Effectiveness analysis
        if any(col for col in sample_row.keys() if 'effectiveness' in col.lower() or 'success' in col.lower()):
            effectiveness_analysis = self.data_analyzer.analyze_capa_effectiveness(data)
            insights.extend(effectiveness_analysis['insights'])
        
        return insights
    
    def _analyze_capa_specific_data(self, data: List[Dict[str, Any]]) -> List[str]:
        """Analyze CAPA-specific metrics and patterns"""
        
        capa_insights = []
        
        # CAPA effectiveness analysis
        capa_analysis = self.data_analyzer.analyze_capa_effectiveness(data)
        capa_insights.extend(capa_analysis['insights'])
        
        # CAPA success rates analysis
        effective_counts = [row.get('EFFECTIVE_CAPA_COUNT') or row.get('EFFECTIVE_COUNT') 
                           for row in data if (row.get('EFFECTIVE_CAPA_COUNT') is not None or 
                                             row.get('EFFECTIVE_COUNT') is not None)]
        
        ineffective_counts = [row.get('INEFFECTIVE_CAPA_COUNT') or row.get('INEFFECTIVE_COUNT') 
                             for row in data if (row.get('INEFFECTIVE_CAPA_COUNT') is not None or 
                                               row.get('INEFFECTIVE_COUNT') is not None)]
        
        # Filter out None values
        effective_counts = [count for count in effective_counts if count is not None]
        ineffective_counts = [count for count in ineffective_counts if count is not None]
        
        if effective_counts and ineffective_counts:
            total_effective = sum(effective_counts)
            total_ineffective = sum(ineffective_counts)
            total_capas = total_effective + total_ineffective
            
            if total_capas > 0:
                success_rate = (total_effective / total_capas) * 100
                capa_insights.append(f"CAPA SUCCESS RATE: {total_effective}/{total_capas} CAPAs effective ({success_rate:.1f}% success rate)")
        
        return capa_insights
    
    async def _generate_dynamic_insights(self, data_summary: str, user_query: str, 
                                       is_capa_focused: bool = False) -> str:
        """Generate insights using LLM analysis of pre-aggregated data"""
        
        # Extract the specific focus from the user query
        query_focus = self._extract_query_focus(user_query)
        
        # Detect if user applied filters that limit certain dimensions
        filtered_dimensions = self._detect_filtered_dimensions(user_query)
        
        focus_instruction = ""
        if is_capa_focused:
            focus_instruction = """
            
            SPECIAL CAPA ANALYSIS FOCUS:
            This is a CAPA-focused query. Structure your analysis to prioritize:
            1. CAPA effectiveness metrics and performance
            2. CAPA success rates and improvement opportunities
            3. Comparison of CAPA performance across sites/categories
            4. Deviation data as supporting context for CAPA analysis
            
            Lead with CAPA insights, then provide deviation context as needed.
            """
        
        # Check if this is filtered data by looking for filter indicators in data_summary
        is_filtered_data = "FILTER APPLIED:" in data_summary
        
        if is_filtered_data:
            system_prompt = f"""You are a pharmaceutical data analyst. Your task is to interpret pre-calculated data summaries and provide insights in natural language.

CRITICAL - THIS IS FILTERED DATA ANALYSIS:
The user has applied filters to limit the data to specific values. Your job is to analyze the REMAINING DIVERSE DIMENSIONS, not the filtered dimension.

FILTERED DATA ANALYSIS RULES:
1. ACKNOWLEDGE THE FILTER: Start by briefly acknowledging what filter was applied (look for "FILTER APPLIED:" in the data)
2. FOCUS ON DIVERSITY: Analyze dimensions that have multiple values and show meaningful patterns
3. IGNORE FILTERED DIMENSIONS: Do NOT analyze dimensions that have only one value due to filtering
4. PROVIDE ACTIONABLE INSIGHTS: Focus on patterns that can guide decision-making

IMPORTANT FORMATTING REQUIREMENTS:
1. Structure your response with numbered insights (1., 2., 3.)
2. Each insight should have a clear title followed by a colon
3. Use double line breaks between insights for better readability
4. Keep each insight focused and concise (2-3 sentences max)
5. Use pharmaceutical terminology appropriately

CRITICAL - PROVIDE CONCRETE FACTS, NOT GENERIC STATEMENTS:
- Always include specific numbers, percentages, and comparisons
- Example: "Site A has 45 cases (32.1%) vs Site B with 23 cases (16.4%)" NOT "Site A performs better than Site B"

{focus_instruction}
"""
        else:
            system_prompt = f"""You are a pharmaceutical data analyst. Your task is to interpret pre-calculated data summaries and provide insights in natural language.

CRITICAL REQUIREMENT - STAY STRICTLY FOCUSED ON THE USER'S SPECIFIC QUESTION:
- The user asked specifically about: "{user_query}"
- Your analysis MUST be directly relevant to what they asked
- Do NOT provide generic analysis - focus ONLY on their specific question

IMPORTANT FORMATTING REQUIREMENTS:
1. Structure your response with numbered insights (1., 2., 3.)
2. Each insight should have a clear title followed by a colon
3. Use double line breaks between insights for better readability
4. Keep each insight focused and concise (2-3 sentences max)
5. Use pharmaceutical terminology appropriately

CRITICAL - PROVIDE CONCRETE FACTS, NOT GENERIC STATEMENTS:
- Always include specific numbers, percentages, and comparisons
- Example: "Site A has 45 cases (32.1%) vs Site B with 23 cases (16.4%)" NOT "Site A performs better than Site B"

QUERY FOCUS ANALYSIS:
{query_focus}

{focus_instruction}
"""
        
        user_prompt = f"""Here are pre-calculated statistics and aggregations from pharmaceutical data:

{data_summary}

Original user query: "{user_query}"

Please provide 2-3 key insights by interpreting these pre-calculated statistics. Format your response as numbered insights with clear titles:

1. [Title directly related to user's question]: [Analysis and implications]

2. [Title directly related to user's question]: [Analysis and implications]  

3. [Title directly related to user's question]: [Analysis and implications]

{'Focus primarily on CAPA effectiveness patterns and performance insights.' if is_capa_focused else ''}"""
        
        try:
            response = await self.llm_service.generate_response_async(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=0.3
            )
            return response.strip()
        except Exception as e:
            logger.error(f"❌ Error generating dynamic insights: {e}")
            return "Unable to generate insights at this time."
    
    def _extract_query_focus(self, user_query: str) -> str:
        """Extract the specific focus/dimension the user is asking about"""
        
        query_lower = user_query.lower()
        
        # Define focus patterns
        focus_patterns = {
            "root_cause": ["root cause", "root-cause", "cause category", "cause analysis", "why", "reason"],
            "site": ["site", "location", "facility", "plant", "manufacturing site", "across sites"],
            "time_trends": ["trend", "over time", "timeline", "temporal", "monthly", "yearly", "seasonal"],
            "effectiveness": ["effectiveness", "effective", "success", "performance", "efficiency"],
            "risk": ["risk", "severity", "critical", "major", "minor", "classification"],
            "status": ["status", "open", "closed", "progress", "completion"],
            "product": ["product", "batch", "manufacturing", "production"],
            "capa": ["capa", "corrective", "preventive", "action"],
            "deviation_type": ["deviation type", "type of deviation", "category of deviation"],
            "comparison": ["compare", "comparison", "versus", "vs", "between", "across"]
        }
        
        # Find matching patterns
        detected_focuses = []
        for focus, patterns in focus_patterns.items():
            if any(pattern in query_lower for pattern in patterns):
                detected_focuses.append(focus)
        
        # Generate focus description
        if not detected_focuses:
            return "General analysis of the data patterns and key metrics"
        
        focus_descriptions = {
            "root_cause": "Root cause analysis - examining patterns by root cause categories and their implications",
            "site": "Site performance analysis - comparing performance across different manufacturing sites",
            "time_trends": "Temporal trend analysis - examining patterns and changes over time",
            "effectiveness": "Effectiveness analysis - evaluating success rates and performance metrics",
            "risk": "Risk analysis - examining risk classifications, severity levels, and their distributions",
            "status": "Status analysis - examining completion rates, open/closed patterns, and workflow efficiency",
            "product": "Product/batch analysis - examining patterns related to specific products or manufacturing batches",
            "capa": "CAPA analysis - examining Corrective and Preventive Action effectiveness and patterns",
            "deviation_type": "Deviation type analysis - examining patterns by different types of deviations",
            "comparison": "Comparative analysis - examining differences and similarities between categories"
        }
        
        # Return the most relevant focus
        primary_focus = detected_focuses[0]
        description = focus_descriptions.get(primary_focus, "General analysis")
        
        if len(detected_focuses) > 1:
            secondary_focuses = [focus_descriptions.get(f, f) for f in detected_focuses[1:]]
            description += f" with additional consideration of: {', '.join(secondary_focuses)}"
        
        return description
    
    def _detect_filtered_dimensions(self, user_query: str) -> List[str]:
        """Detect which dimensions the user has filtered to specific values"""
        
        query_lower = user_query.lower()
        filtered_dimensions = []
        
        # Detect specific filters in the query
        filter_patterns = {
            "root_cause": ["equipment", "human error", "environmental", "process gap", "material"],
            "risk": ["critical", "major", "minor", "high risk", "low risk"],
            "status": ["open", "closed", "in progress", "pending"],
            "site": ["site", "plant", "facility", "manufacturing"],
            "product": ["product", "batch"],
            "capa": ["effective", "ineffective", "successful"]
        }
        
        # Look for "only", "for X", "with X" patterns that indicate filtering
        filter_indicators = ["only", "for ", "with ", "where ", "having "]
        
        has_filter_indicator = any(indicator in query_lower for indicator in filter_indicators)
        
        if has_filter_indicator:
            for dimension, keywords in filter_patterns.items():
                if any(keyword in query_lower for keyword in keywords):
                    filtered_dimensions.append(dimension)
        
        return filtered_dimensions