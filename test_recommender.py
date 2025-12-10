from src.rag.table_recommender import get_table_recommender

recommender = get_table_recommender()

# Test queries
test_questions = [
    "Show me all employees in Engineering",
    "What is the total budget by department?",
    "List employees with salary over 2000000",
    "Which departments are in Bangalore?",
    "Average salary by department"
]

for question in test_questions:
    print(f"\nQ: {question}")
    tables = recommender.recommend_tables(question)
    print(f"Recommended tables: {tables}")
