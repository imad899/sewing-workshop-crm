"""
ui_payments.py - Payment Management UI for Sewing Workshop CRM

This module provides:
- PaymentDialog: Dialog for adding a new payment
- PaymentListDialog: Dialog for viewing all payments for an order
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog,
    QFormLayout, QLabel, QComboBox, QDateEdit,
    QDoubleSpinBox, QGroupBox, QFrame
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QColor

from models import PaymentModel, OrderModel
from utils import (
    show_error, show_confirmation, show_info,
    format_currency, format_date
)


class PaymentDialog(QDialog):
    """Dialog for adding a new payment to an order."""
    
    def __init__(self, parent=None, order=None):
        """
        Initialize the payment dialog.
        
        Args:
            parent: Parent widget
            order: The order to add payment to
        """
        super().__init__(parent)
        self.order = order
        self.order_id = order['id'] if order else None
        
        self.setWindowTitle("Add Payment")
        self.setMinimumWidth(400)
        self.setup_ui()
    
    def setup_ui(self):
        """Set up the dialog UI."""
        layout = QVBoxLayout(self)
        
        # Order information
        if self.order:
            info_group = QGroupBox("Order Information")
            info_layout = QFormLayout()
            
            # Customer name - safely get from order dict/row
            try:
                customer_name = self.order['customer_name'] if 'customer_name' in self.order.keys() else 'Unknown'
            except:
                customer_name = 'Unknown'
            customer_label = QLabel(customer_name)
            customer_label.setFont(QFont("Arial", 10, QFont.Bold))
            info_layout.addRow("Customer:", customer_label)
            
            # Garment
            info_layout.addRow("Garment:", QLabel(self.order['garment_type'] or ''))
            
            # Total price
            total = self.order['total_price'] or 0
            info_layout.addRow("Total Price:", QLabel(format_currency(total)))
            
            # Already paid
            paid = self.order['paid_amount'] or 0
            info_layout.addRow("Already Paid:", QLabel(format_currency(paid)))
            
            # Remaining balance
            balance = total - paid
            balance_label = QLabel(format_currency(balance))
            if balance > 0:
                balance_label.setStyleSheet("color: #f44336; font-weight: bold;")
            else:
                balance_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
            info_layout.addRow("Remaining Balance:", balance_label)
            
            info_group.setLayout(info_layout)
            layout.addWidget(info_group)
            
            # Store balance for validation
            self.remaining_balance = balance
        else:
            self.remaining_balance = 0
        
        # Payment details
        payment_group = QGroupBox("Payment Details")
        payment_layout = QFormLayout()
        
        # Amount
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 999999.99)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setPrefix("$ ")
        self.amount_spin.setSingleStep(10)
        # Default to remaining balance if there is one
        if self.remaining_balance > 0:
            self.amount_spin.setValue(self.remaining_balance)
        payment_layout.addRow("Amount *:", self.amount_spin)
        
        # Payment method
        self.method_combo = QComboBox()
        self.method_combo.addItems(PaymentModel.METHODS)
        payment_layout.addRow("Payment Method:", self.method_combo)
        
        # Payment date
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setMaximumDate(QDate.currentDate())  # Can't be in future
        payment_layout.addRow("Payment Date:", self.date_edit)
        
        payment_group.setLayout(payment_layout)
        layout.addWidget(payment_group)
        
        # Warning if overpaying
        self.warning_label = QLabel("")
        self.warning_label.setStyleSheet("color: #FF9800;")
        self.warning_label.setVisible(False)
        layout.addWidget(self.warning_label)
        
        # Connect amount change to check for overpayment
        self.amount_spin.valueChanged.connect(self.check_overpayment)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.save_btn = QPushButton("Record Payment")
        self.save_btn.clicked.connect(self.save_payment)
        self.save_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px;")
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def check_overpayment(self):
        """Check if the payment amount exceeds the remaining balance."""
        amount = self.amount_spin.value()
        if amount > self.remaining_balance and self.remaining_balance > 0:
            self.warning_label.setText(
                f"⚠ This amount exceeds the remaining balance by "
                f"{format_currency(amount - self.remaining_balance)}"
            )
            self.warning_label.setVisible(True)
        else:
            self.warning_label.setVisible(False)
    
    def save_payment(self):
        """Save the payment to the database."""
        amount = self.amount_spin.value()
        
        if amount <= 0:
            show_error(self, "Error", "Please enter a valid payment amount.")
            return
        
        method = self.method_combo.currentText()
        payment_date = self.date_edit.date().toString("yyyy-MM-dd")
        
        try:
            payment_id = PaymentModel.create(
                self.order_id, amount, method, payment_date
            )
            
            if payment_id:
                self.accept()
            else:
                show_error(self, "Error", "Failed to record payment.")
        except Exception as e:
            show_error(self, "Error", f"An error occurred: {str(e)}")


class PaymentListDialog(QDialog):
    """Dialog for viewing all payments for an order."""
    
    def __init__(self, parent=None, order=None):
        """
        Initialize the payment list dialog.
        
        Args:
            parent: Parent widget
            order: The order to view payments for
        """
        super().__init__(parent)
        self.order = order
        self.order_id = order['id'] if order else None
        
        self.setWindowTitle("Payment History")
        self.setMinimumWidth(600)
        self.setMinimumHeight(400)
        self.setup_ui()
        self.load_payments()
    
    def setup_ui(self):
        """Set up the dialog UI."""
        layout = QVBoxLayout(self)
        
        # Order summary
        if self.order:
            summary_group = QGroupBox("Order Summary")
            summary_layout = QHBoxLayout()
            
            # Left side - order info
            left_layout = QVBoxLayout()
            # Safely get customer name from order dict/row
            try:
                customer_name = self.order['customer_name'] if 'customer_name' in self.order.keys() else 'Unknown'
            except:
                customer_name = 'Unknown'
            left_layout.addWidget(QLabel(f"<b>Customer:</b> {customer_name}"))
            left_layout.addWidget(QLabel(f"<b>Garment:</b> {self.order['garment_type']}"))
            left_layout.addWidget(QLabel(f"<b>Order Date:</b> {format_date(self.order['order_date'])}"))
            
            # Right side - financial info
            right_layout = QVBoxLayout()
            total = self.order['total_price'] or 0
            paid = self.order['paid_amount'] or 0
            balance = total - paid
            
            right_layout.addWidget(QLabel(f"<b>Total Price:</b> {format_currency(total)}"))
            right_layout.addWidget(QLabel(f"<b>Total Paid:</b> {format_currency(paid)}"))
            
            balance_text = f"<b>Balance:</b> <span style='color: {'#f44336' if balance > 0 else '#4CAF50'}'>"
            balance_text += f"{format_currency(balance)}</span>"
            balance_label = QLabel(balance_text)
            right_layout.addWidget(balance_label)
            
            summary_layout.addLayout(left_layout)
            summary_layout.addStretch()
            summary_layout.addLayout(right_layout)
            
            summary_group.setLayout(summary_layout)
            layout.addWidget(summary_group)
        
        # Payments table
        table_label = QLabel("Payment History")
        table_label.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(table_label)
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "ID", "Date", "Amount", "Method", "Actions"
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.table.setAlternatingRowColors(True)
        
        layout.addWidget(self.table)
        
        # Bottom buttons
        button_layout = QHBoxLayout()
        
        self.add_payment_btn = QPushButton("+ Add Payment")
        self.add_payment_btn.clicked.connect(self.add_payment)
        self.add_payment_btn.setStyleSheet("background-color: #4CAF50; color: white;")
        
        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.accept)
        
        button_layout.addWidget(self.add_payment_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.close_btn)
        
        layout.addLayout(button_layout)
    
    def load_payments(self):
        """Load payments into the table."""
        payments = PaymentModel.get_by_order(self.order_id)
        
        self.table.setRowCount(0)
        
        for row_num, payment in enumerate(payments):
            self.table.insertRow(row_num)
            
            # ID
            id_item = QTableWidgetItem(str(payment['id']))
            id_item.setData(Qt.UserRole, payment['id'])
            self.table.setItem(row_num, 0, id_item)
            
            # Date
            self.table.setItem(row_num, 1, QTableWidgetItem(format_date(payment['payment_date'])))
            
            # Amount
            amount_item = QTableWidgetItem(format_currency(payment['amount']))
            amount_item.setForeground(QColor('#4CAF50'))
            self.table.setItem(row_num, 2, amount_item)
            
            # Method
            self.table.setItem(row_num, 3, QTableWidgetItem(payment['method'] or 'Cash'))
            
            # Delete button
            delete_btn = QPushButton("Delete")
            delete_btn.setStyleSheet("background-color: #f44336; color: white;")
            delete_btn.clicked.connect(lambda checked, pid=payment['id']: self.delete_payment(pid))
            self.table.setCellWidget(row_num, 4, delete_btn)
        
        # Update order info
        self.refresh_order_info()
    
    def refresh_order_info(self):
        """Refresh the order information after changes."""
        self.order = OrderModel.get_by_id(self.order_id)
    
    def add_payment(self):
        """Open dialog to add a new payment."""
        # Refresh order to get current paid amount
        self.order = OrderModel.get_by_id(self.order_id)
        
        dialog = PaymentDialog(self, self.order)
        if dialog.exec_() == QDialog.Accepted:
            self.load_payments()
            show_info(self, "Success", "Payment recorded successfully!")
            # Refresh the entire dialog to update summary
            self.order = OrderModel.get_by_id(self.order_id)
    
    def delete_payment(self, payment_id):
        """Delete a payment."""
        if show_confirmation(
            self,
            "Confirm Delete",
            "Are you sure you want to delete this payment?"
        ):
            if PaymentModel.delete(payment_id, self.order_id):
                self.load_payments()
                show_info(self, "Success", "Payment deleted successfully!")
            else:
                show_error(self, "Error", "Failed to delete payment.")
