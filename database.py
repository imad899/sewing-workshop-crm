"""
database.py - Database connection and table creation for Sewing Workshop CRM

This module handles:
- SQLite database connection
- Creating all necessary tables
- Database initialization
- Proper path handling for both development and bundled executable
"""

import sqlite3
import os
import sys
from datetime import datetime


# Database file name
DB_NAME = "sewing_workshop_crm.db"

# Application name (used for app data folder)
APP_NAME = "Sewing Workshop CRM"


def get_app_data_dir():
    """
    Get the appropriate application data directory based on the platform.
    This ensures the database is stored in a user-writable location.
    
    Returns:
        str: Path to the application data directory
    """
    if sys.platform == 'win32':
        # Windows: C:\Users\<user>\AppData\Roaming\Sewing Workshop CRM
        app_data = os.environ.get('APPDATA', os.path.expanduser('~'))
        return os.path.join(app_data, APP_NAME)
    elif sys.platform == 'darwin':
        # macOS: ~/Library/Application Support/Sewing Workshop CRM
        return os.path.expanduser(f'~/Library/Application Support/{APP_NAME}')
    else:
        # Linux: ~/.sewing_workshop_crm
        return os.path.expanduser(f'~/.{APP_NAME.lower().replace(" ", "_")}')


def get_db_path():
    """
    Get the full path to the database file.
    
    When running as a bundled executable (frozen), the database is stored
    in the user's application data directory to ensure write permissions.
    
    When running in development, the database is stored in the script directory.
    
    Returns:
        str: Full path to the database file
    """
    if getattr(sys, 'frozen', False):
        # Running as bundled executable (PyInstaller)
        db_dir = get_app_data_dir()
        # Create directory if it doesn't exist
        os.makedirs(db_dir, exist_ok=True)
        return os.path.join(db_dir, DB_NAME)
    else:
        # Running in development mode
        base_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base_dir, DB_NAME)


def get_resource_path(relative_path):
    """
    Get the absolute path to a resource file.
    Works for both development and PyInstaller bundled executable.
    
    Args:
        relative_path: Relative path to the resource
        
    Returns:
        str: Absolute path to the resource
    """
    if getattr(sys, 'frozen', False):
        # Running as bundled executable
        base_path = sys._MEIPASS
    else:
        # Running in development
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    return os.path.join(base_path, relative_path)


def get_connection():
    """
    Create and return a database connection.
    Enables foreign key support for SQLite.
    """
    conn = sqlite3.connect(get_db_path())
    # Enable foreign key constraints
    conn.execute("PRAGMA foreign_keys = ON")
    # Return rows as sqlite3.Row objects for easier access
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    """
    Create all database tables if they don't exist.
    
    Tables:
    - customers: Store customer information
    - measurements: Store body measurements for each customer
    - orders: Store clothing orders
    - payments: Store payment records for orders
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # =====================
    # CUSTOMERS TABLE
    # =====================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            phone TEXT UNIQUE,
            email TEXT,
            address TEXT,
            created_at DATE DEFAULT CURRENT_DATE
        )
    ''')
    
    # =====================
    # MEASUREMENTS TABLE
    # =====================
    # Each customer can have one set of measurements
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS measurements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER UNIQUE,
            chest REAL,
            waist REAL,
            hips REAL,
            shoulder REAL,
            sleeve_length REAL,
            inseam REAL,
            notes TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
        )
    ''')
    
    # =====================
    # ORDERS TABLE
    # =====================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            garment_type TEXT NOT NULL,
            fabric TEXT,
            color TEXT,
            order_date DATE DEFAULT CURRENT_DATE,
            delivery_date DATE,
            status TEXT DEFAULT 'Pending',
            total_price REAL DEFAULT 0,
            paid_amount REAL DEFAULT 0,
            notes TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
        )
    ''')
    
    # =====================
    # PAYMENTS TABLE
    # =====================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            payment_date DATE DEFAULT CURRENT_DATE,
            amount REAL NOT NULL,
            method TEXT DEFAULT 'Cash',
            FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
        )
    ''')
    
    # Commit changes and close connection
    conn.commit()
    conn.close()
    print(f"Database initialized: {get_db_path()}")


def initialize_database():
    """
    Initialize the database - create tables if they don't exist.
    Call this when the application starts.
    """
    create_tables()


# Run initialization if this file is executed directly
if __name__ == "__main__":
    initialize_database()
    print("Database setup complete!")
