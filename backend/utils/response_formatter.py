"""
Response Formatting Utilities
Centralized response generation and formatting functions
"""
from typing import Dict, Any, List, Optional
import logging
import re
import os
import yaml

logger = logging.getLogger(__name__)


class ResponseFormatter:
    """Centralized response formatting utilities"""
    
    def __init__(self):
        """Initialize with column name mappings from semantic model"""
        self.column_mappings = self._load_column_mappings()
    
    def _load_column_mappings(self) -> Dict[str, str]:
        """Load column name mappings from semantic model configuration"""
        try:
            config_path = os.path.join(os.path.dirname(__file__), '..', 'semantic', 'config', 'complete_schema_structure.yaml')
            
            with open(config_path, 'r', encoding='utf-8') as file:
                config_data = yaml.safe_load(file)
            
            mappings = {}
            column_definitions = config_data.get('column_definitions', {})
            
            for col_name, col_info in column_definitions.items():
                business_name = col_info.get('business_name', col_name)
                if business_name:
                    mappings[col_name] = business_name
            
            logger.info(f"✅ Loaded {len(mappings)} column name mappings")
            return mappings
            
        except Exception as e:
            logger.error(f"❌ Error loading column mappings: {e}")
            return {}
    
    def get_natural_column_name(self, technical_name: str) -> str:
        """Convert technical column name to natural business name"""
        return self.column_mappings.get(technical_name, technical_name.replace('_', ' ').title())
    
    def format_filter_description(self, filter_desc: str) -> str:
        """Convert technical filter descriptions to natural language"""
        # Replace technical column names with natural names
        natural_desc = filter_desc
        
        # Common technical to natural mappings for filters
        replacements = {
            'DEVIATION_OPENED_DT': 'deviation date',
            'CAPA_OPENED_DT': 'CAPA date',
            'FINAL_RISK_CLASSIFICATION': 'risk level',
            'ROOT_CAUSE_CATEGORY': 'root cause',
            'SITE_NAME': 'site',
            'PRODUCT_NAME': 'product'
        }
        
        for tech_name, natural_name in replacements.items():
            natural_desc = natural_desc.replace(tech_name, natural_name)
        
        return natural_desc
    
    def sort_data_by_date(self, data: List[Dict[str, Any]], is_capa_focused: bool) -> List[Dict[str, Any]]:
        """Sort data by date in descending order (newest first)"""
        if not data:
            return data
        
        # Determine which date column to use for sorting
        date_column = None
        if is_capa_focused:
            # For CAPA queries, look for CAPA date columns
            for col in ['CAPA_OPENED_DT', 'CAPA_CLOSED_DT', 'OPENED_DT']:
                if col in data[0]:
                    date_column = col
                    break
        else:
            # For deviation queries, look for deviation date columns
            for col in ['DEVIATION_OPENED_DT', 'DATE_OF_OCCURRENCE', 'DEVIATION_CLOSED_DT']:
                if col in data[0]:
                    date_column = col
                    break
        
        if not date_column:
            return data  # No date column found, return unsorted
        
        try:
            # Sort by date in descending order (newest first)
            sorted_data = sorted(data, key=lambda x: x.get(date_column) or '', reverse=True)
            logger.info(f"✅ Data sorted by {date_column} (descending)")
            return sorted_data
        except Exception as e:
            logger.error(f"❌ Error sorting data by {date_column}: {e}")
            return data
    
    def truncate_description_columns(self, data: List[Dict[str, Any]], max_length: int = 100) -> List[Dict[str, Any]]:
        """Truncate description columns identified dynamically based on content and names"""
        if not data:
            return data
        
        # Identify description columns dynamically
        description_columns = []
        sample_size = min(10, len(data))  # Check first 10 rows for analysis
        
        for key in data[0].keys():
            is_description_column = False
            
            # 1. Check column name for description keywords
            name_keywords = ['description', 'summary', 'comment', 'note', 'detail', 'remark', 'explanation', 'reason']
            if any(keyword in key.lower() for keyword in name_keywords):
                is_description_column = True
            
            # 2. Analyze content characteristics in sample rows
            if not is_description_column:
                text_lengths = []
                word_counts = []
                
                for i in range(sample_size):
                    if i < len(data) and key in data[i] and data[i][key]:
                        value = str(data[i][key])
                        text_lengths.append(len(value))
                        word_counts.append(len(value.split()))
                
                if text_lengths:
                    avg_length = sum(text_lengths) / len(text_lengths)
                    avg_words = sum(word_counts) / len(word_counts)
                    
                    # Heuristics for description columns:
                    # - Average length > 50 characters
                    # - Average word count > 5 words
                    # - Contains sentences (has periods, commas, etc.)
                    has_punctuation = any('.' in str(data[i].get(key, '')) or ',' in str(data[i].get(key, '')) 
                                        for i in range(min(3, len(data))))
                    
                    if avg_length > 50 and (avg_words > 5 or has_punctuation):
                        is_description_column = True
            
            if is_description_column:
                description_columns.append(key)
        
        if not description_columns:
            return data  # No description columns found
        
        # Truncate identified description columns
        truncated_data = []
        for row in data:
            new_row = row.copy()
            for col in description_columns:
                if col in new_row and new_row[col]:
                    original_text = str(new_row[col])
                    if len(original_text) > max_length:
                        # Smart truncation - try to end at word boundary
                        truncated = original_text[:max_length]
                        last_space = truncated.rfind(' ')
                        if last_space > max_length * 0.8:  # If we can find a space in the last 20%
                            truncated = truncated[:last_space]
                        new_row[col] = truncated + "..."
            truncated_data.append(new_row)
        
        if description_columns:
            logger.info(f"✅ Identified and truncated {len(description_columns)} description columns: {description_columns}")
        
        return truncated_data
    
    def format_column_headers(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Format column headers for better display (natural names + line breaks)"""
        if not data:
            return data
        
        formatted_data = []
        for row in data:
            new_row = {}
            for key, value in row.items():
                # Get natural column name
                natural_name = self.get_natural_column_name(key)
                
                # Add line breaks for multi-word headers (for frontend display)
                if len(natural_name.split()) > 2:
                    # Split long headers into multiple lines
                    words = natural_name.split()
                    if len(words) > 3:
                        mid_point = len(words) // 2
                        formatted_name = ' '.join(words[:mid_point]) + '\n' + ' '.join(words[mid_point:])
                    else:
                        formatted_name = natural_name
                else:
                    formatted_name = natural_name
                
                new_row[formatted_name] = value
            formatted_data.append(new_row)
        
        return formatted_data
    
    @staticmethod
    def prioritize_columns_for_display(data: List[Dict[str, Any]], query_type: str, 
                                     is_capa_focused: bool, user_query: str) -> List[Dict[str, Any]]:
        """Prioritize and reorder columns based on query focus (CAPA vs Deviation)"""
        
        if not data:
            return data
        
        # Define column priorities based on query focus
        if is_capa_focused or 'capa' in user_query.lower():
            # For CAPA queries: CAPA info first, then deviation context
            priority_columns = [
                # Primary CAPA identification
                'CAPA_ID', 'CAPA_NAME', 'CAPA_TYPE',
                
                # CAPA dates and timeline
                'CAPA_OPENED_DT', 'CAPA_CLOSED_DT', 'PLANNED_IMPLEMENTATION_DATE', 'CAPA_DT_TO_CLOSE',
                
                # CAPA descriptive fields
                'CAPA_DESCRIPTION', 'CAPA_SUMMARY', 'RESP_NM', 'CAPA_CATEGORY',
                
                # CAPA effectiveness and metrics
                'CAPA_EFFECTIVENESS_SCORE', 'AVG_EFFECTIVENESS', 'EFFECTIVENESS_PERCENTAGE',
                
                # Related deviation context (secondary)
                'PR_ID', 'DEVIATION_OPENED_DT', 'DEVIATION_CLOSED_DT',
                'PRODUCT_NAME', 'SITE_NAME', 'ROOT_CAUSE_CATEGORY', 'ROOT_CAUSE_DESCRIPTION',
                'FINAL_RISK_CLASSIFICATION', 'DEVIATION_STATUS', 'DEVIATION_TYPE'
            ]
        else:
            # For deviation queries: deviation info first, then CAPA context
            priority_columns = [
                # Primary deviation identification
                'PR_ID', 'DEVIATION_TYPE', 'DEVIATION_STATUS',
                
                # Deviation dates and timeline
                'DEVIATION_OPENED_DT', 'DEVIATION_CLOSED_DT', 'DEVIATION_DT_TO_CLOSE',
                
                # Deviation descriptive fields
                'PRODUCT_NAME', 'PRODUCT_CODE', 'SITE_NAME', 'REGION', 'COUNTRY',
                'ROOT_CAUSE_CATEGORY', 'ROOT_CAUSE_DESCRIPTION', 'DEVIATION_DESCRIPTION',
                
                # Deviation metrics and risk
                'FINAL_RISK_CLASSIFICATION', 'FINAL_RISK_SCORE', 'DEVIATION_SEVERITY_SCORE',
                'EQUIPMENT_TYPE', 'OPERATION_NAME', 'BATCH_ID',
                
                # Related CAPA context (secondary)
                'CAPA_ID', 'CAPA_NAME', 'CAPA_TYPE', 'CAPA_OPENED_DT', 'CAPA_CLOSED_DT',
                'CAPA_EFFECTIVENESS_SCORE', 'CAPA_DESCRIPTION'
            ]
        
        # Reorder each record's columns based on priority
        reordered_data = []
        for record in data:
            reordered_record = {}
            
            # Add columns in priority order (if they exist in the record)
            for col in priority_columns:
                if col in record:
                    reordered_record[col] = record[col]
            
            # Add any remaining columns that weren't in the priority list
            for col, value in record.items():
                if col not in reordered_record:
                    reordered_record[col] = value
            
            reordered_data.append(reordered_record)
        
        logger.info(f"📋 Reordered columns for {'CAPA' if is_capa_focused else 'deviation'} focus")
        return reordered_data
    
    @staticmethod
    def sanitize_response(response: str) -> str:
        """Remove any technical details, SQL, or error codes from user-facing responses"""
        
        logger.info(f"🧹 Sanitizing response - has newlines: {chr(10) in response}")
        
        # Remove SQL-related terms and error codes
        sensitive_patterns = [
            r'SQL.*?error.*?:.*?(?=\.|$)',
            r'error.*?line.*?\d+.*?position.*?\d+',
            r'SELECT.*?FROM.*?WHERE.*?(?=\.|$)',
            r'INSERT.*?INTO.*?(?=\.|$)',
            r'UPDATE.*?SET.*?(?=\.|$)',
            r'DELETE.*?FROM.*?(?=\.|$)',
            r'\d{6}\s*\(\d+\):.*?(?=\.|$)',
            r'compilation error.*?(?=\.|$)',
            r'invalid identifier.*?(?=\.|$)',
            r'VW_.*?_DATA',
            r'PUBLISH_LAYER\.',
            r'aggregate.*?group by.*?clause'
        ]
        
        sanitized = response
        
        for pattern in sensitive_patterns:
            sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE | re.DOTALL)
        
        # Clean up extra spaces but preserve line breaks
        sanitized = re.sub(r'[ \t]+', ' ', sanitized)  # Only spaces and tabs, not newlines
        sanitized = re.sub(r'\.\s*\.', '.', sanitized)
        sanitized = sanitized.strip()
        
        logger.info(f"🧹 Sanitized response - has newlines: {chr(10) in sanitized}")
        
        # If response is now empty or too short, provide generic message
        if len(sanitized) < 10:
            sanitized = "I'm sorry, I encountered an issue processing your request. Please try rephrasing your question."
        
        return sanitized
    
    @staticmethod
    def format_insights_for_html(insights: str) -> str:
        """Format insights text for better HTML display with proper structure"""
        
        if not insights:
            return insights
        
        # Split insights into paragraphs and format them
        paragraphs = insights.split('\n\n')
        formatted_paragraphs = []
        
        for paragraph in paragraphs:
            paragraph = paragraph.strip()
            if not paragraph:
                continue
            
            # Check if paragraph starts with a number (like "1.", "2.", "3.")
            if paragraph and paragraph[0].isdigit() and '. ' in paragraph[:5]:
                # This is a numbered insight - format as a section
                parts = paragraph.split('. ', 1)
                if len(parts) == 2:
                    number = parts[0]
                    content = parts[1]
                    
                    # Look for a title in the content (text before first colon)
                    if ':' in content:
                        title_parts = content.split(':', 1)
                        title = title_parts[0].strip()
                        body = title_parts[1].strip()
                        formatted_paragraphs.append(f"||**{number}. {title}:**|| {body}")
                    else:
                        formatted_paragraphs.append(f"||**{number}.** {content}")
                else:
                    formatted_paragraphs.append(paragraph)
            else:
                # Check if paragraph has a bold title (text in **bold** at start)
                if paragraph.startswith('**') and '**' in paragraph[2:]:
                    # Find the end of the bold section
                    end_bold = paragraph.find('**', 2)
                    if end_bold != -1:
                        title = paragraph[2:end_bold]
                        rest = paragraph[end_bold+2:].strip()
                        if rest.startswith(':'):
                            rest = rest[1:].strip()
                        formatted_paragraphs.append(f"||**{title}:**|| {rest}")
                    else:
                        formatted_paragraphs.append(paragraph)
                else:
                    # Regular paragraph - just add line breaks
                    formatted_paragraphs.append(f"|| {paragraph}")
        
        return ''.join(formatted_paragraphs)
    
    @staticmethod
    def generate_transactional_response(data: List[Dict[str, Any]], count: int, 
                                      user_query: str, filter_info: str = "", 
                                      sql_result: Dict[str, Any] = None) -> str:
        """Generate response for transactional data queries"""
        
        is_capa_focused = sql_result and sql_result.get("is_capa_focused", False)
        
        if is_capa_focused:
            response = f"Found {count} CAPA records matching your query{filter_info}."
            
            # Add CAPA-specific insights
            effective_capas = sum(1 for row in data if row.get('CAPA_EFFECTIVENESS_SCORE', 0) >= 0.8)
            if effective_capas > 0:
                effectiveness_rate = (effective_capas / count) * 100
                response += f" {effective_capas} CAPAs ({effectiveness_rate:.1f}%) show high effectiveness (≥80%)."
            
            # Add status information for CAPAs
            open_count = sum(1 for row in data if row.get('DEVIATION_STATUS') == 'open')
            if open_count > 0:
                response += f" {open_count} associated deviations are still open and may need CAPA review."
        else:
            response = f"Found {count} deviation records matching your query{filter_info}."
            
            # Add contextual information based on data content
            high_risk_count = sum(1 for row in data if row.get('FINAL_RISK_CLASSIFICATION') == 'Critical')
            if high_risk_count > 0:
                response += f" {high_risk_count} of these are classified as critical risk and require immediate attention."
            
            # Add status information
            open_count = sum(1 for row in data if row.get('DEVIATION_STATUS') == 'open')
            if open_count > 0:
                response += f" {open_count} deviations are still open and require attention."
        
        # Add site information if available
        sites = set(row.get('SITE_NAME') for row in data if row.get('SITE_NAME'))
        if sites and len(sites) > 1:
            response += f" The results span across {len(sites)} manufacturing sites."
        
        return response
    
    @staticmethod
    def generate_trends_response(data: List[Dict[str, Any]], count: int, 
                               user_query: str, filter_info: str = "", 
                               sql_result: Dict[str, Any] = None) -> str:
        """Generate response for trends queries"""
        
        is_capa_focused = sql_result and sql_result.get("is_capa_focused", False)
        
        if is_capa_focused:
            response = f"Created CAPA effectiveness trend chart with {count} monthly data points{filter_info}."
            
            # Analyze CAPA trend patterns
            if data:
                # Check if we have effectiveness data
                effectiveness_values = [row.get('AVG_EFFECTIVENESS') for row in data if row.get('AVG_EFFECTIVENESS') is not None]
                if effectiveness_values:
                    avg_effectiveness = sum(effectiveness_values) / len(effectiveness_values)
                    response += f" Average CAPA effectiveness across the period is {avg_effectiveness:.1%}."
                    
                    # Check for improvement trend (simple comparison of first vs last)
                    if len(effectiveness_values) >= 2:
                        if effectiveness_values[-1] > effectiveness_values[0]:
                            response += " The trend shows improving CAPA effectiveness over time."
                        elif effectiveness_values[-1] < effectiveness_values[0]:
                            response += " The trend indicates declining CAPA effectiveness that may need attention."
        else:
            response = f"Created deviation trend chart with {count} monthly data points{filter_info}."
            
            # Analyze deviation trend patterns
            if data:
                total_values = [row.get('TOTAL_DEVIATIONS') for row in data if row.get('TOTAL_DEVIATIONS') is not None]
                if total_values:
                    total_deviations = sum(total_values)
                    avg_monthly = total_deviations / len(total_values)
                    response += f" Total of {total_deviations} deviations with an average of {avg_monthly:.1f} per month."
                    
                    # Check for trend direction
                    if len(total_values) >= 2:
                        recent_avg = sum(total_values[-3:]) / min(3, len(total_values[-3:]))
                        early_avg = sum(total_values[:3]) / min(3, len(total_values[:3]))
                        
                        if recent_avg > early_avg * 1.1:  # 10% increase
                            response += " Recent months show an increasing trend that may require investigation."
                        elif recent_avg < early_avg * 0.9:  # 10% decrease
                            response += " Recent months show a positive decreasing trend in deviation counts."
        
        response += " The timeline visualization helps identify seasonal patterns and improvement opportunities."
        return response
    
    @staticmethod
    def generate_analysis_response(data: List[Dict[str, Any]], count: int, 
                                 user_query: str, filter_info: str = "", 
                                 sql_result: Dict[str, Any] = None) -> str:
        """Generate response for analysis queries"""
        
        is_capa_focused = sql_result and sql_result.get("is_capa_focused", False)
        chart_type = sql_result.get("chart_type", "chart") if sql_result else "chart"
        
        if is_capa_focused:
            response = f"Created CAPA effectiveness analysis {chart_type} with {count} data points{filter_info}."
            
            # Analyze CAPA performance distribution
            if data:
                # Find best and worst performing categories
                effectiveness_data = [(row.get('SITE_NAME', 'Unknown'), row.get('AVG_EFFECTIVENESS', 0)) 
                                    for row in data if row.get('AVG_EFFECTIVENESS') is not None]
                
                if effectiveness_data:
                    best_performer = max(effectiveness_data, key=lambda x: x[1])
                    worst_performer = min(effectiveness_data, key=lambda x: x[1])
                    
                    response += f" {best_performer[0]} shows the highest CAPA effectiveness at {best_performer[1]:.1%}, while {worst_performer[0]} has the lowest at {worst_performer[1]:.1%}."
                    
                    # Check for concerning performance
                    low_performers = [item for item in effectiveness_data if item[1] < 0.6]
                    if low_performers:
                        response += f" {len(low_performers)} categories show concerning effectiveness below 60% and need improvement focus."
        else:
            response = f"Created deviation analysis {chart_type} with {count} data points{filter_info}."
            
            if data and chart_type == "pie":
                # For pie charts, analyze the distribution
                categories = [(row.get('CATEGORY', 'Unknown'), row.get('COUNT', 0)) for row in data]
                if categories:
                    dominant_category = max(categories, key=lambda x: x[1])
                    total_count = sum(item[1] for item in categories)
                    dominant_pct = (dominant_category[1] / total_count) * 100 if total_count > 0 else 0
                    
                    response += f" {dominant_category[0]} represents the largest category at {dominant_pct:.1f}% of all cases."
            elif data and chart_type == "bar":
                # For bar charts, analyze comparative performance
                site_data = [(row.get('SITE_NAME', 'Unknown'), row.get('DEVIATION_COUNT', 0)) 
                           for row in data if row.get('DEVIATION_COUNT') is not None]
                
                if site_data:
                    highest_site = max(site_data, key=lambda x: x[1])
                    lowest_site = min(site_data, key=lambda x: x[1])
                    
                    response += f" {highest_site[0]} has the highest count at {highest_site[1]}, while {lowest_site[0]} has the lowest at {lowest_site[1]}."
        
        response += " The breakdown provides insights for targeted improvement and resource allocation."
        return response
    
    @staticmethod
    def generate_data_facts_response(data: List[Dict[str, Any]], count: int, 
                                   user_query: str, filter_info: str = "") -> str:
        """Generate response for data facts queries"""
        
        response = f"Found {count} records matching your query{filter_info}."
        
        # Add contextual information based on data content
        high_risk_count = sum(1 for row in data if row.get('FINAL_RISK_CLASSIFICATION') == 'Critical')
        if high_risk_count > 0:
            response += f" {high_risk_count} of these are classified as critical risk and require immediate attention."
        
        # Add site information if available
        sites = set(row.get('SITE_NAME') for row in data if row.get('SITE_NAME'))
        if sites and len(sites) > 1:
            response += f" The results span across {len(sites)} manufacturing sites."
        
        # Add status information
        open_count = sum(1 for row in data if row.get('DEVIATION_STATUS') == 'open')
        if open_count > 0:
            response += f" {open_count} deviations are still open and require attention."
        
        return response
    
    @staticmethod
    def generate_visualization_response(data: List[Dict[str, Any]], count: int, 
                                      user_query: str, filter_info: str = "") -> str:
        """Generate response for visualization queries"""
        
        chart_type = "chart"
        if "line" in user_query.lower() or "trend" in user_query.lower():
            chart_type = "trend chart"
        elif "pie" in user_query.lower() or "distribution" in user_query.lower():
            chart_type = "distribution chart"
        elif "bar" in user_query.lower() or "compare" in user_query.lower():
            chart_type = "comparison chart"
        
        response = f"Created {chart_type} with {count} data points{filter_info}."
        
        # Add insights about the visualization
        if "trend" in user_query.lower() or "line" in user_query.lower():
            response += " The visualization reveals patterns over time that can help identify seasonal trends or improvement opportunities."
        elif "distribution" in user_query.lower() or "pie" in user_query.lower():
            response += " The breakdown provides insights into the relative frequency of different categories, helping prioritize focus areas."
        elif "compare" in user_query.lower() or "bar" in user_query.lower():
            response += " The comparison highlights performance differences and identifies top performers and areas needing attention."
        
        return response
    
    @staticmethod
    def get_default_suggestions() -> List[str]:
        """Get default suggestions for queries"""
        return [
            "What information can I get about deviations",
            "What can you tell me about CAPA data",
            "List high-risk deviations from last 3 months",
            "List all CAPAs from last month",
            "Show deviation trends over time",
            "Distribution of deviations by site",
            "Analyze CAPA effectiveness patterns"
        ]