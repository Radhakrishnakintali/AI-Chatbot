"""
SQL Query Optimization Utilities
Performance optimizations for database queries
"""
import re
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class QueryOptimizer:
    """SQL query optimization utilities"""
    
    @staticmethod
    def optimize_query(sql_query: str, query_type: str = "data_facts") -> str:
        """Optimize SQL query for better performance"""
        
        if not sql_query:
            return sql_query
        
        optimized_query = sql_query
        
        # 1. Add LIMIT clause if not present
        optimized_query = QueryOptimizer._add_limit_clause(optimized_query, query_type)
        
        # 2. Optimize ORDER BY clauses
        optimized_query = QueryOptimizer._optimize_order_by(optimized_query)
        
        # 3. Add query hints for better performance
        optimized_query = QueryOptimizer._add_performance_hints(optimized_query)
        
        # 4. Optimize WHERE clauses
        optimized_query = QueryOptimizer._optimize_where_clauses(optimized_query)
        
        if optimized_query != sql_query:
            logger.info("🚀 Query optimized for better performance")
        
        return optimized_query
    
    @staticmethod
    def _add_limit_clause(sql_query: str, query_type: str) -> str:
        """Add appropriate LIMIT clause based on query type - DISABLED for natural data limits"""
        
        # DISABLED: No automatic LIMIT clauses - use natural data limits with time filters
        # The system should return all data matching the filters, not artificial limits
        
        logger.info("🚫 Automatic LIMIT clauses disabled - using natural data limits")
        return sql_query
    
    @staticmethod
    def _optimize_order_by(sql_query: str) -> str:
        """Optimize ORDER BY clauses for better performance"""
        
        # For trend queries, ensure proper date ordering
        if re.search(r'\b(MONTH|DATE|TIME)\b', sql_query, re.IGNORECASE):
            # Ensure date columns are ordered ASC for chronological display
            sql_query = re.sub(
                r'ORDER\s+BY\s+([^,\s]+(?:MONTH|DATE|TIME)[^,\s]*)\s+DESC',
                r'ORDER BY \1 ASC',
                sql_query,
                flags=re.IGNORECASE
            )
        
        return sql_query
    
    @staticmethod
    def _add_performance_hints(sql_query: str) -> str:
        """Add Snowflake-specific performance hints"""
        
        # Add warehouse size hint for complex queries
        if re.search(r'\b(GROUP\s+BY|ORDER\s+BY|JOIN)\b', sql_query, re.IGNORECASE):
            # For complex queries, suggest using larger warehouse
            # This is a comment hint that can be used by DBAs
            if not sql_query.strip().startswith('--'):
                sql_query = '-- HINT: Consider using MEDIUM or LARGE warehouse for complex queries\n' + sql_query
        
        return sql_query
    
    @staticmethod
    def _optimize_where_clauses(sql_query: str) -> str:
        """Optimize WHERE clauses for better performance"""
        
        # Ensure date filters use proper indexing
        # Move date filters to the beginning of WHERE clause for better performance
        where_match = re.search(r'WHERE\s+(.+?)(?:\s+ORDER\s+BY|\s+GROUP\s+BY|\s+LIMIT|$)', sql_query, re.IGNORECASE | re.DOTALL)
        
        if where_match:
            where_clause = where_match.group(1)
            
            # Split conditions
            conditions = re.split(r'\s+AND\s+', where_clause, flags=re.IGNORECASE)
            
            # Separate date conditions from others
            date_conditions = []
            other_conditions = []
            
            for condition in conditions:
                if re.search(r'\b(DATE|MONTH|YEAR|TIME)\b', condition, re.IGNORECASE):
                    date_conditions.append(condition)
                else:
                    other_conditions.append(condition)
            
            # Reorder: date conditions first (better for indexing)
            if date_conditions:
                optimized_conditions = date_conditions + other_conditions
                new_where = ' AND '.join(optimized_conditions)
                
                sql_query = re.sub(
                    r'WHERE\s+.+?(?=\s+ORDER\s+BY|\s+GROUP\s+BY|\s+LIMIT|$)',
                    f'WHERE {new_where}',
                    sql_query,
                    flags=re.IGNORECASE | re.DOTALL
                )
        
        return sql_query
    
    @staticmethod
    def estimate_query_complexity(sql_query: str) -> str:
        """Estimate query complexity for performance planning"""
        
        complexity_score = 0
        
        # Count complexity factors
        if re.search(r'\bJOIN\b', sql_query, re.IGNORECASE):
            complexity_score += 2
        
        if re.search(r'\bGROUP\s+BY\b', sql_query, re.IGNORECASE):
            complexity_score += 1
        
        if re.search(r'\bORDER\s+BY\b', sql_query, re.IGNORECASE):
            complexity_score += 1
        
        if re.search(r'\b(SUM|COUNT|AVG|MAX|MIN)\b', sql_query, re.IGNORECASE):
            complexity_score += 1
        
        # Count subqueries
        subquery_count = len(re.findall(r'\bSELECT\b', sql_query, re.IGNORECASE)) - 1
        complexity_score += subquery_count
        
        # Determine complexity level
        if complexity_score <= 2:
            return "LOW"
        elif complexity_score <= 4:
            return "MEDIUM"
        else:
            return "HIGH"
    
    @staticmethod
    def get_performance_recommendations(sql_query: str) -> List[str]:
        """Get performance optimization recommendations"""
        
        recommendations = []
        
        # Check for complex JOINs
        join_count = len(re.findall(r'\bJOIN\b', sql_query, re.IGNORECASE))
        if join_count > 2:
            recommendations.append("Consider breaking complex JOINs into smaller queries")
        
        # Check for SELECT *
        if re.search(r'SELECT\s+\*', sql_query, re.IGNORECASE):
            recommendations.append("Avoid SELECT * - specify only needed columns")
        
        # Check for date range filters
        if not re.search(r'\b(DATE|MONTH|YEAR)\b.*[<>=]', sql_query, re.IGNORECASE):
            recommendations.append("Consider adding date range filters to limit data scope")
        
        return recommendations


class AsyncQueryExecutor:
    """Asynchronous query execution utilities"""
    
    def __init__(self, db_connection):
        self.db = db_connection
        self.optimizer = QueryOptimizer()
    
    async def execute_optimized_query(self, sql_query: str, query_type: str = "data_facts") -> List[Dict[str, Any]]:
        """Execute query with optimizations and async processing"""
        
        try:
            # Step 1: Optimize the query
            optimized_query = self.optimizer.optimize_query(sql_query, query_type)
            
            # Step 2: Log performance info
            complexity = self.optimizer.estimate_query_complexity(optimized_query)
            logger.info(f"🔍 Executing {complexity} complexity query")
            
            # Step 3: Get performance recommendations
            recommendations = self.optimizer.get_performance_recommendations(optimized_query)
            if recommendations:
                logger.info(f"💡 Performance recommendations: {'; '.join(recommendations[:2])}")
            
            # Step 4: Execute query
            # Note: In a real async implementation, this would use an async database driver
            # For now, we'll use the existing synchronous connection
            result = self.db.execute_query(optimized_query)
            
            # Step 5: Log execution results
            logger.info(f"✅ Query executed successfully - {len(result)} records returned")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Query execution failed: {e}")
            raise
    
    async def execute_parallel_queries(self, queries: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Execute multiple queries in parallel (simulated for now)"""
        
        results = {}
        
        # In a real async implementation, this would use asyncio.gather()
        # For now, execute sequentially but with optimizations
        for query_info in queries:
            query_name = query_info.get('name', 'unnamed')
            sql_query = query_info.get('sql', '')
            query_type = query_info.get('type', 'data_facts')
            
            try:
                result = await self.execute_optimized_query(sql_query, query_type)
                results[query_name] = result
                logger.info(f"✅ Parallel query '{query_name}' completed: {len(result)} records")
            except Exception as e:
                logger.error(f"❌ Parallel query '{query_name}' failed: {e}")
                results[query_name] = []
        
        return results