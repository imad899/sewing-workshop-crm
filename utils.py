"""
utils.py - Utility functions for Sewing Workshop CRM

This module contains helper functions used throughout the application:
- Input validation
- Date formatting
- Currency formatting
- Common UI helpers
"""

from datetime import datetime, date
from PyQt5.QtWidgets import QMessageBox


# =====================================================
# VALIDATION FUNCTIONS
# =====================================================

def is_valid_phone(phone):
    """
    Validate phone number format.
    Accepts digits, spaces, dashes, parentheses, and plus sign.
    
    Args:
        phone: Phone number string
        
    Returns:
        True if valid or empty, False otherwise
    """
    if not phone:
        return True  # Phone is optional
    
    # Remove common formatting characters
    cleaned = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '').replace('+', '')
    
    # Check if remaining characters are all digits
    return cleaned.isdigit() and len(cleaned) >= 7


def is_valid_email(email):
    """
    Basic email validation.
    
    Args:
        email: Email string
        
    Returns:
        True if valid or empty, False otherwise
    """
    if not email:
        return True  # Email is optional
    
    # Basic check for @ and at least one dot after @
    return '@' in email and '.' in email.split('@')[-1]


def is_positive_number(value):
    """
    Check if a value is a positive number.
    
    Args:
        value: String or number to check
        
    Returns:
        True if positive number, False otherwise
    """
    try:
        return float(value) >= 0
    except (ValueError, TypeError):
        return False


def validate_required_field(value, field_name):
    """
    Validate that a required field is not empty.
    
    Args:
        value: The field value
        field_name: Name of the field (for error message)
        
    Returns:
        Tuple (is_valid, error_message)
    """
    if not value or (isinstance(value, str) and not value.strip()):
        return False, f"{field_name} is required"
    return True, ""


# =====================================================
# FORMATTING FUNCTIONS
# =====================================================

def format_currency(amount, currency_symbol="$"):
    """
    Format a number as currency.
    
    Args:
        amount: Number to format
        currency_symbol: Currency symbol (default: $)
        
    Returns:
        Formatted string like "$1,234.56"
    """
    try:
        return f"{currency_symbol}{float(amount):,.2f}"
    except (ValueError, TypeError):
        return f"{currency_symbol}0.00"


def format_date(date_value, output_format="%Y-%m-%d"):
    """
    Format a date for display.
    
    Args:
        date_value: Date string or date object
        output_format: Desired output format
        
    Returns:
        Formatted date string or empty string if invalid
    """
    if not date_value:
        return ""
    
    if isinstance(date_value, str):
        try:
            # Try to parse common date formats
            for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"]:
                try:
                    date_value = datetime.strptime(date_value, fmt).date()
                    break
                except ValueError:
                    continue
        except:
            return date_value
    
    if isinstance(date_value, (date, datetime)):
        return date_value.strftime(output_format)
    
    return str(date_value)


def parse_date(date_string):
    """
    Parse a date string to a date object.
    
    Args:
        date_string: Date in YYYY-MM-DD format
        
    Returns:
        date object or None if invalid
    """
    if not date_string:
        return None
    
    try:
        return datetime.strptime(date_string, "%Y-%m-%d").date()
    except ValueError:
        return None


def format_measurement(value, unit="cm"):
    """
    Format a measurement value with unit.
    
    Args:
        value: Measurement value
        unit: Unit of measurement (default: cm)
        
    Returns:
        Formatted string like "50.5 cm" or "-" if no value
    """
    if value is None:
        return "-"
    try:
        return f"{float(value):.1f} {unit}"
    except (ValueError, TypeError):
        return "-"


# =====================================================
# UI HELPER FUNCTIONS
# =====================================================

def show_error(parent, title, message):
    """Show an error message dialog."""
    QMessageBox.critical(parent, title, message)


def show_warning(parent, title, message):
    """Show a warning message dialog."""
    QMessageBox.warning(parent, title, message)


def show_info(parent, title, message):
    """Show an information message dialog."""
    QMessageBox.information(parent, title, message)


def show_confirmation(parent, title, message):
    """
    Show a confirmation dialog.
    
    Returns:
        True if user clicked Yes, False otherwise
    """
    reply = QMessageBox.question(
        parent, title, message,
        QMessageBox.Yes | QMessageBox.No,
        QMessageBox.No
    )
    return reply == QMessageBox.Yes


def safe_float(value, default=0.0):
    """
    Safely convert a value to float.
    
    Args:
        value: Value to convert
        default: Default value if conversion fails
        
    Returns:
        Float value or default
    """
    try:
        return float(value) if value else default
    except (ValueError, TypeError):
        return default


def safe_int(value, default=0):
    """
    Safely convert a value to integer.
    
    Args:
        value: Value to convert
        default: Default value if conversion fails
        
    Returns:
        Integer value or default
    """
    try:
        return int(value) if value else default
    except (ValueError, TypeError):
        return default


# =====================================================
# STRING HELPERS
# =====================================================

def truncate_text(text, max_length=50):
    """
    Truncate text to a maximum length with ellipsis.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        
    Returns:
        Truncated text with "..." if needed
    """
    if not text:
        return ""
    text = str(text)
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def get_status_color(status):
    """
    Get a color for an order status.
    
    Args:
        status: Order status string
        
    Returns:
        Color string for use in stylesheets
    """
    colors = {
        'Pending': '#FFA500',      # Orange
        'In Progress': '#2196F3',   # Blue
        'Completed': '#4CAF50',     # Green
        'Delivered': '#9C27B0'      # Purple
    }
    return colors.get(status, '#757575')  # Grey default
