"""
ui_main.py - Main Window UI for Sewing Workshop CRM

This module provides:
- MainWindow: The main application window with tab navigation
- DashboardWidget: Dashboard with statistics overview
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QFrame, QGridLayout, QGroupBox,
    QPushButton, QStatusBar, QMenuBar, QMenu, QAction,
    QMessageBox, QApplication
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QIcon

from models import DashboardModel, OrderModel
from utils import format_currency, show_info

# Import UI modules
from ui_customers import CustomerWidget
from ui_orders import OrderWidget
from ui_payments import PaymentDialog


class StatCard(QFrame):
    """A card widget for displaying a statistic."""
    
    def __init__(self, title, value, color="#2196F3", parent=None):
        """
        Initialize the stat card.
        
        Args:
            title: Card title
            value: Value to display
            color: Background color for the card
            parent: Parent widget
        """
        super().__init__(parent)
        self.setup_ui(title, value, color)
    
    def setup_ui(self, title, value, color):
        """Set up the card UI."""
        self.setFrameStyle(QFrame.StyledPanel | QFrame.Raised)
        self.setStyleSheet(f"""
            StatCard {{
                background-color: {color};
                border-radius: 8px;
                padding: 10px;
            }}
        """)
        self.setMinimumHeight(100)
        self.setMinimumWidth(200)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Title
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("color: white; font-size: 12px;")
        layout.addWidget(self.title_label)
        
        # Value
        self.value_label = QLabel(str(value))
        self.value_label.setStyleSheet("color: white; font-size: 28px; font-weight: bold;")
        layout.addWidget(self.value_label)
        
        layout.addStretch()
    
    def update_value(self, value):
        """Update the displayed value."""
        self.value_label.setText(str(value))


class DashboardWidget(QWidget):
    """Dashboard widget showing statistics overview."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.refresh_stats()
    
    def setup_ui(self):
        """Set up the dashboard UI."""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        
        # Title
        title = QLabel("Dashboard")
        title.setFont(QFont("Arial", 20, QFont.Bold))
        layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Welcome to Sewing Workshop CRM - Your tailoring business management solution")
        subtitle.setStyleSheet("color: gray; font-size: 12px;")
        layout.addWidget(subtitle)
        
        # Stats cards
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(15)
        
        # Total Customers
        self.customers_card = StatCard("Total Customers", "0", "#4CAF50")
        stats_layout.addWidget(self.customers_card)
        
        # Active Orders
        self.active_orders_card = StatCard("Active Orders", "0", "#2196F3")
        stats_layout.addWidget(self.active_orders_card)
        
        # Completed Orders
        self.completed_orders_card = StatCard("Completed Orders", "0", "#9C27B0")
        stats_layout.addWidget(self.completed_orders_card)
        
        # Total Revenue
        self.revenue_card = StatCard("Total Revenue", "$0.00", "#FF9800")
        stats_layout.addWidget(self.revenue_card)
        
        layout.addLayout(stats_layout)
        
        # Quick actions section
        actions_group = QGroupBox("Quick Actions")
        actions_layout = QHBoxLayout()
        
        self.new_customer_btn = QPushButton("➕ New Customer")
        self.new_customer_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 15px 25px;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        
        self.new_order_btn = QPushButton("📋 New Order")
        self.new_order_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                padding: 15px 25px;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        
        self.refresh_btn = QPushButton("🔄 Refresh Stats")
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                color: white;
                padding: 15px 25px;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #616161;
            }
        """)
        self.refresh_btn.clicked.connect(self.refresh_stats)
        
        actions_layout.addWidget(self.new_customer_btn)
        actions_layout.addWidget(self.new_order_btn)
        actions_layout.addWidget(self.refresh_btn)
        actions_layout.addStretch()
        
        actions_group.setLayout(actions_layout)
        layout.addWidget(actions_group)
        
        # Recent activity placeholder
        activity_group = QGroupBox("Recent Orders")
        activity_layout = QVBoxLayout()
        
        self.recent_orders_label = QLabel("Loading recent orders...")
        self.recent_orders_label.setStyleSheet("padding: 20px;")
        activity_layout.addWidget(self.recent_orders_label)
        
        activity_group.setLayout(activity_layout)
        layout.addWidget(activity_group)
        
        layout.addStretch()
    
    def refresh_stats(self):
        """Refresh all statistics."""
        stats = DashboardModel.get_stats()
        
        self.customers_card.update_value(stats['total_customers'])
        self.active_orders_card.update_value(stats['active_orders'])
        self.completed_orders_card.update_value(stats['completed_orders'])
        self.revenue_card.update_value(format_currency(stats['total_revenue']))
        
        # Update recent orders
        self.update_recent_orders()
    
    def update_recent_orders(self):
        """Update the recent orders display."""
        orders = OrderModel.get_all()[:5]  # Get latest 5 orders
        
        if not orders:
            self.recent_orders_label.setText("No orders yet. Create your first order!")
            return
        
        text = ""
        for order in orders:
            customer_name = order['customer_name'] if 'customer_name' in order.keys() else 'Unknown'
            status = order['status'] or 'Pending'
            garment = order['garment_type'] or 'N/A'
            text += f"• <b>{customer_name}</b> - {garment} ({status})<br>"
        
        self.recent_orders_label.setText(text)


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sewing Workshop CRM")
        self.setMinimumSize(1200, 700)
        
        self.setup_ui()
        self.setup_menu()
        self.setup_connections()
        self.setup_statusbar()
    
    def setup_ui(self):
        """Set up the main window UI."""
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Tab widget for navigation
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #ddd;
                background: white;
            }
            QTabBar::tab {
                background: #f0f0f0;
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            QTabBar::tab:selected {
                background: white;
                border-bottom: 2px solid #2196F3;
            }
            QTabBar::tab:hover {
                background: #e0e0e0;
            }
        """)
        
        # Create tab widgets
        self.dashboard_widget = DashboardWidget()
        self.customers_widget = CustomerWidget()
        self.orders_widget = OrderWidget()
        
        # Add tabs
        self.tabs.addTab(self.dashboard_widget, "📊 Dashboard")
        self.tabs.addTab(self.customers_widget, "👥 Customers")
        self.tabs.addTab(self.orders_widget, "📋 Orders")
        
        layout.addWidget(self.tabs)
    
    def setup_menu(self):
        """Set up the menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        
        refresh_action = QAction("&Refresh All", self)
        refresh_action.setShortcut("F5")
        refresh_action.triggered.connect(self.refresh_all)
        file_menu.addAction(refresh_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("E&xit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # View menu
        view_menu = menubar.addMenu("&View")
        
        dashboard_action = QAction("&Dashboard", self)
        dashboard_action.setShortcut("Ctrl+1")
        dashboard_action.triggered.connect(lambda: self.tabs.setCurrentIndex(0))
        view_menu.addAction(dashboard_action)
        
        customers_action = QAction("&Customers", self)
        customers_action.setShortcut("Ctrl+2")
        customers_action.triggered.connect(lambda: self.tabs.setCurrentIndex(1))
        view_menu.addAction(customers_action)
        
        orders_action = QAction("&Orders", self)
        orders_action.setShortcut("Ctrl+3")
        orders_action.triggered.connect(lambda: self.tabs.setCurrentIndex(2))
        view_menu.addAction(orders_action)
        
        # Help menu
        help_menu = menubar.addMenu("&Help")
        
        about_action = QAction("&About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def setup_connections(self):
        """Set up signal connections between widgets."""
        # Dashboard quick actions
        self.dashboard_widget.new_customer_btn.clicked.connect(self.go_to_new_customer)
        self.dashboard_widget.new_order_btn.clicked.connect(self.go_to_new_order)
        
        # Customer selected -> show orders
        self.customers_widget.customer_selected.connect(self.show_customer_orders)
        
        # Order selected for payment
        self.orders_widget.order_selected_for_payment.connect(self.add_payment_to_order)
        
        # Tab changed -> refresh
        self.tabs.currentChanged.connect(self.on_tab_changed)
    
    def setup_statusbar(self):
        """Set up the status bar."""
        self.statusBar().showMessage("Ready")
    
    def go_to_new_customer(self):
        """Navigate to customers tab and open add customer dialog."""
        self.tabs.setCurrentIndex(1)  # Customers tab
        self.customers_widget.add_customer()
    
    def go_to_new_order(self):
        """Navigate to orders tab and open add order dialog."""
        self.tabs.setCurrentIndex(2)  # Orders tab
        self.orders_widget.add_order()
    
    def show_customer_orders(self, customer_id, customer_name):
        """Show orders for a specific customer."""
        self.tabs.setCurrentIndex(2)  # Orders tab
        self.orders_widget.set_customer_filter(customer_id, customer_name)
    
    def add_payment_to_order(self, order_id):
        """Open payment dialog for an order."""
        from models import OrderModel
        from ui_payments import PaymentDialog
        
        order = OrderModel.get_by_id(order_id)
        if order:
            dialog = PaymentDialog(self, order)
            if dialog.exec_():
                show_info(self, "Success", "Payment recorded successfully!")
                self.orders_widget.refresh()
                self.dashboard_widget.refresh_stats()
    
    def on_tab_changed(self, index):
        """Handle tab change event."""
        if index == 0:  # Dashboard
            self.dashboard_widget.refresh_stats()
        elif index == 1:  # Customers
            pass  # Customers widget handles its own refresh
        elif index == 2:  # Orders
            pass  # Orders widget handles its own refresh
        
        self.statusBar().showMessage(f"Viewing: {self.tabs.tabText(index).replace('📊 ', '').replace('👥 ', '').replace('📋 ', '')}")
    
    def refresh_all(self):
        """Refresh all widgets."""
        self.dashboard_widget.refresh_stats()
        self.customers_widget.refresh()
        self.orders_widget.refresh()
        self.statusBar().showMessage("All data refreshed", 3000)
    
    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About Sewing Workshop CRM",
            "<h2>Sewing Workshop CRM</h2>"
            "<p>Version 1.0</p>"
            "<p>A complete Customer Relationship Management system for tailoring "
            "and clothes sewing workshops.</p>"
            "<p><b>Features:</b></p>"
            "<ul>"
            "<li>Customer Management</li>"
            "<li>Body Measurements Tracking</li>"
            "<li>Order Management</li>"
            "<li>Payment Tracking</li>"
            "<li>Business Dashboard</li>"
            "</ul>"
            "<p>Built with Python, PyQt5, and SQLite.</p>"
        )
    
    def closeEvent(self, event):
        """Handle window close event."""
        reply = QMessageBox.question(
            self,
            "Confirm Exit",
            "Are you sure you want to exit?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()
