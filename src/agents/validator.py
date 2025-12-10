def validate_sql(sql_query):
    """
    Validates that the generated SQL is safe (read-only).
    """
    forbidden_keywords = [
        "DROP", "DELETE", "INSERT", "UPDATE", "ALTER", "TRUNCATE", "CREATE", "GRANT", "REVOKE"
    ]
    
    upper_sql = sql_query.upper()
    
    for keyword in forbidden_keywords:
        # Check for whole words to avoid false positives
        if f" {keyword} " in f" {upper_sql} ":
            return False, f"Dangerous keyword detected: {keyword}"
            
    return True, "SQL is safe"
