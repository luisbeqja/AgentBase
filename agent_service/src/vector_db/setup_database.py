"""
Script to set up and populate the Olist vector database.
"""
import os
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from vector_db.data_processor import OlistDataProcessor
from vector_db.vector_store import OlistVectorStore


def setup_vector_database(sqlite_path: str = "data/olist.sqlite", 
                         vector_db_path: str = "data/vector_db",
                         reset_existing: bool = False,
                         sample_mode: bool = True):
    """
    Set up and populate the vector database with Olist data.
    
    Args:
        sqlite_path: Path to the SQLite database
        vector_db_path: Path where vector database will be stored
        reset_existing: Whether to reset existing vector database
        sample_mode: If True, extract only sample data for testing
    """
    print("Setting up Olist Vector Database...")
    print(f"SQLite source: {sqlite_path}")
    print(f"Vector DB destination: {vector_db_path}")
    print("-" * 50)
    
    # Check if SQLite database exists
    if not os.path.exists(sqlite_path):
        print(f"Error: SQLite database not found at {sqlite_path}")
        return False
    
    try:
        # Initialize components
        print("1. Initializing data processor...")
        processor = OlistDataProcessor(sqlite_path)
        
        print("2. Initializing vector store...")
        vector_store = OlistVectorStore(persist_directory=vector_db_path)
        
        # Reset if requested
        if reset_existing:
            print("3. Resetting existing vector database...")
            vector_store.reset_collection()
        
        # Check if database is already populated
        stats = vector_store.get_collection_stats()
        if stats['total_documents'] > 0 and not reset_existing:
            print(f"Vector database already contains {stats['total_documents']} documents.")
            print("Use reset_existing=True to repopulate.")
            return True
        
        # Extract data from SQLite
        print("3. Extracting data from SQLite database...")
        all_data = processor.extract_all_data(sample_mode=sample_mode)
        print(f"Extracted {len(all_data)} total documents")
        
        # Add data to vector store
        print("4. Adding documents to vector store...")
        vector_store.add_documents(all_data)
        
        # Get final statistics
        final_stats = vector_store.get_collection_stats()
        print("\n" + "=" * 50)
        print("SETUP COMPLETE!")
        print("=" * 50)
        print(f"Total documents: {final_stats['total_documents']}")
        print("Data types:")
        for data_type, count in final_stats['data_types'].items():
            print(f"  - {data_type}: {count}")
        print(f"Vector model: {final_stats['embedding_model']}")
        print(f"Collection: {final_stats['collection_name']}")
        
        # Cleanup
        processor.close()
        vector_store.close()
        
        return True
        
    except Exception as e:
        print(f"Error during setup: {str(e)}")
        return False


def test_vector_database(vector_db_path: str = "data/vector_db"):
    """
    Test the vector database with sample queries.
    
    Args:
        vector_db_path: Path to the vector database
    """
    print("\nTesting Vector Database...")
    print("-" * 30)
    
    try:
        vector_store = OlistVectorStore(persist_directory=vector_db_path)
        
        # Test queries
        test_queries = [
            "perfumaria products",
            "orders from São Paulo",
            "positive customer reviews",
            "heavy products over 1000g",
            "delivered orders with high value"
        ]
        
        for query in test_queries:
            print(f"\nQuery: '{query}'")
            results = vector_store.search(query, n_results=3)
            print(f"Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                doc_type = result['metadata'].get('type', 'unknown')
                score = 1 - result['distance']
                print(f"  {i}. [{doc_type}] Score: {score:.3f}")
                # Show first 100 chars of content
                content = result['document'][:100].replace('\n', ' ')
                print(f"     {content}...")
        
        vector_store.close()
        print("\nVector database test completed successfully!")
        
    except Exception as e:
        print(f"Error during testing: {str(e)}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Set up Olist Vector Database")
    parser.add_argument("--sqlite-path", default="data/olist.sqlite", 
                       help="Path to SQLite database")
    parser.add_argument("--vector-db-path", default="data/vector_db",
                       help="Path for vector database storage")
    parser.add_argument("--reset", action="store_true",
                       help="Reset existing vector database")
    parser.add_argument("--test-only", action="store_true",
                       help="Only run tests, don't set up database")
    
    args = parser.parse_args()
    
    if args.test_only:
        test_vector_database(args.vector_db_path)
    else:
        success = setup_vector_database(
            sqlite_path=args.sqlite_path,
            vector_db_path=args.vector_db_path,
            reset_existing=args.reset
        )
        
        if success:
            test_vector_database(args.vector_db_path)
