"""
ui_orders.py - Order Management UI for Sewing Workshop CRM

This module provides:
- OrderWidget: Main widget for managing orders
- OrderDialog: Dialog for adding/editing orders
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog,
    QFormLayout, QLabel, QTextEdit, QComboBox, QDateEdit,
    QDoubleSpinBox, QGroupBox, QMessageBox
)
from PyQt5.QtCore import Qt, QDate, pyqtSignal
from PyQt5.QtGui import QFont, QColor

from models import OrderModel, CustomerModel, PaymentModel
from utils import (
    show_error, show_confirmation, show_info,
    format_currency, format_date, safe_float,
    get_status_color, validate_required_field
)


class OrderDialog(QDialog):
    """Dialog for adding or editing an order."""
    
    def __init__(self, parent=None, order=None, customer_id=None, customer_name=None):
        """
        Initialize the order dialog.
        
        Args:
            parent: Parent widget
            order: Existing order data for editing (None for new order)
            customer_id: Pre-selected customer ID (for new orders)
            customer_name: Pre-selected customer name (for display)
        """
        super().__init__(parent)
        self.order = order
        self.order_id = None
        self.preset_customer_id = customer_id
        self.preset_customer_name = customer_name
        
        if order:
            self.setWindowTitle("Edit Order")
            self.order_id = order['id']
        else:
            self.setWindowTitle("Create New Order")
        
        self.setMinimumWidth(500)
        self.setup_ui()
        
        # Load existing data if editing
        if order:
            self.load_order_data()
        elif customer_id:
            # Pre-select customer if provided
            self.preselect_customer()
    
    def setup_ui(self):
        """Set up the dialog UI."""
        layout = QVBoxLayout(self)
        
        # Customer selection group
        customer_group = QGroupBox("Customer")
        customer_layout = QFormLayout()
        
        self.customer_combo = QComboBox()
        self.load_customers()
        customer_layout.addRow("Select Customer *:", self.customer_combo)
        
        customer_group.setLayout(customer_layout)
        layout.addWidget(customer_group)
        
        # Order details group
        details_group = QGroupBox("Order Details")
        details_layout = QFormLayout()
        
        # Garment Type
        self.garment_combo = QComboBox()
        self.garment_combo.addItems(OrderModel.GARMENT_TYPES)
        self.garment_combo.setEditable(True)  # Allow custom types
        details_layout.addRow("Garment Type *:", self.garment_combo)
        
        # Fabric
        self.fabric_input = QLineEdit()
        self.fabric_input.setPlaceholderText("e.g., Cotton, Silk, Wool")
        details_layout.addRow("Fabric:", self.fabric_input)
        
        # Color
        self.color_input = QLineEdit()
        self.color_input.setPlaceholderText("e.g., Navy Blue, White")
        details_layout.addRow("Color:", self.color_input)
        
        # Delivery Date
        self.delivery_date = QDateEdit()
        self.delivery_date.setCalendarPopup(True)
        self.delivery_date.setDate(QDate.currentDate().addDays(14))  # Default: 2 weeks
        self.delivery_date.setMinimumDate(QDate.currentDate())
        details_layout.addRow("Expected Delivery:", self.delivery_date)
        
        # Status (only show if editing)
        self.status_combo = QComboBox()
        self.status_combo.addItems(OrderModel.STATUSES)
        details_layout.addRow("Status:", self.status_combo)
        
        # Total Price
        self.price_spin = QDoubleSpinBox()
        self.price_spin.setRange(0, 999999.99)
        self.price_spin.setDecimals(2)
        self.price_spin.setPrefix("$ ")
        self.price_spin.setSingleStep(10)
        details_layout.addRow("Total Price:", self.price_spin)
        
        details_group.setLayout(details_layout)
        layout.addWidget(details_group)
        
        # Notes group
        notes_group = QGroupBox("Additional Notes")
        notes_layout = QVBoxLayout()
        
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Enter any special instructions or notes...")
        self.notes_input.setMaximumHeight(100)
        notes_layout.addWidget(self.notes_input)
        
        notes_group.setLayout(notes_layout)
        layout.addWidget(notes_group)
        
        # Required field note
        note_label = QLabel("* Required fields")
        note_label.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(note_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.save_btn = QPushButton("Save Order")
        self.save_btn.clicked.connect(self.save_order)
        self.save_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px;")
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def load_customers(self):
        """Load customers into the combo box."""
        customers = CustomerModel.get_all()
        self.customer_combo.clear()
        self.customer_combo.addItem("-- Select Customer --", None)
        
        for customer in customers:
            display_text = f"{customer['full_name']}"
            if customer['phone']:
                display_text += f" ({customer['phone']})"
            self.customer_combo.addItem(display_text, customer['id'])
    
    def preselect_customer(self):
        """Pre-select the customer if one was provided."""
        if self.preset_customer_id:
            for i in range(self.customer_combo.count()):
                if self.customer_combo.itemData(i) == self.preset_customer_id:
                    self.customer_combo.setCurrentIndex(i)
                    break
    
    def load_order_data(self):
        """Load existing order data into the form."""
        if self.order:
            # Set customer
            for i in range(self.customer_combo.count()):
                if self.customer_combo.itemData(i) == self.order['customer_id']:
                    self.customer_combo.setCurrentIndex(i)
                    break
            
            # Disable customer change when editing
            self.customer_combo.setEnabled(False)
            
            # Set garment type
            garment = self.order['garment_type']
            index = self.garment_combo.findText(garment)
            if index >= 0:
                self.garment_combo.setCurrentIndex(index)
            else:
                self.garment_combo.setEditText(garment)
            
            # Set other fields
            self.fabric_input.setText(self.order['fabric'] or '')
            self.color_input.setText(self.order['color'] or '')
            
            # Set delivery date
            if self.order['delivery_date']:
                date_str = str(self.order['delivery_date'])
                date = QDate.fromString(date_str, "yyyy-MM-dd")
                if date.isValid():
                    self.delivery_date.setDate(date)
            
            # Set status
            status_index = self.status_combo.findText(self.order['status'])
            if status_index >= 0:
                self.status_combo.setCurrentIndex(status_index)
            
            # Set price
            self.price_spin.setValue(self.order['total_price'] or 0)
            
            # Set notes
            self.notes_input.setPlainText(self.order['notes'] or '')
    
    def validate_input(self):
        """
        Validate all input fields.
        
        Returns:
            Tuple (is_valid, error_message)
        """
        # Check customer selection
        customer_id = self.customer_combo.currentData()
        if not customer_id:
            return False, "Please select a customer"
        
        # Check garment type
        garment = self.garment_combo.currentText().strip()
        if not garment:
            return False, "Please select or enter a garment type"
        
        return True, ""
    
    def save_order(self):
        """Save the order data."""
        # Validate input
        is_valid, error = self.validate_input()
        if not is_valid:
            show_error(self, "Validation Error", error)
            return
        
        # Get form data
        customer_id = self.customer_combo.currentData()
        garment_type = self.garment_combo.currentText().strip()
        fabric = self.fabric_input.text().strip() or None
        color = self.color_input.text().strip() or None
        delivery_date = self.delivery_date.date().toString("yyyy-MM-dd")
        status = self.status_combo.currentText()
        total_price = self.price_spin.value()
        notes = self.notes_input.toPlainText().strip() or None
        
        try:
            if self.order_id:
                # Update existing order
                success = OrderModel.update(
                    self.order_id, garment_type, fabric, color,
                    delivery_date, status, total_price, notes
                )
                if success:
                    self.accept()
                else:
                    show_error(self, "Error", "Failed to update order.")
            else:
                # Create new order
                order_id = OrderModel.create(
                    customer_id, garment_type, fabric, color,
                    delivery_date, total_price, notes
                )
                if order_id:
                    self.order_id = order_id
                    self.accept()
                else:
                    show_error(self, "Error", "Failed to create order.")
        except Exception as e:
            show_error(self, "Error", f"An error occurred: {str(e)}")


class OrderWidget(QWidget):
    """Main widget for order management."""
    
    # Signal emitted when an order is selected for payment
    order_selected_for_payment = pyqtSignal(int)  # order_id
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.filter_customer_id = None  # For filtering by customer
        self.setup_ui()
        self.load_orders()
    
    def setup_ui(self):
        """Set up the order management UI."""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("Order Management")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        layout.addWidget(title)
        
        # Filter and action buttons
        top_layout = QHBoxLayout()
        
        # Status filter
        filter_label = QLabel("Filter by Status:")
        top_layout.addWidget(filter_label)
        
        self.status_filter = QComboBox()
        self.status_filter.addItem("All Orders", None)
        for status in OrderModel.STATUSES:
            self.status_filter.addItem(status, status)
        self.status_filter.currentIndexChanged.connect(self.filter_orders)
        top_layout.addWidget(self.status_filter)
        
        # Customer filter indicator
        self.customer_filter_label = QLabel("")
        self.customer_filter_label.setStyleSheet("color: #2196F3; font-weight: bold;")
        top_layout.addWidget(self.customer_filter_label)
        
        # Clear filter button
        self.clear_filter_btn = QPushButton("Clear Filter")
        self.clear_filter_btn.clicked.connect(self.clear_customer_filter)
        self.clear_filter_btn.setVisible(False)
        top_layout.addWidget(self.clear_filter_btn)
        
        top_layout.addStretch()
        
        # Add order button
        self.add_btn = QPushButton("+ New Order")
        self.add_btn.clicked.connect(self.add_order)
        self.add_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px;")
        top_layout.addWidget(self.add_btn)
        
        layout.addLayout(top_layout)
        
        # Orders table
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "ID", "Customer", "Garment", "Status", "Delivery Date",
            "Total", "Paid", "Balance", "Order Date"
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.setAlternatingRowColors(True)
        self.table.doubleClicked.connect(self.edit_order)
        
        layout.addWidget(self.table)
        
        # Action buttons
        button_layout = QHBoxLayout()
        
        self.edit_btn = QPushButton("Edit Order")
        self.edit_btn.clicked.connect(self.edit_order)
        
        self.payment_btn = QPushButton("Add Payment")
        self.payment_btn.clicked.connect(self.add_payment)
        self.payment_btn.setStyleSheet("background-color: #2196F3; color: white;")
        
        self.view_payments_btn = QPushButton("View Payments")
        self.view_payments_btn.clicked.connect(self.view_payments)
        
        self.delete_btn = QPushButton("Delete Order")
        self.delete_btn.clicked.connect(self.delete_order)
        self.delete_btn.setStyleSheet("background-color: #f44336; color: white;")
        
        button_layout.addWidget(self.edit_btn)
        button_layout.addWidget(self.payment_btn)
        button_layout.addWidget(self.view_payments_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.delete_btn)
        
        layout.addLayout(button_layout)
    
    def load_orders(self, orders=None):
        """Load orders into the table."""
        if orders is None:
            if self.filter_customer_id:
                orders = OrderModel.get_by_customer(self.filter_customer_id)
            else:
                orders = OrderModel.get_all()
        
        self.table.setRowCount(0)
        
        for row_num, order in enumerate(orders):
            self.table.insertRow(row_num)
            
            # ID
            id_item = QTableWidgetItem(str(order['id']))
            id_item.setData(Qt.UserRole, order['id'])
            self.table.setItem(row_num, 0, id_item)
            
            # Customer Name
            customer_name = order['customer_name'] if 'customer_name' in order.keys() else 'Unknown'
            self.table.setItem(row_num, 1, QTableWidgetItem(customer_name))
            
            # Garment Type
            self.table.setItem(row_num, 2, QTableWidgetItem(order['garment_type'] or ''))
            
            # Status with color
            status = order['status'] or 'Pending'
            status_item = QTableWidgetItem(status)
            status_color = get_status_color(status)
            status_item.setForeground(QColor(status_color))
            status_item.setFont(QFont("Arial", 10, QFont.Bold))
            self.table.setItem(row_num, 3, status_item)
            
            # Delivery Date
            self.table.setItem(row_num, 4, QTableWidgetItem(format_date(order['delivery_date'])))
            
            # Total Price
            total = order['total_price'] or 0
            self.table.setItem(row_num, 5, QTableWidgetItem(format_currency(total)))
            
            # Paid Amount
            paid = order['paid_amount'] or 0
            self.table.setItem(row_num, 6, QTableWidgetItem(format_currency(paid)))
            
            # Balance
            balance = total - paid
            balance_item = QTableWidgetItem(format_currency(balance))
            if balance > 0:
                balance_item.setForeground(QColor('#f44336'))  # Red for unpaid
            else:
                balance_item.setForeground(QColor('#4CAF50'))  # Green for fully paid
            self.table.setItem(row_num, 7, balance_item)
            
            # Order Date
            self.table.setItem(row_num, 8, QTableWidgetItem(format_date(order['order_date'])))
    
    def filter_orders(self):
        """Filter orders based on selected status."""
        status = self.status_filter.currentData()
        
        if self.filter_customer_id:
            # If customer filter is active, get customer orders then filter by status
            orders = OrderModel.get_by_customer(self.filter_customer_id)
            if status:
                orders = [o for o in orders if o['status'] == status]
        elif status:
            orders = OrderModel.filter_by_status(status)
        else:
            orders = OrderModel.get_all()
        
        self.load_orders(orders)
    
    def set_customer_filter(self, customer_id, customer_name):
        """Set filter to show only orders for a specific customer."""
        self.filter_customer_id = customer_id
        self.customer_filter_label.setText(f"Showing orders for: {customer_name}")
        self.clear_filter_btn.setVisible(True)
        self.filter_orders()
    
    def clear_customer_filter(self):
        """Clear the customer filter."""
        self.filter_customer_id = None
        self.customer_filter_label.setText("")
        self.clear_filter_btn.setVisible(False)
        self.filter_orders()
    
    def get_selected_order_id(self):
        """Get the ID of the currently selected order."""
        selected_rows = self.table.selectedItems()
        if not selected_rows:
            return None
        
        row = self.table.currentRow()
        id_item = self.table.item(row, 0)
        return id_item.data(Qt.UserRole) if id_item else None
    
    def add_order(self):
        """Open dialog to create a new order."""
        dialog = OrderDialog(self, customer_id=self.filter_customer_id)
        if dialog.exec_() == QDialog.Accepted:
            self.filter_orders()
            show_info(self, "Success", "Order created successfully!")
    
    def edit_order(self):
        """Open dialog to edit the selected order."""
        order_id = self.get_selected_order_id()
        if not order_id:
            show_error(self, "Error", "Please select an order to edit.")
            return
        
        order = OrderModel.get_by_id(order_id)
        if order:
            dialog = OrderDialog(self, order=order)
            if dialog.exec_() == QDialog.Accepted:
                self.filter_orders()
                show_info(self, "Success", "Order updated successfully!")
    
    def delete_order(self):
        """Delete the selected order."""
        order_id = self.get_selected_order_id()
        
        if not order_id:
            show_error(self, "Error", "Please select an order to delete.")
            return
        
        # Confirm deletion
        if show_confirmation(
            self,
            "Confirm Delete",
            "Are you sure you want to delete this order?\n\n"
            "This will also delete all associated payments."
        ):
            if OrderModel.delete(order_id):
                self.filter_orders()
                show_info(self, "Success", "Order deleted successfully!")
            else:
                show_error(self, "Error", "Failed to delete order.")
    
    def add_payment(self):
        """Open payment dialog for the selected order."""
        order_id = self.get_selected_order_id()
        if not order_id:
            show_error(self, "Error", "Please select an order first.")
            return
        
        # Emit signal for main window to handle
        self.order_selected_for_payment.emit(order_id)
    
    def view_payments(self):
        """View payments for the selected order."""
        order_id = self.get_selected_order_id()
        if not order_id:
            show_error(self, "Error", "Please select an order first.")
            return
        
        # Import here to avoid circular imports
        from ui_payments import PaymentListDialog
        order = OrderModel.get_by_id(order_id)
        if order:
            dialog = PaymentListDialog(self, order)
            dialog.exec_()
            # Refresh orders to update paid amounts
            self.filter_orders()
    
    def refresh(self):
        """Refresh the order list."""
        self.filter_orders()
