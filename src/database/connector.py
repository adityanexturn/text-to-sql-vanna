"""
Database connector using SQLAlchemy.
Connects to company_two_tables.db and provides query execution.
"""

import os
import pandas as pd
from sqlalchemy import create_engine, text, inspect
from typing import List, Dict

class DatabaseConnector:
    def __init__(self, db_path: str = None):
        """
        Initialize database connection.
        
        Args:
            db_path: Path to SQLite database file
        """
        if db_path is None:
            db_path = os.path.join(os.getcwd(), "data", "company_two_tables.db")
        
        self.db_path = db_path
        self.engine = create_engine(f"sqlite:///{db_path}")
        print(f"✓ Connected to {db_path}")
    
    def execute_query(self, sql: str) -> pd.DataFrame:
        """
        Execute a SQL query and return results as DataFrame.
        
        Args:
            sql: SQL query string
            
        Returns:
            DataFrame with query results
        """
        try:
            with self.engine.connect() as conn:
                df = pd.read_sql_query(text(sql), conn)
            return df
        except Exception as e:
            print(f"SQL Execution Error: {e}")
            return pd.DataFrame()
    
    def get_table_names(self) -> List[str]:
        """
        Get list of all table names in the database.
        
        Returns:
            List of table names
        """
        inspector = inspect(self.engine)
        return inspector.get_table_names()
    
    def get_table_schema(self, table_name: str) -> Dict:
        """
        Get detailed schema information for a specific table.
        
        Args:
            table_name: Name of the table
            
        Returns:
            Dictionary with columns and their types
        """
        inspector = inspect(self.engine)
        columns = inspector.get_columns(table_name)
        
        schema = {
            "table_name": table_name,
            "columns": [
                {
                    "name": col["name"],
                    "type": str(col["type"]),
                    "nullable": col.get("nullable", True)
                }
                for col in columns
            ]
        }
        return schema
    
    def get_ddl(self, table_name: str) -> str:
        """
        Generate CREATE TABLE DDL for a table.
        
        Args:
            table_name: Name of the table
            
        Returns:
            DDL statement as string
        """
        schema = self.get_table_schema(table_name)
        
        ddl = f"CREATE TABLE {table_name} (\n"
        col_defs = []
        
        for col in schema["columns"]:
            nullable = "" if col["nullable"] else " NOT NULL"
            col_defs.append(f"    {col['name']} {col['type']}{nullable}")
        
        ddl += ",\n".join(col_defs)
        ddl += "\n);"
        
        return ddl
    
    def get_all_schemas(self) -> Dict[str, Dict]:
        """
        Get schemas for all tables in the database.
        
        Returns:
            Dictionary mapping table names to their schemas
        """
        tables = self.get_table_names()
        return {table: self.get_table_schema(table) for table in tables}

# Singleton instance for reuse
_db_connector = None

def get_db_connector() -> DatabaseConnector:
    """Factory function to get database connector singleton."""
    global _db_connector
    if _db_connector is None:
        _db_connector = DatabaseConnector()
    return _db_connector
