"""
Search tools for querying the Olist vector database in the RAG system.
"""
from typing import List, Dict, Any, Optional
import json
from agno.tools import tool
from vector_db.vector_store import OlistVectorStore


# Global vector store instance to reuse across tools
_vector_store = None

def get_vector_store() -> OlistVectorStore:
    """Get or create a vector store instance."""
    global _vector_store
    if _vector_store is None:
        # Use absolute path to ensure we always use the same vector database
        # regardless of current working directory
        from pathlib import Path
        agent_service_root = Path(__file__).parent.parent.parent
        vector_db_path = str(agent_service_root / "data" / "vector_db")
        _vector_store = OlistVectorStore(persist_directory=vector_db_path)
    return _vector_store


@tool(
    name="olist_vector_search",
    description="Search the Olist e-commerce database for products, customers, orders, reviews, and sellers using semantic search"
)
def olist_vector_search(query: str, n_results: int = 10) -> str:
    """
    Search the vector database for relevant information.
    
    Args:
        query: Natural language search query
        n_results: Number of results to return (default: 10)
        
    Returns:
        JSON string with search results
    """
    print(f"🔍 Searching Olist database for: '{query}' (expecting {n_results} results)")
    try:
        vector_store = get_vector_store()
        results = vector_store.search(query, n_results)
        
        formatted_results = []
        for result in results:
            formatted_results.append({
                'content': result['document'],
                'metadata': result['metadata'],
                'relevance_score': 1 - result['distance']  # Convert distance to similarity score
            })
        
        print(f"✅ Found {len(formatted_results)} results")
        return json.dumps({
            'status': 'success',
            'query': query,
            'results_count': len(formatted_results),
            'results': formatted_results
        }, indent=2)
        
    except Exception as e:
        print(f"❌ Search failed: {str(e)}")
        return json.dumps({
            'status': 'error',
            'message': f"Search failed: {str(e)}"
        })


@tool(
    name="olist_product_search",
    description="Search specifically for products in the Olist database by category, properties, or characteristics"
)
def olist_product_search(query: str, n_results: int = 5) -> str:
    """
    Search for products in the vector database.
    
    Args:
        query: Product search query (e.g., "perfumaria products", "heavy items", "electronics")
        n_results: Number of results to return
        
    Returns:
        JSON string with product search results
    """
    try:
        vector_store = get_vector_store()
        results = vector_store.search_by_type(query, "product", n_results)
        
        products = []
        for result in results:
            products.append({
                'product_info': result['document'],
                'product_id': result['metadata'].get('product_id'),
                'category': result['metadata'].get('category'),
                'weight_g': result['metadata'].get('weight_g'),
                'dimensions_cm': result['metadata'].get('dimensions_cm'),
                'relevance_score': 1 - result['distance']
            })
        
        return json.dumps({
            'status': 'success',
            'query': query,
            'products_found': len(products),
            'products': products
        }, indent=2)
        
    except Exception as e:
        return json.dumps({
            'status': 'error',
            'message': f"Product search failed: {str(e)}"
        })


@tool(
    name="olist_order_search",
    description="Search for orders in the Olist database by status, location, value, or other order characteristics"
)
def olist_order_search(query: str, n_results: int = 5) -> str:
    """
    Search for orders in the vector database.
    
    Args:
        query: Order search query (e.g., "delivered orders", "high value orders", "São Paulo orders")
        n_results: Number of results to return
        
    Returns:
        JSON string with order search results
    """
    try:
        vector_store = get_vector_store()
        results = vector_store.search_by_type(query, "order", n_results)
        
        orders = []
        for result in results:
            orders.append({
                'order_info': result['document'],
                'order_id': result['metadata'].get('order_id'),
                'status': result['metadata'].get('status'),
                'customer_id': result['metadata'].get('customer_id'),
                'purchase_date': result['metadata'].get('purchase_date'),
                'relevance_score': 1 - result['distance']
            })
        
        return json.dumps({
            'status': 'success',
            'query': query,
            'orders_found': len(orders),
            'orders': orders
        }, indent=2)
        
    except Exception as e:
        return json.dumps({
            'status': 'error',
            'message': f"Order search failed: {str(e)}"
        })


@tool(
    name="olist_review_search",
    description="Search customer reviews in the Olist database by sentiment, rating, content, or keywords"
)
def olist_review_search(query: str, n_results: int = 5) -> str:
    """
    Search for customer reviews in the vector database.
    
    Args:
        query: Review search query (e.g., "positive reviews", "delivery complaints", "5 star reviews")
        n_results: Number of results to return
        
    Returns:
        JSON string with review search results
    """
    try:
        vector_store = get_vector_store()
        results = vector_store.search_by_type(query, "review", n_results)
        
        reviews = []
        for result in results:
            reviews.append({
                'review_content': result['document'],
                'review_id': result['metadata'].get('review_id'),
                'order_id': result['metadata'].get('order_id'),
                'score': result['metadata'].get('score'),
                'creation_date': result['metadata'].get('creation_date'),
                'relevance_score': 1 - result['distance']
            })
        
        return json.dumps({
            'status': 'success',
            'query': query,
            'reviews_found': len(reviews),
            'reviews': reviews
        }, indent=2)
        
    except Exception as e:
        return json.dumps({
            'status': 'error',
            'message': f"Review search failed: {str(e)}"
        })


@tool(
    name="olist_database_stats",
    description="Get statistics and information about the Olist vector database"
)
def olist_database_stats() -> str:
    """
    Get statistics about the vector database.
    
    Returns:
        JSON string with database statistics
    """
    try:
        vector_store = get_vector_store()
        stats = vector_store.get_collection_stats()
        return json.dumps({
            'status': 'success',
            'database_stats': stats
        }, indent=2)
        
    except Exception as e:
        return json.dumps({
            'status': 'error',
            'message': f"Failed to get stats: {str(e)}"
        })


def get_olist_search_tools() -> List:
    """
    Get all Olist search tools for the RAG agent.
    
    Returns:
        List of search tools for the RAG agent
    """
    return [
        olist_vector_search,
        olist_product_search,
        olist_order_search,
        olist_review_search,
        olist_database_stats
    ]