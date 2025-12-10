"""
Database Agent that fetches live schema and generates SQL.
Uses Vanna 2.0 Agent API for SQL generation.
"""

from typing import List, Dict, Tuple
import pandas as pd
from openai import OpenAI
import os
from dotenv import load_dotenv

from src.database.connector import get_db_connector
from src.rag.table_recommender import get_table_recommender

load_dotenv()

class DatabaseAgent:
    def __init__(self):
        """Initialize the Database Agent."""
        self.db = get_db_connector()
        self.recommender = get_table_recommender()
        
        # Initialize OpenAI client directly (since Vanna 2.0 is complex)
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in .env")
        
        self.client = OpenAI(api_key=api_key)
        print("✓ Database Agent initialized")
    
    def _fetch_schemas_for_tables(self, table_names: List[str]) -> str:
        """
        Fetch live DDL for the recommended tables.
        
        Args:
            table_names: List of table names
            
        Returns:
            Formatted DDL string
        """
        ddl_parts = []
        for table in table_names:
            ddl = self.db.get_ddl(table)
            ddl_parts.append(ddl)
        
        return "\n\n".join(ddl_parts)
    
    def _build_system_prompt(self, schemas: str) -> str:
        """
        Build a database-specific system prompt.
        
        Args:
            schemas: DDL for relevant tables
            
        Returns:
            System prompt string
        """
        prompt = f"""You are an expert SQLite database assistant.

**Database Schema:**
{schemas}

**Important Rules:**
1. Generate ONLY valid SQLite SELECT queries
2. Use proper JOIN syntax when needed
3. Always use table aliases (e.g., e for employees, d for departments)
4. Column names are case-sensitive
5. Use aggregate functions (SUM, AVG, COUNT) when appropriate
6. Add ORDER BY and LIMIT when relevant
7. Return ONLY the SQL query, no explanations or markdown

**Examples:**
- For "employees in Engineering": SELECT e.* FROM employees e JOIN departments d ON e.dept_id = d.dept_id WHERE d.dept_name = 'Engineering'
- For "average salary by department": SELECT d.dept_name, AVG(e.salary) as avg_salary FROM employees e JOIN departments d ON e.dept_id = d.dept_id GROUP BY d.dept_name
"""
        return prompt
    
    def generate_sql(self, question: str) -> Tuple[str, List[str]]:
        """
        Generate SQL query from natural language question.
        
        Args:
            question: User's natural language question
            
        Returns:
            Tuple of (sql_query, tables_used)
        """
        # Step 1: Get relevant tables via RAG
        recommended_tables = self.recommender.recommend_tables(question)
        
        # Step 2: Fetch live schemas
        schemas = self._fetch_schemas_for_tables(recommended_tables)
        
        # Step 3: Build system prompt
        system_prompt = self._build_system_prompt(schemas)
        
        # Step 4: Call OpenAI to generate SQL
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Generate SQL query for: {question}"}
            ],
            temperature=0,
            max_tokens=500
        )
        
        sql = response.choices[0].message.content.strip()
        
        # Clean up markdown formatting if present
        sql = sql.replace("``````", "").strip()
        
        print(f"✓ Generated SQL for '{question}'")
        
        return sql, recommended_tables
    
    def execute_sql(self, sql: str) -> pd.DataFrame:
        """
        Execute SQL query and return results.
        
        Args:
            sql: SQL query string
            
        Returns:
            DataFrame with results
        """
        return self.db.execute_query(sql)
    
    def ask(self, question: str) -> Dict:
        """
        Full pipeline: question -> SQL -> results.
        
        Args:
            question: Natural language question
            
        Returns:
            Dictionary with sql, tables_used, and dataframe
        """
        sql, tables = self.generate_sql(question)
        df = self.execute_sql(sql)
        
        return {
            "question": question,
            "sql": sql,
            "tables_used": tables,
            "result": df
        }

# Singleton
_database_agent = None

def get_database_agent() -> DatabaseAgent:
    """Factory function for Database Agent singleton."""
    global _database_agent
    if _database_agent is None:
        _database_agent = DatabaseAgent()
    return _database_agent
