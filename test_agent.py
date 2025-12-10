from src.agents.database_agent import get_database_agent

agent = get_database_agent()

test_questions = [
    "Show me all employees in Engineering",
    "What is the average salary by department?",
    "List employees with salary over 1500000",
    "Which departments are in Bangalore?",
    "Top 5 highest paid employees",
    "Show me employee named khushi dinkar and aditya"
]

for question in test_questions:
    print(f"\n{'='*60}")
    print(f"Q: {question}")
    print('='*60)
    
    result = agent.ask(question)
    
    print(f"\n📋 Tables used: {result['tables_used']}")
    print(f"\n🔍 Generated SQL:\n{result['sql']}")
    print(f"\n📊 Results ({len(result['result'])} rows):")
    print(result['result'])
