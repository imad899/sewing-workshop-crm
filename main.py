#!/usr/bin/env python3
"""
main.py - Entry point for Sewing Workshop CRM Application

This is the main entry point for the Sewing Workshop CRM application.
Run this file to start the application:
    python main.py

The application provides:
- Customer Management
- Body Measurements Tracking
- Order Management
- Payment Tracking
- Business Dashboard with Statistics
"""

import sys
import os

# Add the current directory to the path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QSplashScreen, QMessageBox
from PyQt5.QtGui import QPixmap, QFont
from PyQt5.QtCore import Qt, QTimer

# Import database initialization
from database import initialize_database

# Import main window
from ui_main import MainWindow


def setup_application():
    """
    Set up the application with styling and configuration.
    
    Returns:
        QApplication instance
    """
    app = QApplication(sys.argv)
    
    # Set application metadata
    app.setApplicationName("Sewing Workshop CRM")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Sewing Workshop")
    
    # Set global font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Set global stylesheet
    app.setStyleSheet("""
        QMainWindow {
            background-color: #f5f5f5;
        }
        QWidget {
            font-family: 'Segoe UI', Arial, sans-serif;
        }
        QTableWidget {
            background-color: white;
            gridline-color: #e0e0e0;
            selection-background-color: #2196F3;
            selection-color: white;
        }
        QTableWidget::item {
            padding: 5px;
        }
        QHeaderView::section {
            background-color: #f0f0f0;
            padding: 8px;
            border: none;
            border-bottom: 2px solid #2196F3;
            font-weight: bold;
        }
        QPushButton {
            padding: 6px 12px;
            border-radius: 4px;
            border: 1px solid #ccc;
            background-color: #f8f8f8;
        }
        QPushButton:hover {
            background-color: #e8e8e8;
        }
        QPushButton:pressed {
            background-color: #d8d8d8;
        }
        QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit {
            padding: 6px;
            border: 1px solid #ccc;
            border-radius: 4px;
            background-color: white;
        }
        QLineEdit:focus, QTextEdit:focus, QComboBox:focus, 
        QSpinBox:focus, QDoubleSpinBox:focus, QDateEdit:focus {
            border-color: #2196F3;
        }
        QGroupBox {
            font-weight: bold;
            border: 1px solid #ddd;
            border-radius: 6px;
            margin-top: 12px;
            padding-top: 10px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px;
        }
        QTabWidget::pane {
            border: 1px solid #ddd;
            background: white;
        }
        QMessageBox {
            background-color: white;
        }
    """)
    
    return app


def main():
    """
    Main function to run the application.
    """
    # Create the application
    app = setup_application()
    
    try:
        # Initialize the database
        print("Initializing database...")
        initialize_database()
        print("Database initialized successfully!")
        
        # Create and show the main window
        print("Starting Sewing Workshop CRM...")
        window = MainWindow()
        window.show()
        
        # Run the application event loop
        sys.exit(app.exec_())
        
    except Exception as e:
        # Show error message if something goes wrong
        QMessageBox.critical(
            None,
            "Error",
            f"An error occurred while starting the application:\n\n{str(e)}\n\n"
            "Please check that all required files are present and try again."
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
