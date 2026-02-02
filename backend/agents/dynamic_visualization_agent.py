"""
Dynamic Visualization Agent - Intelligent, adaptive chart generation
Automatically analyzes data structure and creates appropriate visualizations
"""
import json
from typing import Dict, Any, List, Optional, Tuple
from backend.ai.llm_service import llm_service
import logging
import yaml

logger = logging.getLogger(__name__)


class DynamicVisualizationAgent:
    """Intelligent visualization agent that dynamically analyzes data and creates optimal charts"""
    
    def __init__(self):
        self.llm_service = llm_service
        self.schema_info = self._load_complete_schema()
    
    def _load_complete_schema(self) -> Dict[str, Any]:
        """Load complete schema information from unified semantic model"""
        try:
            from backend.semantic.unified_semantic_model import unified_semantic_model
            
            # Get schema structure from unified model
            schema = unified_semantic_model.schema_structure
            logger.info("✅ Loaded schema from unified semantic model")
            return schema
        except Exception as e:
            logger.warning(f"⚠️ Could not load schema from unified model: {e}")
            return {}
    
    async def suggest_visualization(self, data: List[Dict[str, Any]], 
                                  user_query: str, 
                                  query_type: str,
                                  preferred_chart_type: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Dynamically analyze data and suggest optimal visualization"""
        
        if not data or len(data) == 0:
            return None
        
        try:
            logger.info(f"🎨 Dynamic analysis of {len(data)} records")
            
            # Step 1: Analyze data structure dynamically
            data_analysis = self._analyze_data_structure_dynamic(data)
            logger.info(f"📊 Data analysis: {data_analysis['summary']}")
            
            # Step 2: Determine optimal chart type
            optimal_chart_type = self._determine_optimal_chart_type(
                data_analysis, user_query, query_type, preferred_chart_type
            )
            logger.info(f"📈 Optimal chart type: {optimal_chart_type}")
            
            # Step 3: Generate chart data dynamically
            chart_data = self._generate_chart_data_dynamic(
                data, data_analysis, optimal_chart_type
            )
            
            if not chart_data:
                logger.warning("⚠️ Could not generate chart data")
                return None
            
            # Step 4: Create chart configuration
            chart_config = {
                "chart_type": optimal_chart_type,
                "show_chart": True,
                "title": self._generate_chart_title(user_query, optimal_chart_type, data_analysis),
                "chart_data": chart_data,
                "data_analysis": data_analysis,
                "reasoning": f"Dynamic analysis selected {optimal_chart_type} chart based on data structure"
            }
            
            logger.info(f"✅ Generated {optimal_chart_type} chart with {len(chart_data)} data points")
            return chart_config
            
        except Exception as e:
            logger.error(f"❌ Dynamic visualization error: {e}")
            return self._fallback_visualization_dynamic(data, query_type, preferred_chart_type)
    
    def _analyze_data_structure_dynamic(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Dynamically analyze data structure without hardcoded column lists"""
        
        if not data:
            return {"summary": "No data to analyze"}
        
        first_row = data[0]
        columns = list(first_row.keys())
        total_rows = len(data)
        
        # Analyze each column dynamically
        column_analysis = {}
        categorical_columns = []
        numerical_columns = []
        date_columns = []
        text_columns = []
        
        for col_name in columns:
            analysis = self._analyze_column_dynamic(col_name, data)
            column_analysis[col_name] = analysis
            
            # Categorize columns based on analysis
            if analysis['is_categorical']:
                categorical_columns.append(col_name)
            if analysis['is_numerical']:
                numerical_columns.append(col_name)
            if analysis['is_date']:
                date_columns.append(col_name)
            if analysis['is_long_text']:
                text_columns.append(col_name)
        
        # Find best columns for different chart types
        best_categorical = self._find_best_categorical_column(column_analysis)
        best_numerical = self._find_best_numerical_column(column_analysis)
        best_date = self._find_best_date_column(column_analysis)
        
        return {
            "total_rows": total_rows,
            "total_columns": len(columns),
            "columns": columns,
            "column_analysis": column_analysis,
            "categorical_columns": categorical_columns,
            "numerical_columns": numerical_columns,
            "date_columns": date_columns,
            "text_columns": text_columns,
            "best_categorical": best_categorical,
            "best_numerical": best_numerical,
            "best_date": best_date,
            "summary": f"{total_rows} rows, {len(categorical_columns)} categorical, {len(numerical_columns)} numerical, {len(date_columns)} date columns"
        }
    
    def _analyze_column_dynamic(self, col_name: str, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze a single column dynamically"""
        
        values = [row.get(col_name) for row in data if row.get(col_name) is not None]
        if not values:
            return {"is_categorical": False, "is_numerical": False, "is_date": False, "is_long_text": False}
        
        unique_values = set(str(v) for v in values)
        unique_count = len(unique_values)
        total_count = len(values)
        
        # Get sample values for analysis
        sample_values = list(unique_values)[:5]
        
        # Analyze data type patterns
        is_numerical = self._is_numerical_column(values)
        is_date = self._is_date_column(col_name, values)
        is_categorical = self._is_categorical_column(values, unique_count, total_count)
        is_long_text = self._is_long_text_column(values)
        
        # Get business context from schema if available
        business_context = self._get_column_business_context(col_name)
        
        return {
            "unique_count": unique_count,
            "total_count": total_count,
            "uniqueness_ratio": unique_count / total_count if total_count > 0 else 0,
            "sample_values": sample_values,
            "is_numerical": is_numerical,
            "is_date": is_date,
            "is_categorical": is_categorical,
            "is_long_text": is_long_text,
            "business_context": business_context,
            "chart_suitability": self._assess_chart_suitability(
                is_numerical, is_date, is_categorical, unique_count, total_count
            )
        }
    
    def _is_numerical_column(self, values: List[Any]) -> bool:
        """Check if column contains numerical data"""
        numerical_count = 0
        for value in values[:10]:  # Check first 10 values
            try:
                float(str(value))
                numerical_count += 1
            except (ValueError, TypeError):
                pass
        return numerical_count >= len(values[:10]) * 0.8  # 80% numerical
    
    def _is_date_column(self, col_name: str, values: List[Any]) -> bool:
        """Check if column contains date data"""
        # Check column name patterns
        date_patterns = ['DATE', 'DT', 'MONTH', 'YEAR', 'TIME']
        if any(pattern in col_name.upper() for pattern in date_patterns):
            return True
        
        # Check value patterns
        date_count = 0
        for value in values[:5]:  # Check first 5 values
            str_value = str(value)
            if (len(str_value) >= 8 and 
                ('-' in str_value or '/' in str_value) and
                any(char.isdigit() for char in str_value)):
                date_count += 1
        
        return date_count >= len(values[:5]) * 0.6  # 60% date-like
    
    def _is_categorical_column(self, values: List[Any], unique_count: int, total_count: int) -> bool:
        """Check if column is suitable for categorical analysis"""
        if total_count == 0:
            return False
        
        uniqueness_ratio = unique_count / total_count
        
        # For aggregated data (like GROUP BY results), uniqueness_ratio can be 1.0
        # but still be categorical if we have reasonable number of categories
        
        # Good categorical columns have:
        # - Reasonable number of unique values (not too many, not too few)
        # - OR low uniqueness ratio for non-aggregated data
        return ((uniqueness_ratio < 0.8 and 2 <= unique_count <= 50) or  # Non-aggregated data
                (2 <= unique_count <= 20))  # Aggregated data (like GROUP BY results)
    
    def _is_long_text_column(self, values: List[Any]) -> bool:
        """Check if column contains long text descriptions"""
        long_text_count = 0
        for value in values[:5]:  # Check first 5 values
            if isinstance(value, str) and len(value) > 100:
                long_text_count += 1
        return long_text_count >= len(values[:5]) * 0.6  # 60% long text
    
    def _get_column_business_context(self, col_name: str) -> Dict[str, Any]:
        """Get business context for column from schema"""
        if not self.schema_info:
            return {}
        
        column_defs = self.schema_info.get('column_definitions', {})
        return column_defs.get(col_name, {})
    
    def _assess_chart_suitability(self, is_numerical: bool, is_date: bool, 
                                 is_categorical: bool, unique_count: int, 
                                 total_count: int) -> Dict[str, float]:
        """Assess how suitable this column is for different chart types"""
        suitability = {
            "line_x": 0.0,    # X-axis for line charts
            "line_y": 0.0,    # Y-axis for line charts
            "bar_x": 0.0,     # X-axis for bar charts
            "bar_y": 0.0,     # Y-axis for bar charts
            "pie_label": 0.0, # Labels for pie charts
            "pie_value": 0.0  # Values for pie charts
        }
        
        if is_date:
            suitability["line_x"] = 0.9
            suitability["bar_x"] = 0.7
        
        if is_numerical:
            suitability["line_y"] = 0.9
            suitability["bar_y"] = 0.9
            suitability["pie_value"] = 0.8
        
        if is_categorical:
            if 2 <= unique_count <= 20:
                suitability["bar_x"] = 0.8
                suitability["pie_label"] = 0.9
            elif unique_count <= 8:  # Perfect for pie charts
                suitability["pie_label"] = 1.0
        
        return suitability
    
    def _find_best_categorical_column(self, column_analysis: Dict[str, Any]) -> Optional[str]:
        """Find the best column for categorical analysis"""
        best_col = None
        best_score = 0
        
        for col_name, analysis in column_analysis.items():
            if analysis['is_categorical']:
                # Score based on uniqueness and business importance
                score = analysis['chart_suitability']['pie_label']
                
                # Boost score for important business columns
                business_context = analysis.get('business_context', {})
                if business_context.get('category') in ['classification', 'status', 'location']:
                    score += 0.2
                
                if score > best_score:
                    best_score = score
                    best_col = col_name
        
        return best_col
    
    def _find_best_numerical_column(self, column_analysis: Dict[str, Any]) -> Optional[str]:
        """Find the best column for numerical analysis"""
        best_col = None
        best_score = 0
        
        for col_name, analysis in column_analysis.items():
            if analysis['is_numerical']:
                score = analysis['chart_suitability']['bar_y']
                
                # Boost score for count and score columns
                business_context = analysis.get('business_context', {})
                if business_context.get('category') in ['count', 'score']:
                    score += 0.3
                
                if score > best_score:
                    best_score = score
                    best_col = col_name
        
        return best_col
    
    def _find_best_date_column(self, column_analysis: Dict[str, Any]) -> Optional[str]:
        """Find the best column for date/time analysis"""
        best_col = None
        best_score = 0
        
        for col_name, analysis in column_analysis.items():
            if analysis['is_date']:
                score = analysis['chart_suitability']['line_x']
                
                # Prefer opened/created dates over closed dates
                if 'OPENED' in col_name.upper() or 'MONTH' in col_name.upper():
                    score += 0.2
                
                if score > best_score:
                    best_score = score
                    best_col = col_name
        
        return best_col
    
    def _determine_optimal_chart_type(self, data_analysis: Dict[str, Any], 
                                    user_query: str, query_type: str,
                                    preferred_chart_type: Optional[str] = None) -> str:
        """Determine the optimal chart type based on data analysis and user intent"""
        
        # If user specified a chart type, use it (if data supports it)
        if preferred_chart_type:
            if self._can_support_chart_type(preferred_chart_type, data_analysis):
                return preferred_chart_type.lower()
        
        # Analyze user query for chart type hints
        query_lower = user_query.lower()
        
        if any(word in query_lower for word in ['trend', 'over time', 'timeline', 'monthly', 'weekly']):
            if data_analysis['best_date'] and data_analysis['best_numerical']:
                return 'line'
        
        if any(word in query_lower for word in ['distribution', 'breakdown', 'proportion', 'percentage']):
            if data_analysis['best_categorical']:
                return 'pie'
        
        if any(word in query_lower for word in ['compare', 'comparison', 'versus', 'between']):
            if data_analysis['best_categorical'] and data_analysis['best_numerical']:
                return 'bar'
        
        # Default logic based on data structure
        if data_analysis['best_date'] and data_analysis['best_numerical']:
            return 'line'  # Time series data
        elif data_analysis['best_categorical'] and len(data_analysis['categorical_columns']) > 0:
            if data_analysis['column_analysis'][data_analysis['best_categorical']]['unique_count'] <= 8:
                return 'pie'  # Good for small number of categories
            else:
                return 'bar'  # Better for many categories
        elif data_analysis['best_numerical']:
            return 'bar'  # Numerical comparison
        else:
            return 'bar'  # Default fallback
    
    def _can_support_chart_type(self, chart_type: str, data_analysis: Dict[str, Any]) -> bool:
        """Check if data can support the requested chart type"""
        chart_type = chart_type.lower()
        
        if chart_type == 'line':
            return data_analysis['best_date'] and data_analysis['best_numerical']
        elif chart_type == 'pie':
            return data_analysis['best_categorical'] is not None
        elif chart_type == 'bar':
            return (data_analysis['best_categorical'] or data_analysis['best_date']) and data_analysis['best_numerical']
        
        return True  # Default to supporting
    
    def _generate_chart_data_dynamic(self, data: List[Dict[str, Any]], 
                                   data_analysis: Dict[str, Any], 
                                   chart_type: str) -> List[Dict[str, Any]]:
        """Generate chart data dynamically based on optimal columns"""
        
        if chart_type == 'line':
            return self._generate_line_data_dynamic(data, data_analysis)
        elif chart_type == 'pie':
            return self._generate_pie_data_dynamic(data, data_analysis)
        elif chart_type == 'bar':
            return self._generate_bar_data_dynamic(data, data_analysis)
        else:
            return []
    
    def _generate_line_data_dynamic(self, data: List[Dict[str, Any]], 
                                  data_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate line chart data dynamically"""
        
        date_col = data_analysis['best_date']
        value_col = data_analysis['best_numerical']
        
        if not date_col or not value_col:
            logger.warning("Missing date or value column for line chart")
            return []
        
        logger.info(f"Creating line chart: {date_col} vs {value_col}")
        
        line_data = []
        for row in data:
            date_val = row.get(date_col)
            value_val = row.get(value_col)
            
            if date_val is not None and value_val is not None:
                # Format date label
                label = self._format_date_label(str(date_val))
                
                # Convert value to number
                try:
                    value = float(value_val)
                except (ValueError, TypeError):
                    value = 0
                
                line_data.append({
                    'label': label,
                    'value': round(value, 2),
                    'original_date': str(date_val)  # Keep original date for sorting
                })
        
        # Sort by original date (chronological order) instead of label
        line_data.sort(key=lambda x: self._parse_date_for_sorting(x['original_date']))
        
        # Remove original_date from final data
        for item in line_data:
            item.pop('original_date', None)
        
        logger.info(f"Generated {len(line_data)} line chart points")
        return line_data
    
    def _generate_pie_data_dynamic(self, data: List[Dict[str, Any]], 
                                 data_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate pie chart data dynamically"""
        
        category_col = data_analysis['best_categorical']
        value_col = data_analysis['best_numerical']
        
        if not category_col:
            logger.warning("Missing categorical column for pie chart")
            return []
        
        logger.info(f"Creating pie chart: {category_col}" + (f" with values from {value_col}" if value_col else " with counts"))
        
        # Aggregate data by category
        category_counts = {}
        for row in data:
            category = str(row.get(category_col, 'Unknown'))
            
            if value_col and row.get(value_col) is not None:
                # Use specific value column
                try:
                    value = float(row.get(value_col))
                    category_counts[category] = category_counts.get(category, 0) + value
                except (ValueError, TypeError):
                    category_counts[category] = category_counts.get(category, 0) + 1
            else:
                # Count occurrences
                category_counts[category] = category_counts.get(category, 0) + 1
        
        # Convert to chart data
        pie_data = []
        for category, value in category_counts.items():
            pie_data.append({
                'label': category,
                'value': round(value, 2)
            })
        
        # Sort by value descending and limit to top 8
        pie_data.sort(key=lambda x: x['value'], reverse=True)
        pie_data = pie_data[:8]
        
        logger.info(f"Generated {len(pie_data)} pie chart slices")
        return pie_data
    
    def _generate_bar_data_dynamic(self, data: List[Dict[str, Any]], 
                                 data_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate bar chart data dynamically"""
        
        category_col = data_analysis['best_categorical'] or data_analysis['best_date']
        value_col = data_analysis['best_numerical']
        
        if not category_col or not value_col:
            logger.warning("Missing category or value column for bar chart")
            return []
        
        logger.info(f"Creating bar chart: {category_col} vs {value_col}")
        
        # Aggregate data by category
        category_values = {}
        for row in data:
            category = str(row.get(category_col, 'Unknown'))
            
            try:
                value = float(row.get(value_col, 0))
                if category in category_values:
                    category_values[category] += value
                else:
                    category_values[category] = value
            except (ValueError, TypeError):
                category_values[category] = category_values.get(category, 0) + 1
        
        # Convert to chart data
        bar_data = []
        for category, value in category_values.items():
            # Format category label
            label = self._format_category_label(category)
            
            bar_data.append({
                'label': label,
                'value': round(value, 2)
            })
        
        # Sort by value descending and limit to top 20
        bar_data.sort(key=lambda x: x['value'], reverse=True)
        bar_data = bar_data[:20]
        
        logger.info(f"Generated {len(bar_data)} bar chart bars")
        return bar_data
    
    def _format_date_label(self, date_str: str) -> str:
        """Format date string for chart labels"""
        try:
            if len(date_str) >= 10 and date_str[4] == '-':  # YYYY-MM-DD format
                from datetime import datetime
                dt = datetime.strptime(date_str[:10], '%Y-%m-%d')
                return dt.strftime('%b %Y')  # Jan 2023
        except:
            pass
        return date_str
    
    def _parse_date_for_sorting(self, date_str: str) -> str:
        """Parse date string for chronological sorting"""
        try:
            if len(date_str) >= 10 and date_str[4] == '-':  # YYYY-MM-DD format
                # Return as-is for proper chronological sorting (YYYY-MM-DD sorts correctly)
                return date_str[:10]
            elif len(date_str) >= 7 and date_str[4] == '-':  # YYYY-MM format
                return date_str[:7] + '-01'  # Add day for sorting
        except:
            pass
        # Fallback: return original string
        return date_str
    
    def _format_category_label(self, category: str) -> str:
        """Format category string for chart labels"""
        # Truncate very long labels
        if len(category) > 30:
            return category[:27] + "..."
        return category
    
    def _generate_chart_title(self, user_query: str, chart_type: str, 
                            data_analysis: Dict[str, Any]) -> str:
        """Generate appropriate chart title"""
        
        # Extract key elements from query
        query_lower = user_query.lower()
        
        if chart_type == 'line':
            if 'trend' in query_lower:
                return "Trend Analysis Over Time"
            else:
                return "Time Series Analysis"
        elif chart_type == 'pie':
            if 'distribution' in query_lower:
                return "Distribution Analysis"
            else:
                return "Category Breakdown"
        elif chart_type == 'bar':
            if 'compare' in query_lower:
                return "Comparison Analysis"
            else:
                return "Category Analysis"
        
        return "Data Analysis"
    
    def _fallback_visualization_dynamic(self, data: List[Dict[str, Any]], 
                                      query_type: str,
                                      preferred_chart_type: Optional[str] = None) -> Dict[str, Any]:
        """Dynamic fallback when main analysis fails"""
        
        logger.info(f"🔧 Using dynamic fallback for {len(data)} records")
        
        # Simple analysis for fallback
        first_row = data[0] if data else {}
        columns = list(first_row.keys())
        
        # Find any numerical column
        numerical_col = None
        for col in columns:
            try:
                val = first_row.get(col)
                if val is not None:
                    float(val)
                    numerical_col = col
                    break
            except (ValueError, TypeError):
                continue
        
        # Find any categorical column
        categorical_col = None
        for col in columns:
            if col != numerical_col:
                categorical_col = col
                break
        
        # Generate simple chart data
        chart_data = []
        if categorical_col:
            # Count by category
            counts = {}
            for row in data:
                cat = str(row.get(categorical_col, 'Unknown'))
                counts[cat] = counts.get(cat, 0) + 1
            
            for cat, count in list(counts.items())[:10]:  # Top 10
                chart_data.append({'label': cat, 'value': count})
        
        return {
            "chart_type": preferred_chart_type or "bar",
            "show_chart": True,
            "title": "Data Analysis",
            "chart_data": chart_data,
            "reasoning": "Dynamic fallback analysis"
        }


# Global dynamic visualization agent instance
dynamic_visualization_agent = DynamicVisualizationAgent()