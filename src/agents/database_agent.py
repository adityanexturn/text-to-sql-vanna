"""
Database Agent that fetches live schema and generates SQL.
Implements Fallback Logic: OpenAI -> Gemini.
"""

from typing import List, Dict, Tuple
import pandas as pd
from openai import OpenAI
import google.generativeai as genai
import os
from dotenv import load_dotenv

from src.database.connector import get_db_connector
from src.rag.table_recommender import get_table_recommender

load_dotenv()

class DatabaseAgent:
    def __init__(self):
        """Initialize the Database Agent with Multi-Provider Support."""
        self.db = get_db_connector()
        self.recommender = get_table_recommender()
        
        # 1. Setup OpenAI
        self.openai_key = os.getenv("OPENAI_API_KEY")
        self.openai_client = None
        if self.openai_key:
            self.openai_client = OpenAI(api_key=self.openai_key)
        
        # 2. Setup Gemini (Fallback)
        self.gemini_key = os.getenv("GEMINI_API_KEY")
        if self.gemini_key:
            genai.configure(api_key=self.gemini_key)
            self.gemini_model = genai.GenerativeModel('gemini-2.5-flash') 
        
        if not self.openai_key and not self.gemini_key:
            raise ValueError("❌ No API keys found! Please set OPENAI_API_KEY or GEMINI_API_KEY in .env")
            
        print("✓ Database Agent initialized (Dual-Provider Mode)")
    
    def _fetch_schemas_for_tables(self, table_names: List[str]) -> str:
        """Fetch live DDL for the recommended tables."""
        ddl_parts = []
        for table in table_names:
            ddl = self.db.get_ddl(table)
            ddl_parts.append(ddl)
        return "\n\n".join(ddl_parts)
    
    def _build_system_prompt(self, schemas: str) -> str:
        """Build a database-specific system prompt."""
        return f"""You are an expert SQLite database assistant.

**Database Schema:**
{schemas}

**Important Rules:**
1. Generate ONLY valid SQLite SELECT queries
2. Use proper JOIN syntax when needed
3. Always use table aliases (e.g., e for employees, d for departments)
4. Column names are case-sensitive
5. Return ONLY the SQL query, no explanations or markdown or code blocks

**Examples:**
- For "employees in Engineering": SELECT e.* FROM employees e JOIN departments d ON e.dept_id = d.dept_id WHERE d.dept_name = 'Engineering'
"""
    
    def _generate_with_openai(self, system_prompt: str, question: str) -> str:
        """Attempt to generate SQL using OpenAI."""
        if not self.openai_client:
            raise Exception("OpenAI client not initialized")
            
        response = self.openai_client.chat.completions.create(
            model="gpt-4o", # or gpt-4o-mini
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Generate SQL query for: {question}"}
            ],
            temperature=0,
            max_tokens=500
        )
        return response.choices[0].message.content.strip()

    def _generate_with_gemini(self, system_prompt: str, question: str) -> str:
        """Attempt to generate SQL using Google Gemini."""
        if not self.gemini_key:
            raise Exception("Gemini API key not found")
            
        # Gemini structure is slightly different (prompt + content combined)
        full_prompt = f"{system_prompt}\n\nUser Question: Generate SQL query for: {question}"
        
        response = self.gemini_model.generate_content(full_prompt)
        return response.text.strip()

    def generate_sql(self, question: str) -> Tuple[str, List[str]]:
        """
        Generate SQL query with Fallback logic (OpenAI -> Gemini).
        """
        # Step 1: Get relevant tables via RAG
        recommended_tables = self.recommender.recommend_tables(question)
        
        # Step 2: Fetch live schemas
        schemas = self._fetch_schemas_for_tables(recommended_tables)
        
        # Step 3: Build prompt
        system_prompt = self._build_system_prompt(schemas)
        
        sql = ""
        provider_used = "None"
        
        # Step 4: Attempt Generation with Fallback
        try:
            # TRY OPENAI FIRST
            print("🔄 Attempting generation with OpenAI...")
            sql = self._generate_with_openai(system_prompt, question)
            provider_used = "OpenAI"
            
        except Exception as e_openai:
            print(f"⚠️ OpenAI Failed: {e_openai}")
            print("🔄 Switching to Gemini fallback...")
            
            try:
                # TRY GEMINI SECOND
                sql = self._generate_with_gemini(system_prompt, question)
                provider_used = "Gemini"
                
            except Exception as e_gemini:
                print(f"❌ Gemini Failed: {e_gemini}")
                raise Exception(f"All AI providers failed. OpenAI: {e_openai} | Gemini: {e_gemini}")

        # Clean up markdown formatting (common in both)
        sql = sql.replace("``````", "").strip()
        
        print(f"✓ Generated SQL using {provider_used}")
        return sql, recommended_tables

    def execute_sql(self, sql: str) -> pd.DataFrame:
        return self.db.execute_query(sql)
    
    def ask(self, question: str) -> Dict:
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
    global _database_agent
    if _database_agent is None:
        _database_agent = DatabaseAgent()
    return _database_agent
