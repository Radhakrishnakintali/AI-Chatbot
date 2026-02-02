"""
SQL Agent - Reduced LLM calls for better performance
Combines classification and SQL generation in a single LLM call
"""
import json
import os
import yaml
from typing import Dict, Any, List, Optional
from backend.ai.llm_service import llm_service
from backend.database.layered_connection import layered_db
from backend.utils.query_optimizer import QueryOptimizer, AsyncQueryExecutor
from backend.config.settings import settings
import logging

logger = logging.getLogger(__name__)


class SQLAgent:
    """Performance-optimized SQL agent with single LLM call per query"""
    
    def __init__(self):
        self.llm_service = llm_service
        self.db = layered_db
        self.query_optimizer = QueryOptimizer()
        self.async_executor = AsyncQueryExecutor(layered_db)
        self.reference_date = settings.get_reference_date()
        self.reference_date_str = settings.get_reference_date_str()
        
        # Load schema information from unified semantic model
        self.schema_info = self._load_schema_info()
        
        logger.info(f"🚀 SQL Agent initialized - reference date: {self.reference_date_str}")
        logger.info(f"📊 Schema loaded - main table: {self.schema_info.get('main_table_name', 'unknown')}")
    
    def _load_schema_info(self) -> Dict[str, Any]:
        """Load database schema information from Unified Semantic Model"""
        try:
            from backend.semantic.unified_semantic_model import unified_semantic_model
            
            # Get main table information
            main_table_name = unified_semantic_model.get_main_table_full_name()
            
            # Load column definitions directly from YAML config
            config_path = os.path.join(os.path.dirname(__file__), '..', 'semantic', 'config', 'complete_schema_structure.yaml')
            
            available_columns = []
            column_mappings = {}
            filterable_attributes = {}
            
            try:
                with open(config_path, 'r', encoding='utf-8') as file:
                    config_data = yaml.safe_load(file)
                
                # Get column definitions
                column_definitions = config_data.get('column_definitions', {})
                
                for col_name, col_info in column_definitions.items():
                    available_columns.append(col_name)
                    
                    # Create business name mapping
                    business_name = col_info.get('business_name', col_name)
                    if business_name:
                        column_mappings[business_name.lower()] = col_name
                    
                    # Create filterable attributes with sample values
                    sample_values = col_info.get('sample_values', [])
                    if sample_values:
                        filterable_attributes[col_name] = {
                            'business_name': business_name,
                            'data_type': col_info.get('data_type', 'TEXT'),
                            'sample_values': sample_values,
                            'category': col_info.get('category', 'unknown'),
                            'valid_values': col_info.get('valid_values', [])
                        }
                
                logger.info(f"✅ Loaded {len(column_definitions)} column definitions from YAML")
                
            except Exception as e:
                logger.error(f"❌ Error loading YAML config: {e}")
                # Fallback to basic columns
                available_columns = ["PR_ID", "PRODUCT_NAME", "SITE_NAME", "ROOT_CAUSE_CATEGORY", 
                                   "FINAL_RISK_CLASSIFICATION", "DEVIATION_OPENED_DT", "DEVIATION_STATUS"]
            
            # Get business concepts
            business_concepts = unified_semantic_model.get_business_concepts()
            
            schema_info = {
                "main_table_name": main_table_name,
                "available_columns": available_columns,
                "column_mappings": column_mappings,
                "filterable_attributes": filterable_attributes,
                "business_concepts": business_concepts,
                "database": unified_semantic_model.database,
                "layers": unified_semantic_model.layers,
                "reference_date": self.reference_date_str,
                "trends_start_date": settings.get_trends_start_date_str(),
                "table_start_date": settings.get_table_start_date_str()
            }
            
            logger.info(f"✅ Loaded unified semantic model - {len(available_columns)} columns available")
            logger.info(f"📊 Main table: {main_table_name}")
            logger.info(f"🔍 Filterable attributes: {len(filterable_attributes)} columns with sample values")
            logger.info(f"🗺️ Column mappings: {len(column_mappings)} business name mappings")
            return schema_info
            
        except Exception as e:
            logger.error(f"❌ Error loading semantic model: {e}")
            return self._get_fallback_schema_info()
    
    def _get_fallback_schema_info(self) -> Dict[str, Any]:
        """Fallback schema info if semantic model fails"""
        return {
            "main_table_name": "PUBLISH_LAYER.DEVIATION_AGGREGATION_DATA",
            "available_columns": [
                "PR_ID", "PRODUCT_NAME", "SITE_NAME", "ROOT_CAUSE_CATEGORY",
                "FINAL_RISK_CLASSIFICATION", "DEVIATION_OPENED_DT", "DEVIATION_STATUS"
            ],
            "relationships": {},
            "database": "DEVIATIONS_DEV",
            "reference_date": self.reference_date_str
        }
    
    async def convert_to_sql(self, user_query: str) -> Dict[str, Any]:
        """Convert natural language to SQL with hybrid approach for reliable risk term recognition"""
        
        try:
            logger.info(f"🚀 Processing query: '{user_query[:50]}...'")
            
            # Step 1: Pre-process query for reliable risk term recognition
            preprocessed_query = self._preprocess_risk_terminology(user_query)
            if preprocessed_query != user_query:
                logger.info(f"🔧 Risk terminology preprocessed: '{user_query}' → '{preprocessed_query}'")
            
            # Step 2: Single LLM call that does classification + SQL generation
            result = await self._generate_sql_with_classification(preprocessed_query)
            
            # Step 3: Post-process to ensure risk filters are applied correctly
            result = self._ensure_risk_filters_applied(result, user_query, preprocessed_query)
            
            # Step 4: Optimize the generated SQL
            if result.get("sql_query"):
                optimized_sql = self.query_optimizer.optimize_query(
                    result["sql_query"], 
                    result.get("query_type", "data_facts")
                )
                result["sql_query"] = optimized_sql
                logger.info("🔧 SQL query optimized for performance")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ SQL conversion error: {e}")
            return self._create_error_response(user_query, str(e))
    
    def _preprocess_risk_terminology(self, user_query: str) -> str:
        """Pre-process query to normalize risk terminology and CAPA status for reliable recognition"""
        
        # Create a mapping of problematic terms to reliable terms
        risk_mappings = {
            # High-risk variants → Critical
            'high-risk': 'critical risk',
            'high risk': 'critical risk', 
            'high-priority': 'critical risk',
            'high priority': 'critical risk',
            'high severity': 'critical risk',
            'high impact': 'critical risk',
            
            # Ensure other terms are preserved
            'critical': 'critical',
            'major': 'major', 
            'minor': 'minor',
            'low-risk': 'minor risk',
            'low risk': 'minor risk'
        }
        
        # CAPA status mappings for better recognition
        capa_status_mappings = {
            'open capas': 'active capas',
            'pending capas': 'active capas',
            'closed capas': 'completed capas',
            'finished capas': 'completed capas'
        }
        
        # Deviation status mappings for better recognition
        deviation_status_mappings = {
            'open deviation': 'active deviation',
            'open deviations': 'active deviations',
            'pending deviation': 'active deviation',
            'pending deviations': 'active deviations',
            'closed deviation': 'completed deviation',
            'closed deviations': 'completed deviations'
        }
        
        preprocessed_query = user_query.lower()
        original_query = user_query
        
        # Apply risk term mappings
        for problematic_term, reliable_term in risk_mappings.items():
            if problematic_term in preprocessed_query:
                # Replace while preserving case of surrounding text
                import re
                pattern = re.compile(re.escape(problematic_term), re.IGNORECASE)
                preprocessed_query = pattern.sub(reliable_term, preprocessed_query)
                logger.info(f"🔧 Mapped '{problematic_term}' → '{reliable_term}' in query")
        
        # Apply CAPA status mappings
        for problematic_term, reliable_term in capa_status_mappings.items():
            if problematic_term in preprocessed_query:
                import re
                pattern = re.compile(re.escape(problematic_term), re.IGNORECASE)
                preprocessed_query = pattern.sub(reliable_term, preprocessed_query)
                logger.info(f"🔧 Mapped CAPA status '{problematic_term}' → '{reliable_term}' in query")
        
        # Apply deviation status mappings
        for problematic_term, reliable_term in deviation_status_mappings.items():
            if problematic_term in preprocessed_query:
                import re
                pattern = re.compile(re.escape(problematic_term), re.IGNORECASE)
                preprocessed_query = pattern.sub(reliable_term, preprocessed_query)
                logger.info(f"🔧 Mapped deviation status '{problematic_term}' → '{reliable_term}' in query")
        
        return preprocessed_query
    
    def _ensure_risk_filters_applied(self, result: Dict[str, Any], original_query: str, preprocessed_query: str) -> Dict[str, Any]:
        """Post-process to ensure risk filters and CAPA status filters are correctly applied in SQL"""
        
        if not result.get("sql_query"):
            return result
        
        sql_query = result["sql_query"]
        query_lower = original_query.lower()
        
        # Check if risk terms were mentioned but not applied in SQL
        risk_terms_mentioned = any(term in query_lower for term in [
            'high-risk', 'high risk', 'high-priority', 'high priority',
            'critical', 'major', 'minor', 'low-risk', 'low risk'
        ])
        
        # Check if CAPA status terms were mentioned but not applied in SQL
        capa_status_mentioned = any(term in query_lower for term in [
            'open capa', 'closed capa', 'pending capa', 'completed capa',
            'active capa', 'finished capa'
        ])
        
        # Check if deviation status terms were mentioned but not applied in SQL
        deviation_status_mentioned = any(term in query_lower for term in [
            'open deviation', 'closed deviation', 'pending deviation', 'completed deviation',
            'active deviation', 'finished deviation'
        ])
        
        # Check if risk filter is already in SQL
        risk_filter_applied = any(term in sql_query.upper() for term in [
            'FINAL_RISK_CLASSIFICATION', 'FINAL_RISK_SCORE'
        ])
        
        # Check if CAPA status filter is already in SQL
        capa_status_filter_applied = any(term in sql_query.upper() for term in [
            'CAPA_CLOSED_DT IS NULL', 'CAPA_CLOSED_DT IS NOT NULL'
        ])
        
        # Check if deviation status filter is already in SQL
        deviation_status_filter_applied = any(term in sql_query.upper() for term in [
            'DEVIATION_STATUS', 'DEVIATION_CLOSED_DT IS NULL', 'DEVIATION_CLOSED_DT IS NOT NULL'
        ])
        
        # Apply missing risk filters
        if risk_terms_mentioned and not risk_filter_applied:
            logger.warning(f"⚠️ Risk term mentioned but no risk filter in SQL - attempting correction")
            
            # Determine the correct risk filter based on original query
            risk_filter = None
            if any(term in query_lower for term in ['high-risk', 'high risk', 'high-priority', 'high priority']):
                risk_filter = "FINAL_RISK_CLASSIFICATION = 'Critical'"
                logger.info(f"🔧 Adding Critical risk filter for high-risk terms")
            elif 'critical' in query_lower:
                risk_filter = "FINAL_RISK_CLASSIFICATION = 'Critical'"
            elif 'major' in query_lower:
                risk_filter = "FINAL_RISK_CLASSIFICATION = 'Major'"
            elif any(term in query_lower for term in ['minor', 'low-risk', 'low risk']):
                risk_filter = "FINAL_RISK_CLASSIFICATION = 'Minor'"
            
            if risk_filter:
                sql_query = self._add_filter_to_sql(sql_query, risk_filter)
                result["sql_query"] = sql_query
                
                # Update filters_applied description
                current_filters = result.get("filters_applied", "")
                if current_filters:
                    result["filters_applied"] = f"{current_filters}, {risk_filter}"
                else:
                    result["filters_applied"] = risk_filter
                
                logger.info(f"✅ Risk filter added to SQL: {risk_filter}")
        
        # Apply missing CAPA status filters
        if capa_status_mentioned and not capa_status_filter_applied:
            logger.warning(f"⚠️ CAPA status term mentioned but no status filter in SQL - attempting correction")
            
            # Determine the correct CAPA status filter
            capa_status_filter = None
            if any(term in query_lower for term in ['open capa', 'pending capa', 'active capa']):
                capa_status_filter = "CAPA_CLOSED_DT IS NULL"
                logger.info(f"🔧 Adding open CAPA filter")
            elif any(term in query_lower for term in ['closed capa', 'completed capa', 'finished capa']):
                capa_status_filter = "CAPA_CLOSED_DT IS NOT NULL"
                logger.info(f"🔧 Adding closed CAPA filter")
            
            if capa_status_filter:
                sql_query = self._add_filter_to_sql(sql_query, capa_status_filter)
                result["sql_query"] = sql_query
                
                # Update filters_applied description
                current_filters = result.get("filters_applied", "")
                if current_filters:
                    result["filters_applied"] = f"{current_filters}, {capa_status_filter}"
                else:
                    result["filters_applied"] = capa_status_filter
                
                logger.info(f"✅ CAPA status filter added to SQL: {capa_status_filter}")
        
        # Apply missing deviation status filters
        if deviation_status_mentioned and not deviation_status_filter_applied:
            logger.warning(f"⚠️ Deviation status term mentioned but no status filter in SQL - attempting correction")
            
            # Determine the correct deviation status filter
            deviation_status_filter = None
            if any(term in query_lower for term in ['open deviation', 'pending deviation', 'active deviation']):
                deviation_status_filter = "DEVIATION_STATUS = 'open'"
                logger.info(f"🔧 Adding open deviation filter")
            elif any(term in query_lower for term in ['closed deviation', 'completed deviation', 'finished deviation']):
                deviation_status_filter = "DEVIATION_STATUS = 'closed'"
                logger.info(f"🔧 Adding closed deviation filter")
            
            if deviation_status_filter:
                sql_query = self._add_filter_to_sql(sql_query, deviation_status_filter)
                result["sql_query"] = sql_query
                
                # Update filters_applied description
                current_filters = result.get("filters_applied", "")
                if current_filters:
                    result["filters_applied"] = f"{current_filters}, {deviation_status_filter}"
                else:
                    result["filters_applied"] = deviation_status_filter
                
                logger.info(f"✅ Deviation status filter added to SQL: {deviation_status_filter}")
        
        return result
    
    def _add_filter_to_sql(self, sql_query: str, filter_condition: str) -> str:
        """Helper method to add a filter condition to SQL query with proper SQL syntax"""
        
        sql_upper = sql_query.upper()
        
        # Add filter to existing WHERE clause
        if 'WHERE' in sql_upper:
            sql_query = sql_query.replace('WHERE', f'WHERE {filter_condition} AND')
        else:
            # Need to add WHERE clause in correct position
            # SQL order: SELECT ... FROM ... WHERE ... GROUP BY ... HAVING ... ORDER BY ...
            
            # Find insertion point - WHERE must come before GROUP BY, HAVING, ORDER BY
            insertion_point = len(sql_query)
            
            # Check for GROUP BY (highest priority - WHERE must come before it)
            if 'GROUP BY' in sql_upper:
                insertion_point = sql_query.upper().find('GROUP BY')
            # Check for HAVING (WHERE must come before it)
            elif 'HAVING' in sql_upper:
                insertion_point = sql_query.upper().find('HAVING')
            # Check for ORDER BY (WHERE must come before it)
            elif 'ORDER BY' in sql_upper:
                insertion_point = sql_query.upper().find('ORDER BY')
            
            # Insert WHERE clause at the correct position
            if insertion_point < len(sql_query):
                sql_query = sql_query[:insertion_point].rstrip() + f' WHERE {filter_condition} ' + sql_query[insertion_point:]
            else:
                sql_query = sql_query + f' WHERE {filter_condition}'
        
        return sql_query
    
    def _ensure_default_time_filters(self, result: Dict[str, Any], user_query: str) -> Dict[str, Any]:
        """Ensure default time filters are applied when no user time range specified"""
        
        sql_query = result.get("sql_query", "")
        query_type = result.get("query_type", "transactional")
        
        if not sql_query:
            return result
        
        # Check if user specified their own time range
        user_time_specified = any(term in user_query.lower() for term in [
            'from', 'to', 'between', 'since', 'until', 'before', 'after',
            'january', 'february', 'march', 'april', 'may', 'june',
            'july', 'august', 'september', 'october', 'november', 'december',
            '2023', '2024', '2025', '2026'
        ])
        
        # Check if SQL already has time filters
        has_time_filter = any(term in sql_query.upper() for term in [
            'DEVIATION_OPENED_DT', 'CAPA_OPENED_DT', 'DATEADD', 'DATE_TRUNC'
        ])
        
        # If user didn't specify time and SQL doesn't have time filter, add default
        if not user_time_specified and not has_time_filter:
            logger.info(f"⏰ Adding default time filter for query type: {query_type}")
            
            # Determine appropriate time filter with both start and end dates
            if query_type in ["visualization"]:
                # Use 24-month range for trends
                start_date = settings.get_trends_start_date_str()
                time_filter = f"DEVIATION_OPENED_DT >= '{start_date}' AND DEVIATION_OPENED_DT <= '{self.reference_date_str}'"
                filter_description = f"showing data from last 24 months ({start_date} to {self.reference_date_str})"
            else:
                # Use 3-month range for transactional/analysis/insights
                start_date = settings.get_table_start_date_str()
                if result.get("is_capa_focused"):
                    time_filter = f"CAPA_OPENED_DT >= '{start_date}' AND CAPA_OPENED_DT <= '{self.reference_date_str}'"
                    filter_description = f"showing CAPA data from last 3 months ({start_date} to {self.reference_date_str})"
                else:
                    time_filter = f"DEVIATION_OPENED_DT >= '{start_date}' AND DEVIATION_OPENED_DT <= '{self.reference_date_str}'"
                    filter_description = f"showing deviation data from last 3 months ({start_date} to {self.reference_date_str})"
            
            # Add time filter to SQL
            sql_query = self._add_filter_to_sql(sql_query, time_filter)
            result["sql_query"] = sql_query
            
            # Update filters_applied description with natural language
            current_filters = result.get("filters_applied", "")
            if current_filters and "No filters applied" not in current_filters:
                result["filters_applied"] = f"{current_filters}, {filter_description}"
            else:
                result["filters_applied"] = filter_description
            
            logger.info(f"✅ Default time filter added: {time_filter}")
        
        return result
    
    def _determine_capa_focus(self, user_query: str, sql_query: str) -> bool:
        """Determine if query is CAPA-focused based on query content and generated SQL"""
        
        query_lower = user_query.lower()
        sql_upper = sql_query.upper()
        
        # Strong CAPA indicators in user query
        strong_capa_keywords = [
            'capa', 'corrective action', 'preventive action', 
            'effectiveness', 'capa effectiveness', 'action plan'
        ]
        
        # Check for strong CAPA keywords in user query
        if any(keyword in query_lower for keyword in strong_capa_keywords):
            logger.info(f"🔧 CAPA focus detected: strong keyword match")
            return True
        
        # Check if SQL uses CAPA table
        if 'CAPA_AGGREGATION_DATA' in sql_upper:
            logger.info(f"🔧 CAPA focus detected: uses CAPA table")
            return True
        
        # Check for CAPA-specific columns in SQL
        capa_columns = [
            'CAPA_ID', 'CAPA_NAME', 'CAPA_TYPE', 'CAPA_EFFECTIVENESS_SCORE',
            'CAPA_OPENED_DT', 'CAPA_CLOSED_DT', 'CAPA_DESCRIPTION'
        ]
        
        if any(col in sql_upper for col in capa_columns):
            logger.info(f"🔧 CAPA focus detected: CAPA-specific columns in SQL")
            return True
        
        # Weak indicators - only if combined with other factors
        weak_capa_keywords = ['action', 'corrective', 'preventive', 'implementation']
        weak_matches = sum(1 for keyword in weak_capa_keywords if keyword in query_lower)
        
        if weak_matches >= 2:
            logger.info(f"🔧 CAPA focus detected: multiple weak indicators")
            return True
        
        logger.info(f"🔧 Deviation focus detected: no CAPA indicators")
        return False

    async def _generate_sql_with_classification(self, user_query: str) -> Dict[str, Any]:
        """Single LLM call for both classification and SQL generation"""
        
        # Get schema information from semantic model
        main_table = self.schema_info.get("main_table_name", "PUBLISH_LAYER.DEVIATION_AGGREGATION_DATA")
        available_columns = self.schema_info.get("available_columns", [])
        capa_columns = self.schema_info.get("capa_columns", [])
        filterable_attributes = self.schema_info.get("filterable_attributes", {})
        column_mappings = self.schema_info.get("column_mappings", {})
        
        # Get default date ranges (but allow user to override)
        trends_start_date = settings.get_trends_start_date_str()
        table_start_date = settings.get_table_start_date_str()
        
        # Create column list for LLM
        columns_str = ", ".join(available_columns[:20])  # Limit for token efficiency
        
        # Create filterable attributes summary for LLM
        filter_examples = []
        for col_name, col_info in list(filterable_attributes.items())[:10]:  # Top 10 for token efficiency
            business_name = col_info.get('business_name', col_name)
            sample_values = col_info.get('sample_values', [])
            if sample_values:
                examples = ', '.join(str(v) for v in sample_values[:3])
                filter_examples.append(f"- {business_name} ({col_name}): {examples}")
        
        filter_examples_str = "\n".join(filter_examples)
        
        system_prompt = f"""You are an expert pharmaceutical data analyst and SQL generator for the LUMINA deviation management system.

CRITICAL PERFORMANCE REQUIREMENT: You must respond with a SINGLE JSON object that includes both query classification AND SQL generation.

REFERENCE DATE: {self.reference_date_str}
- Use this as "today" for all relative time calculations
- "last month" = previous month from reference date
- "this year" = year of reference date

SEMANTIC MODEL - INTELLIGENT FILTER DETECTION:
Use the semantic model to intelligently detect and apply filters based on user queries.

AVAILABLE FILTERABLE ATTRIBUTES (from semantic model):
{filter_examples_str}

CAPA STATUS TERMINOLOGY MAPPING - CRITICAL FOR CAPA QUERIES:
IMPORTANT: The following CAPA status terms MUST be mapped to specific SQL filters:
- "open CAPAs", "pending CAPAs", "active CAPAs" → CAPA_CLOSED_DT IS NULL
- "closed CAPAs", "completed CAPAs", "finished CAPAs" → CAPA_CLOSED_DT IS NOT NULL
- "recent CAPAs", "new CAPAs" → use default 3-month range, not custom date
- "recent deviations", "latest deviations" → use default 3-month range, not custom date

DEVIATION STATUS TERMINOLOGY MAPPING - CRITICAL FOR DEVIATION QUERIES:
IMPORTANT: The following deviation status terms MUST be mapped to specific SQL filters:
- "open deviations", "pending deviations", "active deviations" → DEVIATION_STATUS = 'open'
- "closed deviations", "completed deviations", "finished deviations" → DEVIATION_STATUS = 'closed'
- Available deviation statuses: open, closed

CAPA TABLE STRUCTURE:
- CAPA table: PUBLISH_LAYER.CAPA_AGGREGATION_DATA
- Key status indicator: CAPA_CLOSED_DT (NULL = open, NOT NULL = closed)
- Key date columns: CAPA_OPENED_DT, CAPA_CLOSED_DT, PLANNED_IMPLEMENTATION_DATE

RISK TERMINOLOGY MAPPING - CRITICAL FOR PHARMACEUTICAL QUERIES:
IMPORTANT: The following risk terms MUST be mapped to specific SQL filters:
- "critical risk", "critical" → FINAL_RISK_CLASSIFICATION = 'Critical'
- "major risk", "major" → FINAL_RISK_CLASSIFICATION = 'Major'  
- "minor risk", "minor", "low-risk" → FINAL_RISK_CLASSIFICATION = 'Minor'
- "high risk score" → FINAL_RISK_SCORE >= 7

SPECIAL NOTE: User queries containing "high-risk", "high risk", or "high-priority" have been preprocessed to "critical risk" and MUST use FINAL_RISK_CLASSIFICATION = 'Critical'

Available risk classifications in database: Critical, Major, Minor

TABLE STRUCTURE AND JOINS:
- DEVIATION table: {main_table} (columns: PR_ID, SITE_NAME, PRODUCT_NAME, ROOT_CAUSE_CATEGORY, FINAL_RISK_CLASSIFICATION, DEVIATION_STATUS, etc.)
- CAPA table: PUBLISH_LAYER.CAPA_AGGREGATION_DATA (columns: CAPA_ID, PR_ID, CAPA_EFFECTIVENESS_SCORE, CAPA_TYPE, etc.)
- JOIN KEY: Both tables have PR_ID for linking CAPA actions to deviations

INTELLIGENT CAPA QUERY HANDLING:
- CAPA-only filters (effectiveness, type, CAPA dates): Use CAPA table only
- CAPA + deviation filters (site, product, root cause, risk): Use CAPA JOIN DEVIATION ON PR_ID
- Examples:
  * "Show high effectiveness CAPAs" → CAPA table only
  * "Show CAPAs for environmental deviations" → CAPA JOIN DEVIATION WHERE ROOT_CAUSE_CATEGORY LIKE '%Environmental%'
  * "CAPA effectiveness by site" → CAPA JOIN DEVIATION GROUP BY SITE_NAME
  * "CAPAs for critical risk from New Jersey" → CAPA JOIN DEVIATION WHERE SITE_NAME + RISK filters

FLEXIBLE FILTERING - USER CAN FILTER BY ANY ATTRIBUTE:
- TIME FILTERING: "last 6 months", "last year", "from 2024", "January to March", etc.
- INTELLIGENT MATCHING: Use semantic model to match user terms to database columns
  * User says "New Jersey" → match to SITE_NAME column
  * User says "critical" → match to FINAL_RISK_CLASSIFICATION = 'Critical'
  * User says "high-risk" → match to FINAL_RISK_CLASSIFICATION = 'Critical' OR FINAL_RISK_SCORE >= 7
  * User says "environmental" → match to ROOT_CAUSE_CATEGORY LIKE '%Environmental%'
  * User says "Amlodipine" → match to PRODUCT_NAME LIKE '%Amlodipine%'
  * User says "high effectiveness" → match to CAPA_EFFECTIVENESS_SCORE > 0.8
- COMBINE multiple filters with AND conditions
- Use LIKE for partial text matching, = for exact matches, > < for numeric ranges

DEFAULT TIME RANGES (when no user time specified):
- For trends/visualization: {trends_start_date} to {self.reference_date_str} (24 months)
- For transactional: {table_start_date} to {self.reference_date_str} (3 months)

DATABASE SCHEMA:
- Main table: {main_table}
- CAPA table: PUBLISH_LAYER.CAPA_AGGREGATION_DATA
- Available columns: {columns_str}
- Key time column: DEVIATION_OPENED_DT (use for date filtering)
- Key metrics: FINAL_RISK_SCORE, CAPA_EFFECTIVENESS_SCORE

QUERY TYPES AND CLASSIFICATION LOGIC:
1. **transactional**: List/show deviations or CAPA records (e.g., "List deviations", "Show CAPA", "Pokaż odchylenia")
   - Shows table in right panel + brief summary in chat
   - Keywords: "list", "show", "pokaż", "wyświetl" + "deviations"/"CAPA"

2. **visualization**: Trends, distributions, charts (e.g., "deviation trends", "distribution by site", "create chart")
   - Shows chart only (no table) + brief summary in chat
   - Keywords: "trends", "distribution", "rozkład", "dystrybucja", "chart", "wykres", "over time"

3. **insights**: Analysis with detailed conclusions (e.g., "analyze", "insights", "what patterns")
   - Shows table + detailed analysis with conclusions in chat
   - Keywords: "analyze", "analysis", "insights", "patterns", "analizuj", "wnioski"

4. **aggregation**: Count/sum queries (e.g., "how many deviations", "ile odchyleń")
   - Single number → show in chat only
   - Multiple values → treat as visualization
   - Keywords: "how many", "ile", "count", "sum", "total"

5. **meta_information**: Help/system info/metadata queries
   - Keywords: "help", "what can", "how to", "explain", "information about", "tell me about"
   - Examples: "What information can I get about deviations", "What can you tell me about CAPA data", "help"
   - Returns system information, not actual data analysis
6. **unclear**: Cannot determine intent

SPECIAL RULES FOR EACH TYPE:
- **transactional**: ALWAYS use SELECT * for comprehensive record view - NEVER limit columns
- **visualization**: Use appropriate GROUP BY for charts (by site, time, category, etc.)
- **insights**: SELECT multiple dimensions + use JOINs for comprehensive analysis
- **aggregation**: Use COUNT(), SUM(), AVG() - if single result, set chart_type="none"

CRITICAL: ALWAYS SHOW ALL COLUMNS FOR TRANSACTIONAL QUERIES:
- For "List deviations" queries: ALWAYS use SELECT * FROM table
- For "List CAPA" queries: ALWAYS use SELECT * FROM table  
- For "Show deviations" queries: ALWAYS use SELECT * FROM table
- NEVER limit columns with specific SELECT for transactional queries
- Users need to see all available data fields for comprehensive analysis
- Column prioritization is handled by frontend, not SQL

CRITICAL: TREND QUERIES FOR NUMERIC METRICS:
When user asks for "trend of [NUMERIC_METRIC]" (e.g., "trend of severity", "trend of risk score", "trend of effectiveness"):
- ALWAYS calculate AVERAGE values of the numeric metric over time periods (monthly)
- DO NOT count categories - calculate AVG(FINAL_RISK_SCORE) or similar numeric aggregation
- Use DATE_TRUNC('month', DEVIATION_OPENED_DT) for time grouping
- Set chart_type="line" for numeric trends over time

EXCEPTION: DATE COLUMNS ARE NOT NUMERIC METRICS:
- Date columns (DEVIATION_OPENED_DT, CAPA_OPENED_DT, etc.) should NOT be averaged
- For date trends, count occurrences over time, not average dates
- Example: "trend of deviation dates" → COUNT(*) GROUP BY month, not AVG(date)

NUMERIC METRICS MAPPING FOR TRENDS:
DEVIATION METRICS:
- "severity", "risk severity" → AVG(FINAL_RISK_SCORE)
- "risk score", "risk level" → AVG(FINAL_RISK_SCORE) 
- "days to close", "closure time" → AVG(DEVIATION_DT_TO_CLOSE)
- "processing time", "resolution time" → AVG(DEVIATION_DT_TO_CLOSE)

CAPA METRICS:
- "effectiveness", "CAPA effectiveness" → AVG(CAPA_EFFECTIVENESS_SCORE)
- "implementation time", "CAPA duration" → AVG(DATEDIFF(day, CAPA_OPENED_DT, CAPA_CLOSED_DT))

NON-NUMERIC (COUNT-BASED) TRENDS:
- Date columns → COUNT(*) over time
- Categorical columns → COUNT(*) over time
- Status columns → COUNT(*) over time

TREND SQL EXAMPLES:
- "Show trend of deviations severity for last 2 years":
  SELECT DATE_TRUNC('month', DEVIATION_OPENED_DT) as month, AVG(FINAL_RISK_SCORE) as avg_severity
  FROM {main_table} WHERE DEVIATION_OPENED_DT >= '{trends_start_date}' AND DEVIATION_OPENED_DT <= '{self.reference_date_str}'
  GROUP BY 1 ORDER BY 1

- "Show trend of CAPA effectiveness over time":
  SELECT DATE_TRUNC('month', CAPA_OPENED_DT) as month, AVG(CAPA_EFFECTIVENESS_SCORE) as avg_effectiveness
  FROM PUBLISH_LAYER.CAPA_AGGREGATION_DATA WHERE CAPA_OPENED_DT >= '{trends_start_date}' AND CAPA_OPENED_DT <= '{self.reference_date_str}'
  GROUP BY 1 ORDER BY 1

- "Trend of deviation closure time":
  SELECT DATE_TRUNC('month', DEVIATION_OPENED_DT) as month, AVG(DEVIATION_DT_TO_CLOSE) as avg_days_to_close
  FROM {main_table} WHERE DEVIATION_OPENED_DT >= '{trends_start_date}' AND DEVIATION_OPENED_DT <= '{self.reference_date_str}'
  GROUP BY 1 ORDER BY 1

RESPONSE FORMAT (JSON only):
{{
    "query_type": "transactional|visualization|insights|aggregation|meta_information|unclear",
    "sql_query": "SELECT ... FROM ... WHERE DEVIATION_OPENED_DT >= '{table_start_date}'",
    "is_capa_focused": true/false,
    "chart_type": "bar|line|pie|table|none",
    "confidence": 0.8,
    "filters_applied": "description of all filters applied (time, site, product, etc.)",
    "show_in_right_panel": true/false,
    "help_content": "only for meta_information queries"
}}

SQL GENERATION RULES - SEMANTIC MODEL BASED FILTERING WITH SMART JOINS:
- DEVIATION queries: Use {main_table} as main table
- CAPA-only queries: Use PUBLISH_LAYER.CAPA_AGGREGATION_DATA as main table
- CAPA + deviation filters: Use CAPA JOIN DEVIATION pattern:
  SELECT columns FROM PUBLISH_LAYER.CAPA_AGGREGATION_DATA c 
  JOIN {main_table} d ON c.PR_ID = d.PR_ID 
  WHERE [deviation filters] AND [capa filters]
- Always include appropriate time filters based on query type:
  * For visualization: Use {trends_start_date} to {self.reference_date_str} (24 months)
  * For transactional/analysis/insights: Use {table_start_date} to {self.reference_date_str} (3 months)
  * CRITICAL: Apply default time filters even for "all" queries unless user specifies different range
  * CRITICAL: For "recent" queries, use default 3-month range, not custom dates
  * CRITICAL: Always include upper bound filter <= '{self.reference_date_str}' to exclude future data
  * Example: "show all deviations" → add WHERE DEVIATION_OPENED_DT >= '{table_start_date}' AND DEVIATION_OPENED_DT <= '{self.reference_date_str}'
  * Example: "recent deviations" → add WHERE DEVIATION_OPENED_DT >= '{table_start_date}' AND DEVIATION_OPENED_DT <= '{self.reference_date_str}'
- Do NOT add LIMIT clauses - return all matching data within time window
- INTELLIGENTLY DETECT ALL FILTERS using semantic model mappings:
  * Match user terms to column names using business names and sample values
  * Apply appropriate WHERE conditions based on data types
  * For TEXT columns: Use LIKE '%value%' for partial matching
  * For categorical columns: Use = 'exact_value' when user specifies exact terms
  * For numeric columns: Use >, <, = based on user intent
  * For boolean columns: Convert user terms like "critical operation" to IS_CRITICAL = true
  * SPECIAL RISK MAPPING: "high-risk" → FINAL_RISK_CLASSIFICATION = 'Critical', "major" → FINAL_RISK_CLASSIFICATION = 'Major'
- COMBINE multiple filters with AND conditions
- For trends: GROUP BY DATE_TRUNC('month', DEVIATION_OPENED_DT) ORDER BY 1 ASC
- For analysis: Use appropriate GROUP BY with COUNT/AVG
- Only use columns that exist in available_columns list
- ALWAYS describe ALL applied filters in "filters_applied" field with specific column names and values"""

        user_prompt = f"""Analyze this pharmaceutical query and generate the appropriate SQL:

Query: "{user_query}"

Provide a single JSON response with classification and SQL generation."""

        try:
            response = await self.llm_service.generate_response_async(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=0.1
            )
            
            # Parse JSON response
            result = json.loads(response)
            
            # Validate required fields
            if not result.get("query_type"):
                result["query_type"] = "data_facts"
            if not result.get("confidence"):
                result["confidence"] = 0.8
            
            # Determine if query is CAPA-focused based on query content and SQL
            if not result.get("is_capa_focused"):
                result["is_capa_focused"] = self._determine_capa_focus(user_query, result.get("sql_query", ""))
            
            # Ensure show_in_right_panel is set correctly based on new logic
            if result.get("query_type") in ["transactional", "insights"]:
                # Show table in right panel for lists and insights
                result["show_in_right_panel"] = True
            elif result.get("query_type") in ["visualization"]:
                # Show chart in right panel for visualizations (but no table)
                result["show_in_right_panel"] = True
            elif result.get("query_type") == "aggregation":
                # For aggregation: single number = no panel, multiple values = show chart
                if result.get("chart_type") == "none":
                    result["show_in_right_panel"] = False
                else:
                    result["show_in_right_panel"] = False  # Chart only
            elif result.get("query_type") == "meta_information":
                result["show_in_right_panel"] = False
            else:
                result["show_in_right_panel"] = True  # Default to showing data
            
            # Ensure default time filters are applied
            result = self._ensure_default_time_filters(result, user_query)
            
            logger.info(f"✅ Classification: {result.get('query_type')} (confidence: {result.get('confidence', 0):.2f})")
            logger.info(f"🔧 CAPA focused: {result.get('is_capa_focused', False)}")
            logger.info(f"🎯 Show in right panel: {result.get('show_in_right_panel', True)}")
            
            # Log applied filters for debugging
            if result.get("filters_applied"):
                logger.info(f"🔍 Filters applied: {result.get('filters_applied')}")
            
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ JSON parsing error: {e}")
            return self._create_fallback_response(user_query)
        except Exception as e:
            logger.error(f"❌ LLM call error: {e}")
            return self._create_fallback_response(user_query)
    
    def _create_fallback_response(self, user_query: str) -> Dict[str, Any]:
        """Create fallback response when LLM fails"""
        
        # Simple keyword-based fallback
        query_lower = user_query.lower()
        
        if any(word in query_lower for word in ['help', 'what can', 'how to', 'explain']):
            return {
                "query_type": "meta_information",
                "sql_query": "",
                "help_content": "I can help you analyze pharmaceutical deviation data. Try asking about deviations, CAPA effectiveness, or site performance.",
                "confidence": 0.6,
                "show_in_right_panel": False
            }
        
        # Default to simple deviation query with default time filter
        table_start_date = self.schema_info.get("table_start_date", settings.get_table_start_date_str())
        sql_query = f"SELECT * FROM PUBLISH_LAYER.DEVIATION_AGGREGATION_DATA WHERE DEVIATION_OPENED_DT >= '{table_start_date}'"
        
        # Determine if query is CAPA-focused
        capa_keywords = ['capa', 'corrective', 'preventive', 'action', 'effectiveness']
        is_capa_focused = any(keyword in query_lower for keyword in capa_keywords)
        
        # Add additional time filter if mentioned - use proper default ranges
        if any(word in query_lower for word in ['last month', 'recent', 'latest']):
            # Use default 3-month range for recent queries, not just 1 month
            table_start_date = settings.get_table_start_date_str()
            sql_query = f"SELECT * FROM PUBLISH_LAYER.DEVIATION_AGGREGATION_DATA WHERE DEVIATION_OPENED_DT >= '{table_start_date}'"
        
        return {
            "query_type": "transactional",
            "sql_query": sql_query,
            "is_capa_focused": is_capa_focused,
            "chart_type": "table",
            "confidence": 0.6,
            "filters_applied": "Basic fallback query with minimal filtering",
            "show_in_right_panel": True
        }
    
    def _create_error_response(self, user_query: str, error_msg: str) -> Dict[str, Any]:
        """Create error response"""
        return {
            "query_type": "unclear",
            "sql_query": "",
            "help_content": "I'm sorry, I encountered an issue processing your request. Please try rephrasing your question.",
            "confidence": 0.0,
            "show_in_right_panel": False,
            "error": error_msg
        }


# Global SQL agent instance
sql_agent = SQLAgent()