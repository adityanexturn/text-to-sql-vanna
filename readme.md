================================================================================
TEXT-TO-SQL RAG SYSTEM - SETUP & USAGE INSTRUCTIONS
================================================================================

PROJECT: Multi-Agent Text-to-SQL RAG System with Vanna AI, ChromaDB & OpenAI
Author: [Your Name]
Date: December 10, 2025

================================================================================
1. PROJECT OVERVIEW
================================================================================

This is a production-grade Text-to-SQL system that converts natural language
questions into SQL queries using Retrieval-Augmented Generation (RAG).

Architecture:
- Table Recommender Agent (ChromaDB vector search over table metadata)
- Database Agent (Live schema fetching + OpenAI SQL generation)
- SQL Validator (Read-only safety enforcement)
- Database Connector (SQLAlchemy execution on SQLite)
- Plotly Visualizations (Auto-generated charts)
- Streamlit UI (Interactive web interface with chat history)

Dataset:
- 2 tables: employees (20 rows) and departments (20 rows)
- 10 columns each
- Company employee and department data

================================================================================
2. PREREQUISITES
================================================================================

Required Software:
- Python 3.11 or higher (Python 3.9 will NOT work due to Vanna 2.0)
- pip (Python package manager)
- OpenAI API key with credits

System Requirements:
- macOS / Linux / Windows
- 2GB free disk space
- Internet connection (for OpenAI API calls)

================================================================================
3. INSTALLATION STEPS
================================================================================

Step 1: Clone/Download Project
-------------------------------
cd ~/Desktop
[Extract or git clone the project folder]
cd texttosql-vanna-ai


Step 2: Install Python 3.11 (if not installed)
-----------------------------------------------
# For macOS (using Homebrew):
brew install python@3.11

# Verify installation:
python3.11 --version


Step 3: Install Dependencies
-----------------------------
python3.11 -m pip install -r requirements.txt

This will install:
- chromadb (vector database)
- streamlit (web UI)
- sqlalchemy (database connector)
- pandas (data manipulation)
- openai (LLM API)
- vanna (Text-to-SQL framework)
- plotly (visualizations)
- python-dotenv (environment variables)


Step 4: Configure OpenAI API Key
---------------------------------
1. Get your API key from: https://platform.openai.com/api-keys
2. Create a file named ".env" in the project root:

   OPENAI_API_KEY=sk-your-actual-api-key-here

3. NEVER commit .env to git (already in .gitignore)


Step 5: Verify Database File Exists
------------------------------------
Ensure this file exists:
   data/company_two_tables.db

If missing, run:
   python3.11 src/database/create_db.py

================================================================================
4. TESTING (OPTIONAL BUT RECOMMENDED)
================================================================================

Test 1: Database Connection
----------------------------
python3.11 test_connector.py

Expected output:
✓ Connected to database
✓ Lists 2 tables (employees, departments)
✓ Shows sample data


Test 2: ChromaDB Vector Search
-------------------------------
python3.11 test_recommender.py

Expected output:
✓ ChromaDB initialized
✓ Metadata populated (18 documents)
✓ Recommends correct tables for sample questions


Test 3: Full Pipeline (SQL Generation)
---------------------------------------
python3.11 test_agent.py

Expected output:
✓ Generates SQL for 5 test questions
✓ Executes queries successfully
✓ Returns results as DataFrames


Test 4: OpenAI API Key
-----------------------
python3.11 test_api_key.py

Expected output:
✓ API key valid
✓ Successful API call
✓ Shows token usage

================================================================================
5. RUNNING THE APPLICATION
================================================================================

Start the Streamlit App:
------------------------
python3.11 -m streamlit run app.py

The app will open in your browser at:
   http://localhost:8501

If it doesn't open automatically, manually open the URL.


Stop the App:
-------------
Press Ctrl+C in the terminal


Suppress Tokenizer Warnings (Optional):
----------------------------------------
If you see tokenizer warnings, they're harmless but can be silenced
by ensuring this line is at the top of app.py:
   os.environ["TOKENIZERS_PARALLELISM"] = "false"

================================================================================
6. USING THE APPLICATION
================================================================================

Basic Usage:
------------
1. Type a natural language question in the input box
2. Or click an example question in the sidebar
3. Press Enter
4. View the generated SQL, results table, and visualization

Example Questions:
------------------
✓ "Show me all employees in Engineering"
✓ "What is the average salary by department?"
✓ "List employees with salary over 1500000"
✓ "Which departments are in Bangalore?"
✓ "Top 5 highest paid employees"
✓ "Total budget of tech departments"
✓ "Number of employees per department"

Features:
---------
📋 Generated SQL display (with syntax highlighting)
📊 Results table (sortable, scrollable)
📈 Auto-generated visualizations (bar, line, pie, scatter, histogram)
💬 Chat history (all past queries with timestamps)
💾 Export history as CSV
🗑️ Clear history button
📥 Download query results as CSV
✅ Safety validation (read-only enforcement)

================================================================================
7. PROJECT STRUCTURE
================================================================================

texttosql-vanna-ai/
│
├── data/
│   └── company_two_tables.db          # SQLite database
│
├── src/
│   ├── database/
│   │   ├── __init__.py
│   │   ├── create_db.py               # Database creation script
│   │   └── connector.py               # SQLAlchemy connector
│   │
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── table_metadata.py          # Metadata definitions
│   │   └── table_recommender.py       # ChromaDB vector search
│   │
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── database_agent.py          # SQL generation agent
│   │   └── validator.py               # Safety validator
│   │
│   └── visualization/
│       ├── __init__.py
│       └── plotly_charts.py           # Chart generation
│
├── chroma_db/                          # ChromaDB storage (auto-created)
├── app.py                              # Main Streamlit application
├── requirements.txt                    # Python dependencies
├── .env                                # API keys (create this)
├── .gitignore                          # Git ignore rules
├── instructions.txt                    # This file
└── README.md                           # Project documentation

================================================================================
8. TROUBLESHOOTING
================================================================================

Issue: "ModuleNotFoundError: No module named 'vanna'"
Solution: Run: python3.11 -m pip install -r requirements.txt

Issue: "SyntaxError: invalid syntax (match statement)"
Solution: You're using Python 3.9. Upgrade to Python 3.11+

Issue: "OPENAI_API_KEY not found"
Solution: Create .env file with your API key

Issue: "invalid_api_key error"
Solution: Get a new key from https://platform.openai.com/api-keys

Issue: "insufficient_quota error"
Solution: Add billing at https://platform.openai.com/account/billing

Issue: "Database file not found"
Solution: Run: python3.11 src/database/create_db.py

Issue: ChromaDB errors
Solution: Delete chroma_db/ folder and restart app (it will rebuild)

Issue: Streamlit won't start
Solution: Try: python3.11 -m pip install --upgrade streamlit

Issue: Charts not showing
Solution: Check if plotly is installed: pip list | grep plotly

================================================================================
9. CONFIGURATION & CUSTOMIZATION
================================================================================

Change OpenAI Model:
--------------------
Edit: src/agents/database_agent.py (line ~62)

Current: model="gpt-4o"
Options:
  - "gpt-4o-mini"      # Cheapest, still accurate for SQL
  - "gpt-3.5-turbo"    # Even cheaper, less accurate
  - "gpt-4-turbo"      # Most capable, expensive


Modify Table Metadata:
-----------------------
Edit: src/rag/table_metadata.py
- Add/modify table descriptions
- Update column descriptions
- Add sample questions
- Add example SQL queries

Then delete chroma_db/ folder and restart to rebuild vector store.


Add More Validation Rules:
---------------------------
Edit: src/agents/validator.py
Add keywords to forbidden_keywords list


Customize UI:
-------------
Edit: app.py
- Modify CSS in st.markdown() sections
- Change colors, fonts, layout
- Add new sidebar sections

================================================================================
11. BEST PRACTICES
================================================================================

✓ Always use Python 3.11+ (not 3.9)
✓ Keep .env file secret (never commit to git)
✓ Test with small queries first to verify setup
✓ Use gpt-4o-mini for development (cheaper)
✓ Monitor OpenAI usage dashboard regularly
✓ Export chat history periodically as backup
✓ Clear history before demos for clean slate

================================================================================
12. ADVANCED FEATURES (FUTURE ENHANCEMENTS)
================================================================================

Possible Extensions:
- Add more tables to the database
- Support for other databases (PostgreSQL, MySQL, etc.)
- Multi-user authentication
- Query result caching
- Natural language response generation (not just SQL)
- Scheduled queries / alerts
- Integration with Slack/Teams
- Voice input support

================================================================================
13. SUPPORT & RESOURCES
================================================================================

Vanna AI Documentation:
https://vanna.ai/docs/

ChromaDB Documentation:
https://docs.trychroma.com/

Streamlit Documentation:
https://docs.streamlit.io/

OpenAI API Documentation:
https://platform.openai.com/docs/

Plotly Documentation:
https://plotly.com/python/



================================================================================
15. QUICK START CHECKLIST
================================================================================

□ Python 3.11+ installed
□ requirements.txt installed
□ .env file created with OpenAI API key
□ Database file exists (data/company_two_tables.db)
□ Ran test_connector.py successfully
□ Ran test_api_key.py successfully
□ Started app with: python3.11 -m streamlit run app.py
□ Browser opened at http://localhost:8501
□ Tested at least 3 example questions
□ Verified chat history works
□ Exported history as CSV

If all items checked → You're ready to use the system! 🚀

================================================================================
END OF INSTRUCTIONS
================================================================================

