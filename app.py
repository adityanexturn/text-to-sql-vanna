"""
Streamlit UI for Multi-Agent Text-to-SQL RAG System with Chat History
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from src.agents.database_agent import get_database_agent
from src.agents.validator import validate_sql
from src.visualization.plotly_charts import generate_plot

# Page config
st.set_page_config(
    page_title="Text-to-SQL RAG Agent", 
    page_icon="🤖",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        border-left: 4px solid #1f77b4;
        background-color: #f0f2f6;
    }
    .chat-timestamp {
        font-size: 0.8rem;
        color: #666;
        margin-bottom: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "agent" not in st.session_state:
    with st.spinner("Initializing AI Agent..."):
        try:
            st.session_state.agent = get_database_agent()
        except Exception as e:
            st.error(f"❌ Initialization failed: {e}")
            st.stop()

# Header
st.markdown('<div class="main-header">🤖 Multi-Agent Text-to-SQL RAG System</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Ask questions about your Company Data in natural language</div>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("📝 Example Questions")
    
    example_questions = [
        "Show me all employees in Engineering",
        "What is the average salary by department?",
        "Top 10 highest paid employees with their departments",
        "Average salary by department",
        "Employees hired after 2021",
        "Number of employees per department",
    ]
    
    for idx, q in enumerate(example_questions):
        if st.button(q, key=f"example_{idx}", use_container_width=True):
            st.session_state.selected_question = q
            st.rerun()
    
    st.divider()
    
    # Chat history management
    st.subheader("💬 Chat History")
    st.info(f"**Total queries:** {len(st.session_state.chat_history)}")
    
    if st.button("🗑️ Clear History", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()
    
    if st.button("💾 Export History", use_container_width=True):
        if st.session_state.chat_history:
            history_df = pd.DataFrame([
                {
                    "timestamp": item["timestamp"],
                    "question": item["question"],
                    "sql": item["sql"],
                    "rows_returned": len(item["result"]) if not item["result"].empty else 0,
                    "status": "success" if item["success"] else "blocked"
                }
                for item in st.session_state.chat_history
            ])
            csv = history_df.to_csv(index=False)
            st.download_button(
                "Download CSV",
                csv,
                "chat_history.csv",
                "text/csv",
                use_container_width=True
            )
    
    st.divider()
    st.subheader("📊 Database Info")
    st.info("""
    **Tables:** 2  
    **Employees:** 20  
    **Departments:** 20
    """)

# Main input
question = st.text_input(
    "🔍 Ask your question:",
    placeholder="e.g., Show me employees in the Engineering department",
    key="question_input",
    value=st.session_state.get("selected_question", "")
)

# Clear after use to prevent re-filling on next interaction
if "selected_question" in st.session_state and question:
    del st.session_state.selected_question

# Process question
if question:
    agent = st.session_state.agent
    
    with st.spinner("🧠 Thinking... (Retrieving schema & generating SQL)"):
        try:
            # Generate SQL
            sql, tables_used = agent.generate_sql(question)
            
            # Validate SQL
            is_safe, safety_message = validate_sql(sql)
            
        except Exception as e:
            st.error(f"❌ Error generating SQL: {e}")
            st.stop()
    
    # Display results
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("🔍 Generated SQL")
        st.code(sql, language="sql")
        
        if is_safe:
            st.success(f"✅ {safety_message}")
        else:
            st.error(f"🚫 {safety_message}")
        
        st.info(f"📋 **Tables Retrieved (RAG):** {', '.join(tables_used)}")
    
    df = pd.DataFrame()
    
    with col2:
        if is_safe:
            try:
                with st.spinner("⚡ Executing query..."):
                    df = agent.execute_sql(sql)
                
                if not df.empty:
                    st.subheader(f"📊 Results ({len(df)} rows)")
                    st.dataframe(df, use_container_width=True, height=300)
                    
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="💾 Download CSV",
                        data=csv,
                        file_name="query_results.csv",
                        mime="text/csv"
                    )
                else:
                    st.warning("⚠️ Query returned no results")
                    
            except Exception as e:
                st.error(f"❌ SQL Execution Error: {e}")
                is_safe = False
        else:
            st.warning("🚫 Query blocked for safety reasons")
    
    # Save to history
    st.session_state.chat_history.append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "question": question,
        "sql": sql,
        "tables_used": tables_used,
        "result": df,
        "success": is_safe and not df.empty,
        "safety_message": safety_message
    })
    
    # Visualization
    if is_safe and not df.empty:
        st.divider()
        st.subheader("📈 Visualization")
        
        fig = generate_plot(df)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("ℹ️ No suitable visualization available for this data")

# Display chat history
if st.session_state.chat_history:
    st.divider()
    st.header("💬 Chat History")
    
    # Reverse to show newest first
    for idx, item in enumerate(reversed(st.session_state.chat_history)):
        with st.expander(f"🕐 {item['timestamp']} - {item['question'][:60]}...", expanded=(idx == 0)):
            st.markdown(f"**Question:** {item['question']}")
            st.code(item['sql'], language='sql')
            
            if item['success']:
                st.success(f"✅ Returned {len(item['result'])} rows")
                st.dataframe(item['result'], use_container_width=True)
                
                # Show chart in history too
                fig = generate_plot(item['result'])
                if fig:
                    st.plotly_chart(fig, use_container_width=True, key=f"history_chart_{idx}")
            else:
                st.warning(f"⚠️ {item['safety_message']}")

# Footer
st.divider()
st.markdown("""
    <div style='text-align: center; color: #666; font-size: 0.9rem;'>
    Built with Vanna AI • ChromaDB • OpenAI • Streamlit
    </div>
""", unsafe_allow_html=True)
