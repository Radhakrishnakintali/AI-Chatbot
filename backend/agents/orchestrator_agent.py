"""
Orchestrator Agent - Performance-focused with minimal LLM calls
Reduces response time from 9s+ to target <5s
"""
from typing import Dict, Any, List
import logging
from backend.agents.sql_agent import sql_agent
from backend.agents.dynamic_visualization_agent import dynamic_visualization_agent
from backend.database.layered_connection import layered_db
from backend.utils.response_formatter import ResponseFormatter
from backend.utils.query_optimizer import AsyncQueryExecutor

logger = logging.getLogger(__name__)


class OrchestratorAgent:
    """Performance-optimized orchestrator with minimal LLM calls"""
    
    def __init__(self):
        self.sql_agent = sql_agent
        self.visualization_agent = dynamic_visualization_agent
        self.db = layered_db
        self.response_formatter = ResponseFormatter()
        self.async_executor = AsyncQueryExecutor(layered_db)
    
    async def process_message(self, user_message: str) -> Dict[str, Any]:
        """Process user message with optimized performance (target <5s)"""
        
        try:
            logger.info(f"🚀 Processing optimized query: '{user_message[:50]}...'")
            
            # Step 1: Single LLM call for classification + SQL generation
            logger.info("🔄 Calling optimized SQL agent...")
            sql_result = await self.sql_agent.convert_to_sql(user_message)
            logger.info(f"✅ SQL agent returned: {sql_result.get('query_type', 'unknown')}")
            
            if sql_result is None:
                logger.error("❌ SQL agent returned None!")
                return self._create_error_response("SQL agent returned None")
            
            query_type = sql_result.get("query_type", "data_facts")
            logger.info(f"📋 Query type: {query_type}")
            
            # Step 2: Handle meta-information queries (no SQL execution)
            if query_type == "meta_information":
                logger.info(f"ℹ️ Processing meta-information query")
                
                # Generate detailed response using semantic model
                detailed_response = self._generate_meta_information_response(user_message, sql_result)
                
                return {
                    "response": detailed_response,
                    "data": [],
                    "chart_config": None,
                    "suggestions": self.response_formatter.get_default_suggestions(),
                    "data_count": 0,
                    "query_type": query_type,
                    "query_explanation": "",
                    "show_in_right_panel": False
                }
            
            # Step 3: Handle unclear queries
            if query_type == "unclear":
                logger.info(f"❓ Processing unclear query")
                return {
                    "response": self.response_formatter.sanitize_response(sql_result.get("help_content", "")),
                    "data": [],
                    "chart_config": None,
                    "suggestions": [],
                    "data_count": 0,
                    "query_type": query_type,
                    "query_explanation": "",
                    "show_in_right_panel": False
                }
            
            # Step 4: Execute SQL query with optimization
            sql_query = sql_result.get("sql_query", "")
            
            try:
                logger.info(f"🔍 Executing optimized SQL: {sql_query[:100]}...")
                data = await self._execute_optimized_query(sql_query)
                logger.info(f"✅ Query executed successfully - {len(data)} records found")
            except Exception as e:
                logger.error(f"❌ SQL execution error: {e}")
                return self._create_error_response("Processing error occurred")
            
            # Step 5: Generate visualization (async, no LLM call for simple cases)
            chart_config = await self._generate_visualization_fast(query_type, data, sql_result)
            
            # Step 6: Generate response using template-based approach (no LLM call)
            logger.info(f"📝 Generating template response for query_type: {query_type}")
            response_text = self._generate_template_response(
                user_query=user_message,
                data=data,
                query_type=query_type,
                sql_result=sql_result
            )
            logger.info(f"✅ Template response generated successfully")
            
            # Step 7: Format and process data for optimal display
            is_capa_focused = sql_result.get("is_capa_focused", False)
            logger.info(f"🔧 Retrieved is_capa_focused from sql_result: {is_capa_focused}")
            
            # 7a. Sort data by date (newest first)
            sorted_data = self.response_formatter.sort_data_by_date(data, is_capa_focused)
            
            # 7b. Truncate description columns
            truncated_data = self.response_formatter.truncate_description_columns(sorted_data, max_length=120)
            
            # 7c. Prioritize columns based on query focus
            prioritized_data = self.response_formatter.prioritize_columns_for_display(
                truncated_data, query_type, is_capa_focused, user_message
            )
            
            # 7d. Format column headers for better display
            formatted_data = self.response_formatter.format_column_headers(prioritized_data)
            
            # Step 8: Generate default suggestions
            suggestions = self.response_formatter.get_default_suggestions()
            
            logger.info(f"🎉 Processing complete - returning {len(formatted_data)} records")
            
            # Sanitize response to remove any technical details
            sanitized_response = self.response_formatter.sanitize_response(response_text)
            
            logger.info(f"🔧 Final response is_capa_focused: {is_capa_focused}")
            
            return {
                "response": sanitized_response,
                "data": formatted_data,
                "chart_config": chart_config,
                "suggestions": suggestions,
                "data_count": len(formatted_data) if formatted_data else 0,
                "query_type": query_type,
                "query_explanation": "",
                "target_table": "",
                "is_capa_focused": is_capa_focused,
                "show_in_right_panel": sql_result.get("show_in_right_panel", True)
            }
            
        except Exception as e:
            logger.error(f"❌ Error processing optimized message: {e}", exc_info=True)
            return self._create_error_response("Service temporarily unavailable")
    
    async def _execute_optimized_query(self, sql_query: str) -> List[Dict[str, Any]]:
        """Execute SQL query with optimizations using async executor"""
        return await self.async_executor.execute_optimized_query(sql_query, "data_facts")
    
    async def _generate_visualization_fast(self, query_type: str, data: List[Dict[str, Any]], 
                                         sql_result: Dict[str, Any]) -> Dict[str, Any]:
        """Generate visualization with minimal processing"""
        
        chart_config = None
        logger.info(f"🎨 Fast visualization for query_type: {query_type}")
        
        try:
            # Use pre-determined chart type from SQL result if available
            chart_type = sql_result.get("chart_type", "table")
            
            if query_type == "visualization" and data:
                # For visualization queries: show chart only (no table)
                chart_config = self._create_simple_chart_config(data, chart_type, query_type)
            elif query_type == "aggregation" and data:
                # For aggregation: check if single number or multiple values
                if chart_type == "none" or len(data) == 1 and len(data[0]) == 1:
                    # Single number - no chart, show in chat only
                    chart_config = None
                else:
                    # Multiple values - create chart
                    chart_config = self._create_simple_chart_config(data, chart_type, query_type)
            elif query_type in ["transactional", "insights"]:
                # For lists and insights: show table only (no chart)
                logger.info(f"📋 {query_type.title()} query - showing table only")
                chart_config = None
                
            if chart_config:
                logger.info(f"📈 Fast visualization created: {chart_config.get('chart_type', 'table')}")
            else:
                logger.info("📋 No chart created - showing table only")
                
        except Exception as e:
            logger.error(f"⚠️ Fast visualization error: {e}")
            chart_config = None
        
        return chart_config
    
    def _create_simple_chart_config(self, data: List[Dict[str, Any]], 
                                  chart_type: str, query_type: str) -> Dict[str, Any]:
        """Create flexible chart configuration for any data structure"""
        
        if not data:
            return None
        
        # Get column names from first row
        columns = list(data[0].keys())
        logger.info(f"🔍 Available columns for chart: {columns}")
        
        # Analyze column types to make smart decisions
        column_analysis = self._analyze_columns(data, columns)
        logger.info(f"📊 Column analysis: {column_analysis}")
        
        # Determine appropriate chart configuration based on query type and data
        if query_type == "trends" or chart_type == "line":
            return self._create_line_chart_config(data, columns, column_analysis)
        
        elif query_type == "analysis" or chart_type == "bar":
            return self._create_bar_chart_config(data, columns, column_analysis)
        
        elif chart_type == "pie":
            return self._create_pie_chart_config(data, columns, column_analysis)
        
        else:
            # Auto-detect best chart type based on data structure
            return self._auto_detect_chart_config(data, columns, column_analysis)
    
    def _analyze_columns(self, data: List[Dict[str, Any]], columns: List[str]) -> Dict[str, Any]:
        """Analyze column types and characteristics for smart chart creation"""
        
        analysis = {
            "numeric_columns": [],
            "text_columns": [],
            "date_columns": [],
            "categorical_columns": [],
            "potential_x_axis": [],
            "potential_y_axis": []
        }
        
        # Sample first few rows to determine column types
        sample_size = min(5, len(data))
        
        for col in columns:
            col_lower = col.lower()
            sample_values = [data[i].get(col) for i in range(sample_size) if data[i].get(col) is not None]
            
            if not sample_values:
                continue
            
            # Check if numeric
            is_numeric = True
            numeric_values = []
            for val in sample_values:
                try:
                    numeric_val = float(val)
                    numeric_values.append(numeric_val)
                except:
                    is_numeric = False
                    break
            
            # Check if date/time
            is_date = any(keyword in col_lower for keyword in ['date', 'time', 'month', 'year', 'day'])
            
            # Check if categorical (text with limited unique values)
            unique_values = len(set(str(val) for val in sample_values))
            is_categorical = unique_values <= len(sample_values) * 0.8  # Less than 80% unique
            
            # Categorize column
            if is_numeric:
                analysis["numeric_columns"].append(col)
                analysis["potential_y_axis"].append(col)
            
            if is_date:
                analysis["date_columns"].append(col)
                analysis["potential_x_axis"].append(col)
            
            if is_categorical and not is_numeric:
                analysis["categorical_columns"].append(col)
                analysis["potential_x_axis"].append(col)
            
            if not is_numeric and not is_date:
                analysis["text_columns"].append(col)
        
        return analysis
    
    def _create_line_chart_config(self, data: List[Dict[str, Any]], columns: List[str], 
                                analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Create line chart configuration - best for trends over time"""
        
        # Prefer date columns for X-axis, then categorical
        x_axis = None
        if analysis["date_columns"]:
            x_axis = analysis["date_columns"][0]
        elif analysis["potential_x_axis"]:
            x_axis = analysis["potential_x_axis"][0]
        elif columns:
            x_axis = columns[0]
        
        # Prefer numeric columns for Y-axis
        y_axis = None
        if analysis["numeric_columns"]:
            y_axis = analysis["numeric_columns"][0]
        elif len(columns) >= 2:
            y_axis = columns[1]
        
        if x_axis and y_axis:
            logger.info(f"📈 Creating line chart: x={x_axis}, y={y_axis}")
            
            # Generate chart_data for frontend
            chart_data = []
            for row in data:
                label = self._format_label(row.get(x_axis, ''))
                value = self._extract_numeric_value(row.get(y_axis, 0))
                chart_data.append({'label': label, 'value': value})
            
            return {
                "chart_type": "line",
                "title": f"{y_axis} over {x_axis}",
                "chart_data": chart_data,
                "x_axis": x_axis,
                "y_axis": y_axis
            }
        
        return None
    
    def _create_bar_chart_config(self, data: List[Dict[str, Any]], columns: List[str], 
                               analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Create bar chart configuration - best for comparisons"""
        
        # Prefer categorical columns for X-axis
        x_axis = None
        if analysis["categorical_columns"]:
            x_axis = analysis["categorical_columns"][0]
        elif analysis["potential_x_axis"]:
            x_axis = analysis["potential_x_axis"][0]
        elif columns:
            x_axis = columns[0]
        
        # Prefer numeric columns for Y-axis
        y_axis = None
        if analysis["numeric_columns"]:
            y_axis = analysis["numeric_columns"][0]
        elif len(columns) >= 2:
            y_axis = columns[1]
        
        if x_axis and y_axis:
            logger.info(f"📊 Creating bar chart: x={x_axis}, y={y_axis}")
            
            # Generate chart_data for frontend
            chart_data = []
            for row in data:
                label = self._format_label(row.get(x_axis, ''))
                value = self._extract_numeric_value(row.get(y_axis, 0))
                chart_data.append({'label': label, 'value': value})
            
            return {
                "chart_type": "bar",
                "title": f"{y_axis} by {x_axis}",
                "chart_data": chart_data,
                "x_axis": x_axis,
                "y_axis": y_axis
            }
        
        return None
    
    def _create_pie_chart_config(self, data: List[Dict[str, Any]], columns: List[str], 
                               analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Create pie chart configuration - best for distributions"""
        
        # Prefer categorical columns for categories
        category_col = None
        if analysis["categorical_columns"]:
            category_col = analysis["categorical_columns"][0]
        elif analysis["potential_x_axis"]:
            category_col = analysis["potential_x_axis"][0]
        elif columns:
            category_col = columns[0]
        
        # Prefer numeric columns for values
        value_col = None
        if analysis["numeric_columns"]:
            value_col = analysis["numeric_columns"][0]
        elif len(columns) >= 2:
            value_col = columns[1]
        
        if category_col and value_col:
            logger.info(f"🥧 Creating pie chart: category={category_col}, value={value_col}")
            
            # Generate chart_data for frontend
            chart_data = []
            for row in data:
                label = self._format_label(row.get(category_col, ''))
                value = self._extract_numeric_value(row.get(value_col, 0))
                chart_data.append({'label': label, 'value': value})
            
            return {
                "chart_type": "pie",
                "title": f"{value_col} Distribution by {category_col}",
                "chart_data": chart_data,
                "category": category_col,
                "value": value_col
            }
        
        return None
    
    def _auto_detect_chart_config(self, data: List[Dict[str, Any]], columns: List[str], 
                                analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Auto-detect best chart type based on data structure"""
        
        # If we have date columns, prefer line chart for trends
        if analysis["date_columns"] and analysis["numeric_columns"]:
            return self._create_line_chart_config(data, columns, analysis)
        
        # If we have categorical and numeric, prefer bar chart
        elif analysis["categorical_columns"] and analysis["numeric_columns"]:
            return self._create_bar_chart_config(data, columns, analysis)
        
        # If we have mostly categorical data, try pie chart
        elif len(analysis["categorical_columns"]) >= 1 and len(data) <= 20:
            return self._create_pie_chart_config(data, columns, analysis)
        
        # Default to bar chart
        else:
            return self._create_bar_chart_config(data, columns, analysis)
    
    def _format_label(self, value: Any) -> str:
        """Format any value as a chart label"""
        if value is None:
            return "N/A"
        
        # Handle dates
        if isinstance(value, str) and len(value) >= 10:
            # Try to format as date
            try:
                if 'T' in value:  # ISO datetime
                    return value.split('T')[0]
                elif '-' in value and len(value.split('-')) == 3:  # Date format
                    parts = value.split('-')
                    if len(parts[0]) == 4:  # YYYY-MM-DD
                        return f"{parts[1]}/{parts[0]}"  # MM/YYYY
            except:
                pass
        
        # Truncate long labels
        label = str(value)
        if len(label) > 30:
            return label[:27] + "..."
        
        return label
    
    def _extract_numeric_value(self, value: Any) -> float:
        """Extract numeric value from any data type"""
        if value is None:
            return 0
        
        # Already numeric
        if isinstance(value, (int, float)):
            return float(value)
        
        # Try to convert string to number
        if isinstance(value, str):
            # Remove common non-numeric characters
            cleaned = value.replace(',', '').replace('$', '').replace('%', '').strip()
            try:
                return float(cleaned)
            except:
                # If it's a string that can't be converted, return length or 1
                return len(cleaned) if cleaned else 0
        
        # Default fallback
        return 0
    
    def _generate_template_response(self, user_query: str, data: List[Dict[str, Any]], 
                                  query_type: str, sql_result: Dict[str, Any] = None) -> str:
        """Generate response using templates instead of LLM calls for performance"""
        
        if not data:
            return "I couldn't find any data matching your request. Please try adjusting your search criteria or ask about different information."
        
        count = len(data)
        is_capa_focused = sql_result and sql_result.get("is_capa_focused", False)
        
        # Get filter information if available and format it naturally
        filter_info = ""
        if sql_result and sql_result.get("filters_applied"):
            filter_desc = sql_result['filters_applied']
            # Format filter description to use natural language
            natural_filter_desc = self.response_formatter.format_filter_description(filter_desc)
            filter_info = f" ({natural_filter_desc})"
        
        # Use existing response formatters (no LLM calls)
        if query_type == "transactional":
            # Brief summary for list queries
            return self.response_formatter.generate_transactional_response(data, count, user_query, filter_info, sql_result)
        elif query_type == "visualization":
            # Brief summary for chart queries
            return self.response_formatter.generate_visualization_response(data, count, user_query, filter_info)
        elif query_type == "insights":
            # Detailed analysis with conclusions for insights
            return self._generate_detailed_insights(data, count, user_query, filter_info, is_capa_focused)
        elif query_type == "aggregation":
            # Simple number or aggregation result
            return self._generate_aggregation_response(data, count, user_query, filter_info)
        else:
            return f"I found {count} records that provide insights into your query{filter_info}."
    
    def _generate_detailed_insights(self, data: List[Dict[str, Any]], count: int, 
                                  user_query: str, filter_info: str, is_capa_focused: bool) -> str:
        """Generate detailed insights with comprehensive analysis and conclusions"""
        
        focus_text = "CAPA effectiveness" if is_capa_focused else "deviation"
        response = f"**Comprehensive {focus_text.title()} Analysis** ({count} records{filter_info})||"
        
        if not data:
            return response + "No data available for analysis."
        
        # Detailed statistical analysis
        response += "**Key Findings:**||"
        
        # Site analysis
        if any('SITE_NAME' in str(record.keys()) for record in data):
            sites = {}
            for record in data:
                site = record.get('SITE_NAME', 'Unknown')
                sites[site] = sites.get(site, 0) + 1
            
            top_sites = sorted(sites.items(), key=lambda x: x[1], reverse=True)[:3]
            response += f"• **Site Distribution**: {top_sites[0][0]} leads with {top_sites[0][1]} records"
            if len(top_sites) > 1:
                response += f", followed by {top_sites[1][0]} ({top_sites[1][1]})"
            response += "||"
        
        # Risk analysis for deviations
        if not is_capa_focused and any('FINAL_RISK_CLASSIFICATION' in str(record.keys()) for record in data):
            risks = {}
            for record in data:
                risk = record.get('FINAL_RISK_CLASSIFICATION', 'Unknown')
                risks[risk] = risks.get(risk, 0) + 1
            
            total = sum(risks.values())
            response += "• **Risk Profile**: "
            for risk, count_val in sorted(risks.items(), key=lambda x: x[1], reverse=True):
                pct = (count_val / total * 100) if total > 0 else 0
                response += f"{risk} {pct:.1f}% ({count_val}), "
            response = response.rstrip(", ") + "||"
        
        # Effectiveness analysis for CAPA
        if is_capa_focused and any('CAPA_EFFECTIVENESS_SCORE' in str(record.keys()) for record in data):
            scores = [record.get('CAPA_EFFECTIVENESS_SCORE', 0) for record in data if record.get('CAPA_EFFECTIVENESS_SCORE') is not None]
            if scores:
                avg_score = sum(scores) / len(scores)
                high_eff = len([s for s in scores if s > 0.7])
                low_eff = len([s for s in scores if s < 0.3])
                response += f"• **Effectiveness**: Average {avg_score:.2f}, High performers (>0.7): {high_eff}, Low performers (<0.3): {low_eff}||"
        
        # Root cause analysis
        if any('ROOT_CAUSE_CATEGORY' in str(record.keys()) for record in data):
            causes = {}
            for record in data:
                cause = record.get('ROOT_CAUSE_CATEGORY', 'Unknown')
                causes[cause] = causes.get(cause, 0) + 1
            
            top_causes = sorted(causes.items(), key=lambda x: x[1], reverse=True)[:3]
            response += f"• **Primary Root Causes**: {top_causes[0][0]} ({top_causes[0][1]} cases)"
            if len(top_causes) > 1:
                response += f", {top_causes[1][0]} ({top_causes[1][1]})"
            response += "||"
        
        # Conclusions
        response += "||**Strategic Recommendations:**||"
        if is_capa_focused:
            response += "• Focus improvement efforts on low-effectiveness CAPAs||"
            response += "• Analyze successful CAPA patterns for replication||"
            response += "• Consider site-specific CAPA training programs||"
        else:
            response += "• Prioritize high-risk deviation prevention||"
            response += "• Address recurring root cause categories||"
            response += "• Implement targeted controls for high-frequency sites||"
        
        return response

    def _generate_aggregation_response(self, data: List[Dict[str, Any]], count: int, 
                                     user_query: str, filter_info: str) -> str:
        """Generate response for aggregation queries (counts, sums, etc.)"""
        
        if not data:
            return f"No results found{filter_info}."
        
        # If single number result
        if len(data) == 1 and len(data[0]) == 1:
            value = list(data[0].values())[0]
            key = list(data[0].keys())[0]
            return f"**Result**: {value} {key.lower().replace('_', ' ')}{filter_info}."
        
        # Multiple aggregation results
        response = f"**Aggregation Results**{filter_info}:||"
        for record in data[:5]:  # Show top 5 results
            for key, value in record.items():
                response += f"• {key.replace('_', ' ').title()}: {value}||"
        
        if len(data) > 5:
            response += f"... and {len(data) - 5} more results"
        
        return response
    
    def _create_error_response(self, error_message: str) -> Dict[str, Any]:
        """Create standardized error response"""
        return {
            "response": "I apologize, but I'm currently unable to process your request. Please try again in a moment or rephrase your question.",
            "data": [],
            "chart_config": None,
            "suggestions": [],
            "data_count": 0,
            "query_explanation": error_message,
            "show_in_right_panel": False
        }
    
    def _generate_meta_information_response(self, user_query: str, sql_result: Dict[str, Any]) -> str:
        """Generate detailed meta-information response using semantic model"""
        
        try:
            # Get help content from SQL result first
            base_response = sql_result.get("help_content", "")
            
            # Check if user is asking about deviations specifically
            query_lower = user_query.lower()
            
            if any(word in query_lower for word in ['deviation', 'deviations', 'what information', 'what can i get']):
                return self._generate_deviation_information()
            elif any(word in query_lower for word in ['capa', 'corrective', 'preventive']):
                return self._generate_capa_information()
            elif any(word in query_lower for word in ['column', 'columns', 'available', 'data available']):
                return self._generate_columns_information()
            elif any(word in query_lower for word in ['help', 'what can i ask', 'explain']):
                return self._generate_general_help()
            else:
                return base_response if base_response else "I can help you analyze pharmaceutical deviation and CAPA data. Ask me about deviations, CAPA effectiveness, or available data."
                
        except Exception as e:
            logger.error(f"❌ Error generating meta-information response: {e}")
            return "I can help you analyze pharmaceutical deviation and CAPA data. Please ask me about specific aspects you'd like to explore."
    
    def _generate_deviation_information(self) -> str:
        """Generate detailed information about available deviation data"""
        
        response = "📊 **Deviation Data Information**||**Available Deviation Analysis:**||• **Deviation Records**: Complete pharmaceutical deviation tracking with comprehensive data fields||• **Time Range**: Data from 2023 to present with monthly granularity||• **Manufacturing Sites**: 5 global facilities (New Jersey, Hyderabad, Frankfurt, São Paulo, Suzhou)||• **Product Coverage**: 20+ pharmaceutical products across multiple dosage forms||"
        
        # Add key filterable categories using business-friendly descriptions only
        response += "||**Key Analysis Areas:**"
        response += "||**Location & Facilities:**"
        response += "||• Manufacturing sites: New Jersey Plant, Hyderabad Facility, Frankfurt Site, São Paulo Plant, Suzhou Manufacturing"
        response += "||• Regional analysis: Americas, Europe, Asia-Pacific regions"
        response += "||• Country-specific filtering available"
        
        response += "||**Product Information:**"
        response += "||• Product names: Amlodipine, Omeprazole, Metformin, and 17+ others"
        response += "||• Product families and therapeutic categories"
        response += "||• Batch and lot tracking capabilities"
        
        response += "||**Risk & Classification:**"
        response += "||• Risk levels: Critical, Major, Minor classifications"
        response += "||• Risk scoring: Comprehensive numerical risk assessment"
        response += "||• Deviation types: Environmental, Equipment, Process, Documentation"
        
        response += "||**Root Cause Analysis:**"
        response += "||• Categories: Equipment Failure, Human Error, Environmental, Process Variation"
        response += "||• Detailed root cause descriptions and investigations"
        response += "||• Corrective action linkage and tracking"
        
        response += "||**Status & Timeline:**"
        response += "||• Status tracking: Open, In Progress, Closed, Under Investigation"
        response += "||• Date ranges: Deviation opened, closed, and investigation dates"
        response += "||• Timeline analysis and aging reports"
        
        response += "||**Equipment & Process:**"
        response += "||• Equipment types: Tablet Press, Coating Pan, Packaging Line, HVAC Systems"
        response += "||• Process operations: Manufacturing, Packaging, Quality Control, Environmental"
        response += "||• Process step identification and tracking"
        
        response += "||📈 **Query Types You Can Ask:**||• **Lists**: \"Show deviations from New Jersey Plant\"||• **Trends**: \"Show deviation trends over time\"||• **Analysis**: \"Analyze deviations by risk classification\"||• **Charts**: \"Create pie chart of deviations by site\"||• **Insights**: \"What insights about critical deviations\"||🔍 **Example Queries:**||• <span class=\"example-query\" onclick=\"sendExampleQuery('Show critical deviations from last 6 months')\">\"Show critical deviations from last 6 months\"</span>||• <span class=\"example-query\" onclick=\"sendExampleQuery('List environmental deviations from New Jersey Plant')\">\"List environmental deviations from New Jersey Plant\"</span>||• <span class=\"example-query\" onclick=\"sendExampleQuery('Create bar chart of deviations by equipment type')\">\"Create bar chart of deviations by equipment type\"</span>||• <span class=\"example-query\" onclick=\"sendExampleQuery('Analyze deviation trends for Amlodipine products')\">\"Analyze deviation trends for Amlodipine products\"</span>"
        
        return response
    
    def _generate_capa_information(self) -> str:
        """Generate detailed information about CAPA data"""
        
        return "🔧 **CAPA Data Information**||**Available CAPA Analysis:**||• **CAPA Records**: Comprehensive Corrective and Preventive Actions tracking||• **Effectiveness Measurement**: Quantitative effectiveness assessment||• **Deviation Linkage**: Connected to originating deviations||• **Implementation Tracking**: Planned vs actual completion dates||**Key CAPA Information:**||• **CAPA Identification**: Action names, types (Preventive, Corrective, Systemic)||• **Effectiveness Assessment**: Quantitative effectiveness measurement||• **Timeline Management**: Opened dates, closed dates, planned implementation dates||• **Linked Deviation Context**: Site, product, root cause through automatic data linking||📈 **CAPA Query Examples:**||• <span class=\"example-query\" onclick=\"sendExampleQuery('Show high effectiveness CAPAs')\">\"Show high effectiveness CAPAs\"</span>||• <span class=\"example-query\" onclick=\"sendExampleQuery('List CAPAs for environmental deviations')\">\"List CAPAs for environmental deviations\"</span> (automatic linking)||• <span class=\"example-query\" onclick=\"sendExampleQuery('Analyze CAPA effectiveness by site')\">\"Analyze CAPA effectiveness by site\"</span>||• <span class=\"example-query\" onclick=\"sendExampleQuery('Create chart of CAPA types by effectiveness')\">\"Create chart of CAPA types by effectiveness\"</span>||• <span class=\"example-query\" onclick=\"sendExampleQuery('Show CAPAs from New Jersey Plant for critical deviations')\">\"Show CAPAs from New Jersey Plant for critical deviations\"</span>||🔗 **Combined CAPA + Deviation Analysis:**||The system automatically links CAPA and deviation data when you ask for:||• CAPAs filtered by deviation attributes (site, product, root cause, risk)||• CAPA analysis with deviation context||• Charts combining CAPA and deviation data"
    
    def _generate_columns_information(self) -> str:
        """Generate information about available data fields using business-friendly language"""
        
        return "📋 **Available Data Information**||**Comprehensive Data Coverage:**||The system provides access to extensive pharmaceutical quality data across multiple categories:||**Data Categories Available:**||• **Identification & Tracking**: Unique identifiers, reference numbers, and tracking codes||• **Names & Descriptions**: Product names, deviation descriptions, detailed summaries||• **Timeline & Dates**: Opening dates, closure dates, investigation timelines||• **Metrics & Assessments**: Risk scores, effectiveness measurements, quality indicators||• **Classifications**: Risk levels, deviation types, status categories, root cause classifications||• **Location & Operations**: Manufacturing sites, regional data, equipment information, process operations||**Data Richness:**||• **Deviation Records**: 35+ comprehensive data fields per deviation||• **CAPA Records**: 28+ detailed fields per corrective action||• **Cross-Linked Data**: Automatic connections between deviations and CAPAs||• **Historical Data**: Multi-year trending and analysis capabilities||💡 **Usage Tips:**||• Use natural language - the system understands business terms||• Combine multiple criteria: \"Show critical deviations from New Jersey Plant\"||• All data fields are available for filtering, grouping, and analysis||• Ask for specific information you need - the system will find the right data"
    
    def _generate_general_help(self) -> str:
        """Generate general help information"""
        
        return "🤖 **LUMINA AI Assistant Help**||**What I Can Help You With:**||• **Deviation Analysis**: Track and analyze pharmaceutical quality deviations||• **CAPA Management**: Monitor Corrective and Preventive Action effectiveness||• **Trend Analysis**: Identify patterns over time periods||• **Site Performance**: Compare manufacturing facilities||• **Risk Assessment**: Analyze risk classifications and scores||📊 **Types of Queries I Understand:**||• **Data Lists**: \"Show recent deviations\", \"List high-risk CAPAs\"||• **Trend Analysis**: \"Show deviation trends over time\"||• **Comparisons**: \"Compare sites by deviation count\"||• **Visualizations**: \"Create pie chart of deviations by risk\"||• **Insights**: \"What insights about CAPA effectiveness\"||🔍 **Flexible Filtering:**||I can filter by ANY attribute including:||• **Time**: \"last 6 months\", \"from 2024\", \"January to March\"||• **Location**: \"New Jersey Plant\", \"Central region\", \"German sites\"||• **Products**: \"Amlodipine\", \"Omeprazole\", specific product codes||• **Risk**: \"critical\", \"major\", \"minor\" classifications||• **Causes**: \"environmental\", \"equipment failure\", \"human error\"||• **Status**: \"open\", \"closed\", \"in progress\"||💡 **Example Conversations:**||• <span class=\"example-query\" onclick=\"sendExampleQuery('Show me critical deviations from New Jersey Plant for the last quarter')\">\"Show me critical deviations from New Jersey Plant for the last quarter\"</span>||• <span class=\"example-query\" onclick=\"sendExampleQuery('Create a trend chart of CAPA effectiveness over time')\">\"Create a trend chart of CAPA effectiveness over time\"</span>||• <span class=\"example-query\" onclick=\"sendExampleQuery('What can you tell me about environmental deviations?')\">\"What can you tell me about environmental deviations?\"</span>||• <span class=\"example-query\" onclick=\"sendExampleQuery('Compare deviation rates between sites')\">\"Compare deviation rates between sites\"</span>||• <span class=\"example-query\" onclick=\"sendExampleQuery('Show high-effectiveness CAPAs for equipment failures')\">\"Show high-effectiveness CAPAs for equipment failures\"</span>||🎯 **Pro Tips:**||• Be specific about time ranges and filters||• Ask for charts and visualizations||• Combine multiple criteria in one query||• Ask follow-up questions to drill down into data"

# Global orchestrator agent instance
orchestrator_agent = OrchestratorAgent()
