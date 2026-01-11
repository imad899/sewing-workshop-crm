"""
models.py - Database operations (CRUD) for Sewing Workshop CRM

This module contains all database operations organized by entity:
- CustomerModel: CRUD operations for customers
- MeasurementModel: CRUD operations for measurements
- OrderModel: CRUD operations for orders
- PaymentModel: CRUD operations for payments
- DashboardModel: Statistics for the dashboard
"""

from database import get_connection
from datetime import datetime


# =====================================================
# CUSTOMER MODEL
# =====================================================
class CustomerModel:
    """Handle all customer-related database operations."""
    
    @staticmethod
    def create(full_name, phone=None, email=None, address=None):
        """
        Create a new customer.
        
        Args:
            full_name: Customer's full name (required)
            phone: Phone number (optional, must be unique if provided)
            email: Email address (optional)
            address: Physical address (optional)
            
        Returns:
            The ID of the newly created customer, or None if failed
        """
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO customers (full_name, phone, email, address, created_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (full_name, phone, email, address, datetime.now().date()))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error creating customer: {e}")
            return None
        finally:
            conn.close()
    
    @staticmethod
    def get_all():
        """Get all customers ordered by name."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM customers ORDER BY full_name')
        rows = cursor.fetchall()
        conn.close()
        return rows
    
    @staticmethod
    def get_by_id(customer_id):
        """Get a single customer by ID."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM customers WHERE id = ?', (customer_id,))
        row = cursor.fetchone()
        conn.close()
        return row
    
    @staticmethod
    def search(query):
        """
        Search customers by name or phone.
        
        Args:
            query: Search string to match against name or phone
            
        Returns:
            List of matching customers
        """
        conn = get_connection()
        cursor = conn.cursor()
        search_pattern = f'%{query}%'
        cursor.execute('''
            SELECT * FROM customers 
            WHERE full_name LIKE ? OR phone LIKE ?
            ORDER BY full_name
        ''', (search_pattern, search_pattern))
        rows = cursor.fetchall()
        conn.close()
        return rows
    
    @staticmethod
    def update(customer_id, full_name, phone=None, email=None, address=None):
        """Update an existing customer."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                UPDATE customers 
                SET full_name = ?, phone = ?, email = ?, address = ?
                WHERE id = ?
            ''', (full_name, phone, email, address, customer_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating customer: {e}")
            return False
        finally:
            conn.close()
    
    @staticmethod
    def delete(customer_id):
        """Delete a customer by ID (cascades to measurements and orders)."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('DELETE FROM customers WHERE id = ?', (customer_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error deleting customer: {e}")
            return False
        finally:
            conn.close()
    
    @staticmethod
    def count():
        """Get total number of customers."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM customers')
        count = cursor.fetchone()[0]
        conn.close()
        return count


# =====================================================
# MEASUREMENT MODEL
# =====================================================
class MeasurementModel:
    """Handle all measurement-related database operations."""
    
    @staticmethod
    def create_or_update(customer_id, chest=None, waist=None, hips=None,
                         shoulder=None, sleeve_length=None, inseam=None, notes=None):
        """
        Create or update measurements for a customer.
        Each customer has only one set of measurements.
        
        Args:
            customer_id: The customer's ID
            chest, waist, hips, shoulder, sleeve_length, inseam: Body measurements
            notes: Additional notes
            
        Returns:
            True if successful, False otherwise
        """
        conn = get_connection()
        cursor = conn.cursor()
        try:
            # Check if measurements exist for this customer
            cursor.execute('SELECT id FROM measurements WHERE customer_id = ?', (customer_id,))
            existing = cursor.fetchone()
            
            if existing:
                # Update existing measurements
                cursor.execute('''
                    UPDATE measurements 
                    SET chest = ?, waist = ?, hips = ?, shoulder = ?, 
                        sleeve_length = ?, inseam = ?, notes = ?
                    WHERE customer_id = ?
                ''', (chest, waist, hips, shoulder, sleeve_length, inseam, notes, customer_id))
            else:
                # Create new measurements
                cursor.execute('''
                    INSERT INTO measurements 
                    (customer_id, chest, waist, hips, shoulder, sleeve_length, inseam, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (customer_id, chest, waist, hips, shoulder, sleeve_length, inseam, notes))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Error saving measurements: {e}")
            return False
        finally:
            conn.close()
    
    @staticmethod
    def get_by_customer(customer_id):
        """Get measurements for a specific customer."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM measurements WHERE customer_id = ?', (customer_id,))
        row = cursor.fetchone()
        conn.close()
        return row
    
    @staticmethod
    def delete(measurement_id):
        """Delete measurements by ID."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('DELETE FROM measurements WHERE id = ?', (measurement_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error deleting measurements: {e}")
            return False
        finally:
            conn.close()


# =====================================================
# ORDER MODEL
# =====================================================
class OrderModel:
    """Handle all order-related database operations."""
    
    # Order status options
    STATUSES = ['Pending', 'In Progress', 'Completed', 'Delivered']
    
    # Common garment types
    GARMENT_TYPES = ['Shirt', 'Dress', 'Pants', 'Suit', 'Skirt', 'Jacket', 
                     'Coat', 'Blouse', 'Vest', 'Other']
    
    @staticmethod
    def create(customer_id, garment_type, fabric=None, color=None,
               delivery_date=None, total_price=0, notes=None):
        """
        Create a new order.
        
        Args:
            customer_id: The customer's ID (required)
            garment_type: Type of garment (required)
            fabric: Fabric type/name
            color: Color of the garment
            delivery_date: Expected delivery date
            total_price: Total price for the order
            notes: Additional notes
            
        Returns:
            The ID of the newly created order, or None if failed
        """
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO orders 
                (customer_id, garment_type, fabric, color, order_date, 
                 delivery_date, status, total_price, paid_amount, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (customer_id, garment_type, fabric, color, 
                  datetime.now().date(), delivery_date, 'Pending', 
                  total_price, 0, notes))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error creating order: {e}")
            return None
        finally:
            conn.close()
    
    @staticmethod
    def get_all():
        """Get all orders with customer names, ordered by date (newest first)."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT o.*, c.full_name as customer_name
            FROM orders o
            JOIN customers c ON o.customer_id = c.id
            ORDER BY o.order_date DESC
        ''')
        rows = cursor.fetchall()
        conn.close()
        return rows
    
    @staticmethod
    def get_by_id(order_id):
        """Get a single order by ID with customer name."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT o.*, c.full_name as customer_name
            FROM orders o
            JOIN customers c ON o.customer_id = c.id
            WHERE o.id = ?
        ''', (order_id,))
        row = cursor.fetchone()
        conn.close()
        return row
    
    @staticmethod
    def get_by_customer(customer_id):
        """Get all orders for a specific customer."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM orders 
            WHERE customer_id = ?
            ORDER BY order_date DESC
        ''', (customer_id,))
        rows = cursor.fetchall()
        conn.close()
        return rows
    
    @staticmethod
    def filter_by_status(status):
        """Get orders filtered by status."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT o.*, c.full_name as customer_name
            FROM orders o
            JOIN customers c ON o.customer_id = c.id
            WHERE o.status = ?
            ORDER BY o.order_date DESC
        ''', (status,))
        rows = cursor.fetchall()
        conn.close()
        return rows
    
    @staticmethod
    def update(order_id, garment_type, fabric=None, color=None,
               delivery_date=None, status='Pending', total_price=0, notes=None):
        """Update an existing order."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                UPDATE orders 
                SET garment_type = ?, fabric = ?, color = ?, delivery_date = ?,
                    status = ?, total_price = ?, notes = ?
                WHERE id = ?
            ''', (garment_type, fabric, color, delivery_date, status, 
                  total_price, notes, order_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating order: {e}")
            return False
        finally:
            conn.close()
    
    @staticmethod
    def update_paid_amount(order_id):
        """
        Update the paid_amount field based on total payments.
        Called after adding/removing payments.
        """
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                UPDATE orders 
                SET paid_amount = (
                    SELECT COALESCE(SUM(amount), 0) 
                    FROM payments 
                    WHERE order_id = ?
                )
                WHERE id = ?
            ''', (order_id, order_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating paid amount: {e}")
            return False
        finally:
            conn.close()
    
    @staticmethod
    def delete(order_id):
        """Delete an order by ID (cascades to payments)."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('DELETE FROM orders WHERE id = ?', (order_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error deleting order: {e}")
            return False
        finally:
            conn.close()
    
    @staticmethod
    def count_by_status(status=None):
        """Count orders, optionally filtered by status."""
        conn = get_connection()
        cursor = conn.cursor()
        if status:
            cursor.execute('SELECT COUNT(*) FROM orders WHERE status = ?', (status,))
        else:
            cursor.execute('SELECT COUNT(*) FROM orders')
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    @staticmethod
    def get_active_count():
        """Count orders that are Pending or In Progress."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT COUNT(*) FROM orders 
            WHERE status IN ('Pending', 'In Progress')
        ''')
        count = cursor.fetchone()[0]
        conn.close()
        return count


# =====================================================
# PAYMENT MODEL
# =====================================================
class PaymentModel:
    """Handle all payment-related database operations."""
    
    # Payment methods
    METHODS = ['Cash', 'Card', 'Transfer', 'Check']
    
    @staticmethod
    def create(order_id, amount, method='Cash', payment_date=None):
        """
        Create a new payment for an order.
        
        Args:
            order_id: The order's ID (required)
            amount: Payment amount (required)
            method: Payment method (Cash, Card, Transfer, Check)
            payment_date: Date of payment (defaults to today)
            
        Returns:
            The ID of the newly created payment, or None if failed
        """
        conn = get_connection()
        cursor = conn.cursor()
        try:
            if payment_date is None:
                payment_date = datetime.now().date()
            
            cursor.execute('''
                INSERT INTO payments (order_id, payment_date, amount, method)
                VALUES (?, ?, ?, ?)
            ''', (order_id, payment_date, amount, method))
            conn.commit()
            payment_id = cursor.lastrowid
            conn.close()
            
            # Update the paid_amount in the orders table
            OrderModel.update_paid_amount(order_id)
            
            return payment_id
        except Exception as e:
            print(f"Error creating payment: {e}")
            conn.close()
            return None
    
    @staticmethod
    def get_by_order(order_id):
        """Get all payments for a specific order."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM payments 
            WHERE order_id = ?
            ORDER BY payment_date DESC
        ''', (order_id,))
        rows = cursor.fetchall()
        conn.close()
        return rows
    
    @staticmethod
    def delete(payment_id, order_id):
        """Delete a payment and update the order's paid amount."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('DELETE FROM payments WHERE id = ?', (payment_id,))
            conn.commit()
            conn.close()
            
            # Update the paid_amount in the orders table
            OrderModel.update_paid_amount(order_id)
            return True
        except Exception as e:
            print(f"Error deleting payment: {e}")
            conn.close()
            return False
    
    @staticmethod
    def get_total_revenue():
        """Get total of all payments (revenue)."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT COALESCE(SUM(amount), 0) FROM payments')
        total = cursor.fetchone()[0]
        conn.close()
        return total


# =====================================================
# DASHBOARD MODEL
# =====================================================
class DashboardModel:
    """Provide statistics for the dashboard."""
    
    @staticmethod
    def get_stats():
        """
        Get all dashboard statistics.
        
        Returns:
            Dictionary with:
            - total_customers: Total number of customers
            - active_orders: Orders that are Pending or In Progress
            - completed_orders: Orders that are Completed or Delivered
            - total_revenue: Sum of all payments
        """
        return {
            'total_customers': CustomerModel.count(),
            'active_orders': OrderModel.get_active_count(),
            'completed_orders': (OrderModel.count_by_status('Completed') + 
                               OrderModel.count_by_status('Delivered')),
            'total_revenue': PaymentModel.get_total_revenue()
        }
