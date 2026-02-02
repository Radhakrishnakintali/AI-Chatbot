"""
Single-layer database connection supporting PUBLISH layer:
- PUBLISH layer (business views, user-facing data)
"""
from contextlib import contextmanager
from typing import Generator, Dict, Any, List, Optional
import logging
from backend.config.settings import settings

logger = logging.getLogger(__name__)


class LayeredDatabaseConnection:
    """Snowflake database connection manager with 3-tier architecture support"""
    
    def __init__(self):
        # Import snowflake connector
        try:
            import snowflake.connector
            from snowflake.connector import DictCursor
            self.snowflake = snowflake
            self.DictCursor = DictCursor
            
            self.connection_params = {
                'account': settings.SNOWFLAKE_ACCOUNT,
                'user': settings.SNOWFLAKE_USER,
                'password': settings.SNOWFLAKE_PASSWORD,
                'database': settings.SNOWFLAKE_DATABASE,
                'warehouse': settings.SNOWFLAKE_WAREHOUSE,
                'insecure_mode': True  # Skip SSL certificate verification
            }
            logger.info("✅ Snowflake layered database connection initialized")
        except ImportError:
            logger.error("❌ Snowflake connector not installed")
            raise
    
    @contextmanager
    def get_connection(self, schema: str = "PUBLISH") -> Generator:
        """Get Snowflake connection for specific layer/schema"""
        conn = None
        try:
            params = self.connection_params.copy()
            params['schema'] = f"{schema}_LAYER"
            conn = self.snowflake.connector.connect(**params)
            yield conn
        except Exception as e:
            logger.error(f"❌ Connection error for {schema} layer: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def execute_query(self, query: str, params: Dict[str, Any] = None, 
                     schema: str = "PUBLISH") -> List[Dict[str, Any]]:
        """Execute SELECT query on specific Snowflake layer"""
        return self._execute_snowflake_query(query, params, schema)
    
    def _execute_snowflake_query(self, query: str, params: Dict[str, Any] = None,
                                schema: str = "PUBLISH") -> List[Dict[str, Any]]:
        """Execute query on Snowflake with layer support"""
        with self.get_connection(schema) as conn:
            cursor = conn.cursor(self.DictCursor)
            try:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                results = cursor.fetchall()
                
                # Round all numeric values to 2 decimal places
                return self._round_numeric_values(results)
                
            except Exception as e:
                logger.error(f"❌ Query execution error in {schema} layer: {e}")
                raise
            finally:
                cursor.close()
    
    def _round_numeric_values(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Round all numeric values in the data to 2 decimal places"""
        if not data:
            return data
        
        rounded_data = []
        for row in data:
            rounded_row = {}
            for key, value in row.items():
                if isinstance(value, (int, float)) and not isinstance(value, bool):
                    # Round to 2 decimal places, but keep integers as integers if they have no decimal part
                    rounded_value = round(float(value), 2)
                    if rounded_value == int(rounded_value):
                        rounded_row[key] = int(rounded_value)
                    else:
                        rounded_row[key] = rounded_value
                else:
                    rounded_row[key] = value
            rounded_data.append(rounded_row)
        
        return rounded_data
    

    
    def get_available_tables(self, schema: str = "PUBLISH") -> List[str]:
        """Get list of available tables/views in specified Snowflake layer"""
        try:
            query = f"""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = '{schema}_LAYER'
            """
            results = self._execute_snowflake_query(query, schema=schema)
            return [row['TABLE_NAME'] for row in results]
                
        except Exception as e:
            logger.error(f"❌ Error getting tables from {schema} layer: {e}")
            return []
    
    def table_exists(self, table_name: str, schema: str = "PUBLISH") -> bool:
        """Check if table/view exists in specified Snowflake layer"""
        available_tables = self.get_available_tables(schema)
        return table_name.upper() in [t.upper() for t in available_tables]


# Global layered database instance
layered_db = LayeredDatabaseConnection()