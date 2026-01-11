#!/usr/bin/env python3
"""
sample_data.py - Populate the database with realistic sample data

This script adds 10 sample records to each table:
- 10 Customers
- 10 Measurements (one per customer)
- 10 Orders
- 10 Payments

Run this script to populate the database:
    python sample_data.py
"""

import sys
import os
from datetime import datetime, timedelta
import random

# Add the current directory to the path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import initialize_database, get_connection


def clear_existing_data():
    """Clear all existing data from the tables."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Delete in order to respect foreign key constraints
    cursor.execute("DELETE FROM payments")
    cursor.execute("DELETE FROM orders")
    cursor.execute("DELETE FROM measurements")
    cursor.execute("DELETE FROM customers")
    
    conn.commit()
    conn.close()
    print("✓ Cleared existing data")


def insert_customers():
    """Insert 10 sample customers."""
    customers = [
        ("Sarah Johnson", "555-101-2001", "sarah.johnson@email.com", "123 Oak Street, Springfield"),
        ("Michael Chen", "555-102-2002", "m.chen@email.com", "456 Maple Avenue, Riverside"),
        ("Emma Rodriguez", "555-103-2003", "emma.r@email.com", "789 Pine Road, Lakewood"),
        ("James Williams", "555-104-2004", "james.w@email.com", "321 Cedar Lane, Hillcrest"),
        ("Olivia Brown", "555-105-2005", "olivia.brown@email.com", "654 Birch Drive, Meadowbrook"),
        ("David Kim", "555-106-2006", "d.kim@email.com", "987 Elm Street, Oakville"),
        ("Sophia Martinez", "555-107-2007", "sophia.m@email.com", "147 Walnut Court, Fairview"),
        ("Robert Taylor", "555-108-2008", "r.taylor@email.com", "258 Ash Boulevard, Greendale"),
        ("Isabella Davis", "555-109-2009", "isabella.d@email.com", "369 Spruce Way, Sunnyvale"),
        ("William Anderson", "555-110-2010", "w.anderson@email.com", "741 Willow Lane, Brookside"),
    ]
    
    conn = get_connection()
    cursor = conn.cursor()
    
    # Calculate dates going back 30 days
    base_date = datetime.now()
    
    for i, (name, phone, email, address) in enumerate(customers):
        created_date = (base_date - timedelta(days=30 - i * 3)).strftime("%Y-%m-%d")
        cursor.execute("""
            INSERT INTO customers (full_name, phone, email, address, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (name, phone, email, address, created_date))
    
    conn.commit()
    conn.close()
    print("✓ Inserted 10 customers")


def get_customer_ids():
    """Get all customer IDs from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM customers ORDER BY id")
    ids = [row[0] for row in cursor.fetchall()]
    conn.close()
    return ids


def insert_measurements():
    """Insert measurements for each customer."""
    # Get actual customer IDs from database
    customer_ids = get_customer_ids()
    
    # Realistic body measurements (in cm)
    measurements_data = [
        # chest, waist, hips, shoulder, sleeve_length, inseam, notes
        (92.0, 74.0, 96.0, 42.0, 60.0, 78.0, "Prefers loose fit around waist"),
        (102.0, 88.0, 100.0, 46.0, 64.0, 82.0, "Athletic build, broad shoulders"),
        (88.0, 68.0, 94.0, 40.0, 58.0, 76.0, "Petite frame, shorter arms"),
        (108.0, 96.0, 104.0, 48.0, 66.0, 84.0, "Tall build, long torso"),
        (90.0, 70.0, 98.0, 41.0, 59.0, 77.0, "Standard fit preferred"),
        (98.0, 82.0, 96.0, 44.0, 62.0, 80.0, "Slim fit style"),
        (86.0, 66.0, 92.0, 39.0, 57.0, 74.0, "Curvy figure, accentuate waist"),
        (106.0, 94.0, 102.0, 47.0, 65.0, 83.0, "Relaxed fit for comfort"),
        (84.0, 64.0, 90.0, 38.0, 56.0, 72.0, "Delicate measurements, slim build"),
        (104.0, 90.0, 98.0, 45.0, 63.0, 81.0, "Muscular build, fitted style"),
    ]
    
    conn = get_connection()
    cursor = conn.cursor()
    
    for i, (chest, waist, hips, shoulder, sleeve, inseam, notes) in enumerate(measurements_data):
        if i < len(customer_ids):
            customer_id = customer_ids[i]
            cursor.execute("""
                INSERT INTO measurements 
                (customer_id, chest, waist, hips, shoulder, sleeve_length, inseam, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (customer_id, chest, waist, hips, shoulder, sleeve, inseam, notes))
    
    conn.commit()
    conn.close()
    print("✓ Inserted 10 measurements")


def insert_orders():
    """Insert 10 sample orders."""
    # Get actual customer IDs from database
    customer_ids = get_customer_ids()
    
    # Realistic orders with various statuses
    orders_data = [
        # customer_index, garment_type, fabric, color, days_ago_ordered, days_until_delivery, status, price, notes
        (0, "Wedding Dress", "Silk", "Ivory White", 25, 5, "In Progress", 850.00, "Custom embroidery on bodice, pearl buttons"),
        (1, "Business Suit", "Wool Blend", "Navy Blue", 20, -5, "Delivered", 620.00, "Two-piece suit with vest"),
        (2, "Evening Gown", "Satin", "Burgundy", 15, 10, "In Progress", 480.00, "Floor length, off-shoulder design"),
        (3, "Formal Shirt", "Cotton", "White", 30, -15, "Delivered", 120.00, "French cuffs, mother of pearl buttons"),
        (4, "Cocktail Dress", "Chiffon", "Black", 10, 7, "Pending", 350.00, "Knee length, lace overlay"),
        (5, "Traditional Suit", "Linen", "Beige", 18, 3, "In Progress", 550.00, "Summer wedding attire"),
        (6, "Blouse", "Silk", "Coral Pink", 8, 14, "Pending", 180.00, "Ruffled collar, 3/4 sleeves"),
        (7, "Trousers", "Wool", "Charcoal Gray", 22, -8, "Completed", 195.00, "Pleated front, cuffed hem"),
        (8, "Prom Dress", "Tulle", "Lavender", 5, 20, "Pending", 420.00, "Ball gown style with sequins"),
        (9, "Sports Jacket", "Tweed", "Brown", 12, 0, "In Progress", 380.00, "Elbow patches, classic cut"),
    ]
    
    conn = get_connection()
    cursor = conn.cursor()
    
    base_date = datetime.now()
    
    for cust_idx, garment, fabric, color, days_ago, days_delivery, status, price, notes in orders_data:
        if cust_idx < len(customer_ids):
            customer_id = customer_ids[cust_idx]
            order_date = (base_date - timedelta(days=days_ago)).strftime("%Y-%m-%d")
            delivery_date = (base_date + timedelta(days=days_delivery)).strftime("%Y-%m-%d")
            
            # Calculate paid amount based on status
            if status == "Delivered":
                paid = price  # Fully paid
            elif status == "Completed":
                paid = price * 0.75  # 75% paid
            elif status == "In Progress":
                paid = price * 0.5  # 50% deposit
            else:  # Pending
                paid = price * 0.3  # 30% deposit
            
            cursor.execute("""
                INSERT INTO orders 
                (customer_id, garment_type, fabric, color, order_date, delivery_date, 
                 status, total_price, paid_amount, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (customer_id, garment, fabric, color, order_date, delivery_date, 
                  status, price, paid, notes))
    
    conn.commit()
    conn.close()
    print("✓ Inserted 10 orders")


def get_order_ids():
    """Get all order IDs from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM orders ORDER BY id")
    ids = [row[0] for row in cursor.fetchall()]
    conn.close()
    return ids


def insert_payments():
    """Insert payment records for the orders."""
    # Get actual order IDs from database
    order_ids = get_order_ids()
    
    # Payment records matching the orders above (by index)
    payments_data = [
        # order_index, payments list [(days_ago, amount, method), ...]
        (0, [(25, 255.00, "Card"), (15, 170.00, "Card")]),  # Wedding Dress - 50% paid
        (1, [(20, 310.00, "Cash"), (10, 310.00, "Transfer")]),  # Business Suit - fully paid
        (2, [(15, 240.00, "Card")]),  # Evening Gown - 50% deposit
        (3, [(30, 60.00, "Cash"), (20, 60.00, "Cash")]),  # Formal Shirt - fully paid
        (4, [(10, 105.00, "Card")]),  # Cocktail Dress - 30% deposit
        (5, [(18, 275.00, "Transfer")]),  # Traditional Suit - 50% deposit
        (6, [(8, 54.00, "Cash")]),  # Blouse - 30% deposit
        (7, [(22, 97.50, "Card"), (12, 48.75, "Cash")]),  # Trousers - 75% paid
        (8, [(5, 126.00, "Transfer")]),  # Prom Dress - 30% deposit
        (9, [(12, 190.00, "Card")]),  # Sports Jacket - 50% deposit
    ]
    
    conn = get_connection()
    cursor = conn.cursor()
    
    base_date = datetime.now()
    total_payments = 0
    
    for order_idx, payment_list in payments_data:
        if order_idx < len(order_ids):
            order_id = order_ids[order_idx]
            for days_ago, amount, method in payment_list:
                payment_date = (base_date - timedelta(days=days_ago)).strftime("%Y-%m-%d")
                cursor.execute("""
                    INSERT INTO payments (order_id, payment_date, amount, method)
                    VALUES (?, ?, ?, ?)
                """, (order_id, payment_date, amount, method))
                total_payments += 1
    
    conn.commit()
    conn.close()
    
    print(f"✓ Inserted {total_payments} payments")


def display_summary():
    """Display a summary of the inserted data."""
    conn = get_connection()
    cursor = conn.cursor()
    
    print("\n" + "=" * 50)
    print("DATABASE SUMMARY")
    print("=" * 50)
    
    # Customers
    cursor.execute("SELECT COUNT(*) FROM customers")
    print(f"Customers: {cursor.fetchone()[0]}")
    
    # Measurements
    cursor.execute("SELECT COUNT(*) FROM measurements")
    print(f"Measurements: {cursor.fetchone()[0]}")
    
    # Orders by status
    cursor.execute("""
        SELECT status, COUNT(*), SUM(total_price), SUM(paid_amount)
        FROM orders
        GROUP BY status
    """)
    print("\nOrders by Status:")
    for status, count, total, paid in cursor.fetchall():
        print(f"  {status}: {count} orders, ${total:.2f} total, ${paid:.2f} paid")
    
    # Total revenue
    cursor.execute("SELECT SUM(paid_amount) FROM orders")
    total_paid = cursor.fetchone()[0] or 0
    print(f"\nTotal Revenue Collected: ${total_paid:.2f}")
    
    # Payments by method
    cursor.execute("""
        SELECT method, COUNT(*), SUM(amount)
        FROM payments
        GROUP BY method
    """)
    print("\nPayments by Method:")
    for method, count, total in cursor.fetchall():
        print(f"  {method}: {count} payments, ${total:.2f}")
    
    conn.close()
    print("\n" + "=" * 50)


def main():
    """Main function to populate the database."""
    print("=" * 50)
    print("SEWING WORKSHOP CRM - Sample Data Generator")
    print("=" * 50)
    print()
    
    # Initialize database (creates tables if needed)
    print("Initializing database...")
    initialize_database()
    
    # Clear existing data
    print("\nClearing existing data...")
    clear_existing_data()
    
    # Insert sample data
    print("\nInserting sample data...")
    insert_customers()
    insert_measurements()
    insert_orders()
    insert_payments()
    
    # Display summary
    display_summary()
    
    print("\n✅ Sample data has been successfully added!")
    print("Run 'python main.py' to start the application.")


if __name__ == "__main__":
    main()
