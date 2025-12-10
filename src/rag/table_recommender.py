"""
Table Recommender Agent using ChromaDB for semantic search.
Finds relevant tables based on user's question.
"""

import chromadb
from chromadb.config import Settings
from typing import List, Dict
import os

from src.rag.table_metadata import (
    TABLE_METADATA,
    TABLE_RELATIONSHIPS,
    SAMPLE_QUERIES,
    get_table_for_question_keywords
)

class TableRecommender:
    def __init__(self, persist_directory: str = None):
        """
        Initialize ChromaDB vector store for table metadata.
        
        Args:
            persist_directory: Directory to persist ChromaDB data
        """
        if persist_directory is None:
            persist_directory = os.path.join(os.getcwd(), "chroma_db")
        
        self.persist_directory = persist_directory
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="table_metadata",
            metadata={"description": "Metadata about database tables for RAG"}
        )
        
        print(f"✓ ChromaDB initialized at {persist_directory}")
        
        # Initialize metadata if collection is empty
        if self.collection.count() == 0:
            self._populate_metadata()
    
    def _populate_metadata(self):
        """
        Populate ChromaDB with table metadata.
        Run this once to train the retriever.
        """
        print("Populating ChromaDB with table metadata...")
        
        documents = []
        metadatas = []
        ids = []
        
        # Add table descriptions
        for idx, table in enumerate(TABLE_METADATA):
            # Main table description
            doc = f"Table: {table['table_name']}\n"
            doc += f"Description: {table['description']}\n"
            doc += "Columns:\n"
            for col, desc in table['columns'].items():
                doc += f"  - {col}: {desc}\n"
            
            documents.append(doc)
            metadatas.append({
                "type": "table_description",
                "table_name": table['table_name']
            })
            ids.append(f"table_desc_{idx}")
            
            # Add sample questions
            for q_idx, question in enumerate(table['sample_questions']):
                documents.append(question)
                metadatas.append({
                    "type": "sample_question",
                    "table_name": table['table_name']
                })
                ids.append(f"question_{table['table_name']}_{q_idx}")
        
        # Add sample SQL queries
        for idx, query in enumerate(SAMPLE_QUERIES):
            doc = f"Question: {query['question']}\n"
            doc += f"SQL: {query['sql']}\n"
            doc += f"Tables: {', '.join(query['tables_used'])}"
            
            documents.append(doc)
            metadatas.append({
                "type": "sample_sql",
                "tables_used": ",".join(query['tables_used'])
            })
            ids.append(f"sql_sample_{idx}")
        
        # Add to ChromaDB
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
        print(f"✓ Added {len(documents)} documents to ChromaDB")
    
    def recommend_tables(self, question: str, top_k: int = 5) -> List[str]:
        """
        Recommend relevant tables based on user question using semantic search.
        
        Args:
            question: User's natural language question
            top_k: Number of results to retrieve
            
        Returns:
            List of relevant table names
        """
        # Query ChromaDB
        results = self.collection.query(
            query_texts=[question],
            n_results=top_k
        )
        
        # Extract table names from metadata
        table_names = set()
        
        if results['metadatas'] and len(results['metadatas'][0]) > 0:
            for metadata in results['metadatas'][0]:
                if 'table_name' in metadata:
                    table_names.add(metadata['table_name'])
                elif 'tables_used' in metadata:
                    # For SQL samples that use multiple tables
                    tables = metadata['tables_used'].split(',')
                    table_names.update(tables)
        
        # Fallback to keyword matching if no results
        if not table_names:
            print("⚠ Vector search returned no results, using keyword fallback")
            table_names = set(get_table_for_question_keywords(question))
        
        recommended = list(table_names)
        print(f"📋 Recommended tables for '{question}': {recommended}")
        
        return recommended
    
    def get_relevant_context(self, question: str, top_k: int = 3) -> List[Dict]:
        """
        Get full context (documents + metadata) for a question.
        
        Args:
            question: User's question
            top_k: Number of results
            
        Returns:
            List of context dictionaries
        """
        results = self.collection.query(
            query_texts=[question],
            n_results=top_k
        )
        
        context = []
        if results['documents'] and results['metadatas']:
            for doc, metadata in zip(results['documents'][0], results['metadatas'][0]):
                context.append({
                    "document": doc,
                    "metadata": metadata
                })
        
        return context
    
    def reset_metadata(self):
        """Delete and repopulate metadata. Use if you update TABLE_METADATA."""
        self.client.delete_collection("table_metadata")
        self.collection = self.client.get_or_create_collection(
            name="table_metadata",
            metadata={"description": "Metadata about database tables for RAG"}
        )
        self._populate_metadata()
        print("✓ Metadata reset complete")

# Singleton instance
_table_recommender = None

def get_table_recommender() -> TableRecommender:
    """Factory function to get table recommender singleton."""
    global _table_recommender
    if _table_recommender is None:
        _table_recommender = TableRecommender()
    return _table_recommender
