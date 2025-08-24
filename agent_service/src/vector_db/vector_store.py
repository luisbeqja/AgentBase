"""
Vector database implementation using ChromaDB for Olist data.
"""
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional
import os
from pathlib import Path


class OlistVectorStore:
    """Vector store for Olist e-commerce data using ChromaDB."""
    
    def __init__(self, 
                 persist_directory: str = "data/vector_db",
                 embedding_model: str = "all-MiniLM-L6-v2",
                 collection_name: str = "olist_data"):
        """
        Initialize the vector store.
        
        Args:
            persist_directory: Directory to persist the ChromaDB data
            embedding_model: Sentence transformer model for embeddings
            collection_name: Name of the ChromaDB collection
        """
        self.persist_directory = persist_directory
        self.embedding_model_name = embedding_model
        self.collection_name = collection_name
        
        # Create persist directory if it doesn't exist
        Path(persist_directory).mkdir(parents=True, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Initialize embedding model
        self.embedding_model = SentenceTransformer(embedding_model)
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection(name=collection_name)
        except:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": "Olist e-commerce data embeddings"}
            )
            print(f"Created new collection: {collection_name}")
    
    def add_documents(self, documents: List[Dict[str, Any]], batch_size: int = 100):
        """
        Add documents to the vector store.
        
        Args:
            documents: List of documents with 'id', 'content', and 'metadata'
            batch_size: Number of documents to process in each batch
        """
        print(f"Adding {len(documents)} documents to vector store...")
        
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            
            # Extract components for this batch
            ids = [doc['id'] for doc in batch]
            contents = [doc['content'] for doc in batch]
            metadatas = [doc['metadata'] for doc in batch]
            
            # Generate embeddings
            print(f"Generating embeddings for batch {i//batch_size + 1}/{(len(documents)-1)//batch_size + 1}")
            embeddings = self.embedding_model.encode(contents).tolist()
            
            # Add to collection
            self.collection.add(
                ids=ids,
                documents=contents,
                embeddings=embeddings,
                metadatas=metadatas
            )
        
        print(f"Successfully added {len(documents)} documents to vector store")
    
    def search(self, 
               query: str, 
               n_results: int = 10,
               filter_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Search the vector store for similar documents.
        
        Args:
            query: Search query text
            n_results: Number of results to return
            filter_metadata: Optional metadata filters
            
        Returns:
            List of search results with documents, metadata, and distances
        """
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query]).tolist()[0]
        
        # Prepare search parameters
        search_params = {
            "query_embeddings": [query_embedding],
            "n_results": n_results
        }
        
        if filter_metadata:
            search_params["where"] = filter_metadata
        
        # Perform search
        results = self.collection.query(**search_params)
        
        # Format results
        formatted_results = []
        for i in range(len(results['ids'][0])):
            formatted_results.append({
                'id': results['ids'][0][i],
                'document': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'distance': results['distances'][0][i]
            })
        
        return formatted_results
    
    def search_by_type(self, 
                       query: str, 
                       data_type: str,
                       n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search for documents of a specific type.
        
        Args:
            query: Search query
            data_type: Type of data to search (product, customer, order, review, seller)
            n_results: Number of results to return
        """
        return self.search(
            query=query,
            n_results=n_results,
            filter_metadata={"type": data_type}
        )
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection."""
        count = self.collection.count()
        
        # Get sample of metadata to understand data types
        sample = self.collection.get(limit=100)
        types = {}
        if sample['metadatas']:
            for metadata in sample['metadatas']:
                data_type = metadata.get('type', 'unknown')
                types[data_type] = types.get(data_type, 0) + 1
        
        return {
            'total_documents': count,
            'data_types': types,
            'collection_name': self.collection_name,
            'embedding_model': self.embedding_model_name
        }
    
    def reset_collection(self):
        """Reset (delete) the collection. Use with caution!"""
        self.client.delete_collection(name=self.collection_name)
        self.collection = self.client.create_collection(
            name=self.collection_name,
            metadata={"description": "Olist e-commerce data embeddings"}
        )
        print(f"Reset collection: {self.collection_name}")
    
    def close(self):
        """Close the vector store (if needed for cleanup)."""
        # ChromaDB handles persistence automatically
        pass
