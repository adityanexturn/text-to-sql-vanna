"""
Metadata about tables for RAG retrieval.
This is what goes into the vector database (ChromaDB).
"""

from typing import List, Dict

# Detailed descriptions of your two tables
TABLE_METADATA = [
    {
        "table_name": "employees",
        "description": (
            "Contains employee information including personal details, job information, "
            "and compensation. Links to departments via dept_id foreign key."
        ),
        "columns": {
            "emp_id": "Primary key, unique employee identifier",
            "employee_code": "Company employee code (e.g., EMP1001)",
            "first_name": "Employee's first name",
            "last_name": "Employee's last name",
            "email": "Work email address",
            "job_title": "Current job title/role (e.g., Senior Engineer, Sales Manager)",
            "salary": "Annual salary in INR (Indian Rupees)",
            "hire_date": "Date when employee was hired (YYYY-MM-DD)",
            "dept_id": "Foreign key linking to departments table",
            "employment_type": "Type of employment (Full-Time, Contract, Intern)"
        },
        "sample_questions": [
            "Who are the employees in the Engineering department?",
            "What is the average salary of employees?",
            "List all employees hired after 2021",
            "Show me employees with salary greater than 1500000",
            "Who works in Bangalore?",
            "Find the highest paid employee"
        ]
    },
    {
        "table_name": "departments",
        "description": (
            "Contains department information including location, budget, and team size. "
            "is_tech field indicates if it's a technical department (1=yes, 0=no)."
        ),
        "columns": {
            "dept_id": "Primary key, unique department identifier",
            "dept_code": "Short department code (e.g., ENG, HR, SLS)",
            "dept_name": "Full department name (e.g., Engineering, Human Resources)",
            "location_city": "City where department is located",
            "location_country": "Country where department is located (India)",
            "floor_number": "Office floor number",
            "headcount_planned": "Planned team size/headcount",
            "budget_annual": "Annual department budget in INR",
            "is_tech": "1 if technical department, 0 if non-technical",
            "created_at": "Date when department was created"
        },
        "sample_questions": [
            "Which departments are located in Bangalore?",
            "What is the total budget across all departments?",
            "List all tech departments",
            "Show departments with budget over 10000000",
            "Which department is on floor 5?",
            "How many departments are there?"
        ]
    }
]

# Relationships between tables
TABLE_RELATIONSHIPS = [
    {
        "type": "one-to-many",
        "from_table": "departments",
        "from_column": "dept_id",
        "to_table": "employees",
        "to_column": "dept_id",
        "description": "One department can have many employees"
    }
]

# Common queries that require joins
SAMPLE_QUERIES = [
    {
        "question": "Show employees with their department names",
        "sql": "SELECT e.first_name, e.last_name, d.dept_name FROM employees e JOIN departments d ON e.dept_id = d.dept_id",
        "tables_used": ["employees", "departments"]
    },
    {
        "question": "What is the average salary in the Engineering department?",
        "sql": "SELECT AVG(e.salary) as avg_salary FROM employees e JOIN departments d ON e.dept_id = d.dept_id WHERE d.dept_name = 'Engineering'",
        "tables_used": ["employees", "departments"]
    },
    {
        "question": "List all employees in tech departments",
        "sql": "SELECT e.first_name, e.last_name, e.job_title FROM employees e JOIN departments d ON e.dept_id = d.dept_id WHERE d.is_tech = 1",
        "tables_used": ["employees", "departments"]
    },
    {
        "question": "Show total salary per department",
        "sql": "SELECT d.dept_name, SUM(e.salary) as total_salary FROM employees e JOIN departments d ON e.dept_id = d.dept_id GROUP BY d.dept_name",
        "tables_used": ["employees", "departments"]
    }
]

def get_table_metadata(table_name: str = None) -> List[Dict]:
    """
    Get metadata for a specific table or all tables.
    
    Args:
        table_name: Optional table name filter
        
    Returns:
        List of table metadata dictionaries
    """
    if table_name:
        return [t for t in TABLE_METADATA if t["table_name"] == table_name]
    return TABLE_METADATA

def get_all_sample_questions() -> List[str]:
    """Get all sample questions across all tables."""
    questions = []
    for table in TABLE_METADATA:
        questions.extend(table["sample_questions"])
    return questions

def get_table_for_question_keywords(question: str) -> List[str]:
    """
    Simple keyword-based table recommendation.
    This is a fallback if vector search fails.
    
    Args:
        question: User's natural language question
        
    Returns:
        List of relevant table names
    """
    question_lower = question.lower()
    relevant_tables = set()
    
    # Keywords for employees table
    employee_keywords = ["employee", "staff", "worker", "salary", "hire", "job", "title"]
    # Keywords for departments table
    dept_keywords = ["department", "dept", "budget", "location", "floor", "tech"]
    
    for keyword in employee_keywords:
        if keyword in question_lower:
            relevant_tables.add("employees")
    
    for keyword in dept_keywords:
        if keyword in question_lower:
            relevant_tables.add("departments")
    
    # If no keywords matched, return both tables (safe default)
    if not relevant_tables:
        return ["employees", "departments"]
    
    return list(relevant_tables)
