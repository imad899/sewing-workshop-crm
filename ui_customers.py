"""
ui_customers.py - Customer Management UI for Sewing Workshop CRM

This module provides:
- CustomerWidget: Main widget for managing customers
- CustomerDialog: Dialog for adding/editing customers
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog,
    QFormLayout, QLabel, QTextEdit, QMessageBox, QGroupBox
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

from models import CustomerModel, MeasurementModel
from utils import (
    show_error, show_confirmation, show_info,
    is_valid_phone, is_valid_email, validate_required_field,
    format_date
)


class CustomerDialog(QDialog):
    """Dialog for adding or editing a customer."""
    
    def __init__(self, parent=None, customer=None):
        """
        Initialize the customer dialog.
        
        Args:
            parent: Parent widget
            customer: Existing customer data for editing (None for new customer)
        """
        super().__init__(parent)
        self.customer = customer
        self.customer_id = None
        
        if customer:
            self.setWindowTitle("Edit Customer")
            self.customer_id = customer['id']
        else:
            self.setWindowTitle("Add New Customer")
        
        self.setMinimumWidth(400)
        self.setup_ui()
        
        # Load existing data if editing
        if customer:
            self.load_customer_data()
    
    def setup_ui(self):
        """Set up the dialog UI."""
        layout = QVBoxLayout(self)
        
        # Form layout for customer fields
        form_layout = QFormLayout()
        
        # Full Name (required)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter full name")
        form_layout.addRow("Full Name *:", self.name_input)
        
        # Phone
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Enter phone number")
        form_layout.addRow("Phone:", self.phone_input)
        
        # Email
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Enter email address")
        form_layout.addRow("Email:", self.email_input)
        
        # Address
        self.address_input = QTextEdit()
        self.address_input.setPlaceholderText("Enter address")
        self.address_input.setMaximumHeight(80)
        form_layout.addRow("Address:", self.address_input)
        
        layout.addLayout(form_layout)
        
        # Required field note
        note_label = QLabel("* Required field")
        note_label.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(note_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.save_btn = QPushButton("Save")
        self.save_btn.clicked.connect(self.save_customer)
        self.save_btn.setDefault(True)
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def load_customer_data(self):
        """Load existing customer data into the form."""
        if self.customer:
            self.name_input.setText(self.customer['full_name'] or '')
            self.phone_input.setText(self.customer['phone'] or '')
            self.email_input.setText(self.customer['email'] or '')
            self.address_input.setPlainText(self.customer['address'] or '')
    
    def validate_input(self):
        """
        Validate all input fields.
        
        Returns:
            Tuple (is_valid, error_message)
        """
        # Check required field
        name = self.name_input.text().strip()
        is_valid, error = validate_required_field(name, "Full Name")
        if not is_valid:
            return False, error
        
        # Validate phone if provided
        phone = self.phone_input.text().strip()
        if phone and not is_valid_phone(phone):
            return False, "Please enter a valid phone number"
        
        # Validate email if provided
        email = self.email_input.text().strip()
        if email and not is_valid_email(email):
            return False, "Please enter a valid email address"
        
        return True, ""
    
    def save_customer(self):
        """Save the customer data."""
        # Validate input
        is_valid, error = self.validate_input()
        if not is_valid:
            show_error(self, "Validation Error", error)
            return
        
        # Get form data
        full_name = self.name_input.text().strip()
        phone = self.phone_input.text().strip() or None
        email = self.email_input.text().strip() or None
        address = self.address_input.toPlainText().strip() or None
        
        try:
            if self.customer_id:
                # Update existing customer
                success = CustomerModel.update(
                    self.customer_id, full_name, phone, email, address
                )
                if success:
                    self.accept()
                else:
                    show_error(self, "Error", "Failed to update customer. Phone number might already exist.")
            else:
                # Create new customer
                customer_id = CustomerModel.create(full_name, phone, email, address)
                if customer_id:
                    self.customer_id = customer_id
                    self.accept()
                else:
                    show_error(self, "Error", "Failed to create customer. Phone number might already exist.")
        except Exception as e:
            show_error(self, "Error", f"An error occurred: {str(e)}")


class CustomerWidget(QWidget):
    """Main widget for customer management."""
    
    # Signal emitted when a customer is selected (for other widgets to use)
    customer_selected = pyqtSignal(int, str)  # customer_id, customer_name
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.load_customers()
    
    def setup_ui(self):
        """Set up the customer management UI."""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("Customer Management")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        layout.addWidget(title)
        
        # Search and action buttons
        top_layout = QHBoxLayout()
        
        # Search box
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by name or phone...")
        self.search_input.textChanged.connect(self.search_customers)
        top_layout.addWidget(self.search_input, stretch=2)
        
        # Add customer button
        self.add_btn = QPushButton("+ Add Customer")
        self.add_btn.clicked.connect(self.add_customer)
        self.add_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px;")
        top_layout.addWidget(self.add_btn)
        
        layout.addLayout(top_layout)
        
        # Customer table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Full Name", "Phone", "Email", "Created"])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.setAlternatingRowColors(True)
        self.table.doubleClicked.connect(self.edit_customer)
        
        layout.addWidget(self.table)
        
        # Action buttons
        button_layout = QHBoxLayout()
        
        self.edit_btn = QPushButton("Edit")
        self.edit_btn.clicked.connect(self.edit_customer)
        
        self.delete_btn = QPushButton("Delete")
        self.delete_btn.clicked.connect(self.delete_customer)
        self.delete_btn.setStyleSheet("background-color: #f44336; color: white;")
        
        self.measurements_btn = QPushButton("Measurements")
        self.measurements_btn.clicked.connect(self.show_measurements)
        
        self.view_orders_btn = QPushButton("View Orders")
        self.view_orders_btn.clicked.connect(self.view_customer_orders)
        
        button_layout.addWidget(self.edit_btn)
        button_layout.addWidget(self.measurements_btn)
        button_layout.addWidget(self.view_orders_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.delete_btn)
        
        layout.addLayout(button_layout)
    
    def load_customers(self, customers=None):
        """Load customers into the table."""
        if customers is None:
            customers = CustomerModel.get_all()
        
        self.table.setRowCount(0)
        
        for row_num, customer in enumerate(customers):
            self.table.insertRow(row_num)
            
            # ID
            id_item = QTableWidgetItem(str(customer['id']))
            id_item.setData(Qt.UserRole, customer['id'])  # Store ID for later use
            self.table.setItem(row_num, 0, id_item)
            
            # Full Name
            self.table.setItem(row_num, 1, QTableWidgetItem(customer['full_name'] or ''))
            
            # Phone
            self.table.setItem(row_num, 2, QTableWidgetItem(customer['phone'] or ''))
            
            # Email
            self.table.setItem(row_num, 3, QTableWidgetItem(customer['email'] or ''))
            
            # Created Date
            self.table.setItem(row_num, 4, QTableWidgetItem(format_date(customer['created_at'])))
    
    def search_customers(self):
        """Search customers based on search input."""
        query = self.search_input.text().strip()
        if query:
            customers = CustomerModel.search(query)
        else:
            customers = CustomerModel.get_all()
        self.load_customers(customers)
    
    def get_selected_customer_id(self):
        """Get the ID of the currently selected customer."""
        selected_rows = self.table.selectedItems()
        if not selected_rows:
            return None
        
        row = self.table.currentRow()
        id_item = self.table.item(row, 0)
        return id_item.data(Qt.UserRole) if id_item else None
    
    def get_selected_customer_name(self):
        """Get the name of the currently selected customer."""
        selected_rows = self.table.selectedItems()
        if not selected_rows:
            return None
        
        row = self.table.currentRow()
        name_item = self.table.item(row, 1)
        return name_item.text() if name_item else None
    
    def add_customer(self):
        """Open dialog to add a new customer."""
        dialog = CustomerDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_customers()
            show_info(self, "Success", "Customer added successfully!")
    
    def edit_customer(self):
        """Open dialog to edit the selected customer."""
        customer_id = self.get_selected_customer_id()
        if not customer_id:
            show_error(self, "Error", "Please select a customer to edit.")
            return
        
        customer = CustomerModel.get_by_id(customer_id)
        if customer:
            dialog = CustomerDialog(self, customer)
            if dialog.exec_() == QDialog.Accepted:
                self.load_customers()
                show_info(self, "Success", "Customer updated successfully!")
    
    def delete_customer(self):
        """Delete the selected customer."""
        customer_id = self.get_selected_customer_id()
        customer_name = self.get_selected_customer_name()
        
        if not customer_id:
            show_error(self, "Error", "Please select a customer to delete.")
            return
        
        # Confirm deletion
        if show_confirmation(
            self, 
            "Confirm Delete",
            f"Are you sure you want to delete '{customer_name}'?\n\n"
            "This will also delete all their orders, measurements, and payments."
        ):
            if CustomerModel.delete(customer_id):
                self.load_customers()
                show_info(self, "Success", "Customer deleted successfully!")
            else:
                show_error(self, "Error", "Failed to delete customer.")
    
    def show_measurements(self):
        """Show measurements dialog for the selected customer."""
        customer_id = self.get_selected_customer_id()
        customer_name = self.get_selected_customer_name()
        
        if not customer_id:
            show_error(self, "Error", "Please select a customer first.")
            return
        
        # Import here to avoid circular imports
        from ui_measurements import MeasurementDialog
        dialog = MeasurementDialog(self, customer_id, customer_name)
        dialog.exec_()
    
    def view_customer_orders(self):
        """Emit signal to view orders for the selected customer."""
        customer_id = self.get_selected_customer_id()
        customer_name = self.get_selected_customer_name()
        
        if not customer_id:
            show_error(self, "Error", "Please select a customer first.")
            return
        
        # Emit signal for main window to handle
        self.customer_selected.emit(customer_id, customer_name)
    
    def refresh(self):
        """Refresh the customer list."""
        self.search_input.clear()
        self.load_customers()
