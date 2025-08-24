"""
Data processor for extracting and preparing Olist SQLite data for vector embeddings.
"""
import sqlite3
import pandas as pd
from typing import List, Dict, Any
from datetime import datetime


class OlistDataProcessor:
    """Process Olist SQLite data for vector database embedding."""
    
    def __init__(self, db_path: str):
        """Initialize the data processor with SQLite database path."""
        self.db_path = db_path
        self.connection = sqlite3.connect(db_path)
    
    def extract_product_data(self, sample_size: int = 100) -> List[Dict[str, Any]]:
        """Extract and prepare product data for embedding."""
        query = """
        SELECT 
            p.product_id,
            p.product_category_name,
            t.product_category_name_english,
            p.product_name_lenght,
            p.product_description_lenght,
            p.product_photos_qty,
            p.product_weight_g,
            p.product_length_cm,
            p.product_height_cm,
            p.product_width_cm
        FROM products p
        LEFT JOIN product_category_name_translation t 
            ON p.product_category_name = t.product_category_name
        LIMIT ?
        """
        
        df = pd.read_sql_query(query, self.connection, params=[sample_size])
        
        products = []
        for _, row in df.iterrows():
            # Create a comprehensive text description for embedding
            category = row['product_category_name_english'] or row['product_category_name'] or 'Unknown'
            
            description = f"""
            Product ID: {row['product_id']}
            Category: {category}
            Physical Properties:
            - Weight: {row['product_weight_g']}g
            - Dimensions: {row['product_length_cm']}cm x {row['product_width_cm']}cm x {row['product_height_cm']}cm
            - Number of photos: {row['product_photos_qty']}
            Content:
            - Product name length: {row['product_name_lenght']} characters
            - Product description length: {row['product_description_lenght']} characters
            """.strip()
            
            products.append({
                'id': f"product_{row['product_id']}",
                'content': description,
                'metadata': {
                    'type': 'product',
                    'product_id': row['product_id'],
                    'category': category,
                    'weight_g': row['product_weight_g'],
                    'dimensions_cm': f"{row['product_length_cm']}x{row['product_width_cm']}x{row['product_height_cm']}"
                }
            })
        
        return products
    
    def extract_customer_data(self, sample_size: int = 50) -> List[Dict[str, Any]]:
        """Extract and prepare customer data for embedding."""
        query = """
        SELECT 
            customer_id,
            customer_unique_id,
            customer_zip_code_prefix,
            customer_city,
            customer_state
        FROM customers
        LIMIT ?
        """
        
        df = pd.read_sql_query(query, self.connection, params=[sample_size])
        
        customers = []
        for _, row in df.iterrows():
            description = f"""
            Customer Profile:
            Customer ID: {row['customer_id']}
            Location: {row['customer_city']}, {row['customer_state']}
            ZIP Code Prefix: {row['customer_zip_code_prefix']}
            Customer Type: Individual customer in Brazilian e-commerce platform
            """.strip()
            
            customers.append({
                'id': f"customer_{row['customer_id']}",
                'content': description,
                'metadata': {
                    'type': 'customer',
                    'customer_id': row['customer_id'],
                    'city': row['customer_city'],
                    'state': row['customer_state'],
                    'zip_prefix': row['customer_zip_code_prefix']
                }
            })
        
        return customers
    
    def extract_order_data(self, sample_size: int = 50) -> List[Dict[str, Any]]:
        """Extract order data with payment information for embedding."""
        # Include payment information in a more efficient way
        query = """
        SELECT 
            o.order_id,
            o.customer_id,
            o.order_status,
            o.order_purchase_timestamp,
            o.order_approved_at,
            o.order_delivered_customer_date,
            o.order_estimated_delivery_date,
            op.payment_type,
            op.payment_installments,
            op.payment_value
        FROM orders o
        LEFT JOIN order_payments op ON o.order_id = op.order_id
        LIMIT ?
        """
        
        df = pd.read_sql_query(query, self.connection, params=[sample_size])
        
        # Group by order_id to handle multiple payments per order
        orders = []
        order_groups = df.groupby('order_id')
        
        for order_id, group in order_groups:
            first_row = group.iloc[0]
            
            # Aggregate payment information
            payment_types = group['payment_type'].dropna().unique().tolist()
            payment_types = [pt for pt in payment_types if pt]  # Remove empty strings
            total_payment_value = group['payment_value'].sum()
            payment_installments = group['payment_installments'].max()
            
            payment_method = ', '.join(payment_types) if payment_types else 'Not specified'
            
            description = f"""
            Order Details:
            Order ID: {order_id}
            Customer: {first_row['customer_id']}
            Status: {first_row['order_status']}
            Purchase Date: {first_row['order_purchase_timestamp']}
            Approved: {first_row['order_approved_at'] or 'Not approved'}
            Delivery: {first_row['order_delivered_customer_date'] or 'Not delivered'}
            Estimated Delivery: {first_row['order_estimated_delivery_date']}
            Payment Method: {payment_method}
            Total Payment Value: R$ {total_payment_value:.2f}
            Max Payment Installments: {payment_installments}
            """.strip()
            
            orders.append({
                'id': f"order_{order_id}",
                'content': description,
                'metadata': {
                    'type': 'order',
                    'order_id': order_id,
                    'customer_id': first_row['customer_id'],
                    'status': first_row['order_status'],
                    'purchase_date': first_row['order_purchase_timestamp'],
                    'payment_method': payment_method,  # Store as string instead of list
                    'total_payment_value': float(total_payment_value),
                    'max_payment_installments': int(payment_installments) if payment_installments else 1
                }
            })
        
        return orders
    
    def extract_review_data(self, sample_size: int = 30) -> List[Dict[str, Any]]:
        """Extract order review data for embedding."""
        query = """
        SELECT 
            r.review_id,
            r.order_id,
            r.review_score,
            r.review_comment_title,
            r.review_comment_message,
            r.review_creation_date
        FROM order_reviews r
        WHERE r.review_comment_message IS NOT NULL 
           OR r.review_comment_title IS NOT NULL
        LIMIT ?
        """
        
        df = pd.read_sql_query(query, self.connection, params=[sample_size])
        
        reviews = []
        for _, row in df.iterrows():
            title = row['review_comment_title'] or ''
            message = row['review_comment_message'] or ''
            
            description = f"""
            Customer Review:
            Review ID: {row['review_id']}
            Order: {row['order_id']}
            Rating: {row['review_score']}/5 stars
            Date: {row['review_creation_date']}
            Title: {title}
            Review: {message}
            """.strip()
            
            reviews.append({
                'id': f"review_{row['review_id']}",
                'content': description,
                'metadata': {
                    'type': 'review',
                    'review_id': row['review_id'],
                    'order_id': row['order_id'],
                    'score': row['review_score'],
                    'creation_date': row['review_creation_date']
                }
            })
        
        return reviews
    
    def extract_seller_data(self, sample_size: int = 30) -> List[Dict[str, Any]]:
        """Extract seller data for embedding."""
        query = """
        SELECT 
            seller_id,
            seller_zip_code_prefix,
            seller_city,
            seller_state
        FROM sellers
        LIMIT ?
        """
        
        df = pd.read_sql_query(query, self.connection, params=[sample_size])
        
        sellers = []
        for _, row in df.iterrows():
            description = f"""
            Seller Profile:
            Seller ID: {row['seller_id']}
            Location: {row['seller_city']}, {row['seller_state']}
            ZIP Code Prefix: {row['seller_zip_code_prefix']}
            Business Type: E-commerce marketplace seller in Brazil
            """.strip()
            
            sellers.append({
                'id': f"seller_{row['seller_id']}",
                'content': description,
                'metadata': {
                    'type': 'seller',
                    'seller_id': row['seller_id'],
                    'city': row['seller_city'],
                    'state': row['seller_state'],
                    'zip_prefix': row['seller_zip_code_prefix']
                }
            })
        
        return sellers
    
    def extract_all_data(self, sample_mode: bool = True) -> List[Dict[str, Any]]:
        """Extract all data from the database for embedding."""
        if sample_mode:
            print("Extracting sample data for testing...")
            print("Extracting product data (100 samples)...")
            all_data = self.extract_product_data(100)
            
            print("Extracting customer data (50 samples)...")
            all_data.extend(self.extract_customer_data(50))
            
            print("Extracting order data (50 samples)...")
            all_data.extend(self.extract_order_data(50))
            
            print("Extracting review data (30 samples)...")
            all_data.extend(self.extract_review_data(30))
            
            print("Extracting seller data (30 samples)...")
            all_data.extend(self.extract_seller_data(30))
        else:
            print("Extracting full dataset...")
            print("WARNING: This may take a long time with large datasets!")
            # For full data extraction, remove LIMIT from queries
            all_data = self.extract_product_data(999999)
            all_data.extend(self.extract_customer_data(999999))
            all_data.extend(self.extract_order_data(999999))
            all_data.extend(self.extract_review_data(999999))
            all_data.extend(self.extract_seller_data(999999))
        
        return all_data
    
    def close(self):
        """Close the database connection."""
        self.connection.close()
