"""
ui_measurements.py - Measurements Management UI for Sewing Workshop CRM

This module provides:
- MeasurementDialog: Dialog for viewing/editing customer measurements
"""

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QTextEdit, QPushButton, QGroupBox
)
from PyQt5.QtGui import QFont, QDoubleValidator

from models import MeasurementModel
from utils import show_error, show_info, safe_float


class MeasurementDialog(QDialog):
    """Dialog for viewing and editing customer measurements."""
    
    def __init__(self, parent=None, customer_id=None, customer_name=""):
        """
        Initialize the measurements dialog.
        
        Args:
            parent: Parent widget
            customer_id: The customer's ID
            customer_name: The customer's name (for display)
        """
        super().__init__(parent)
        self.customer_id = customer_id
        self.customer_name = customer_name
        
        self.setWindowTitle(f"Measurements - {customer_name}")
        self.setMinimumWidth(450)
        self.setup_ui()
        self.load_measurements()
    
    def setup_ui(self):
        """Set up the dialog UI."""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel(f"Body Measurements for {self.customer_name}")
        title.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(title)
        
        # Instructions
        instructions = QLabel("All measurements are in centimeters (cm)")
        instructions.setStyleSheet("color: gray;")
        layout.addWidget(instructions)
        
        # Measurements form in a group box
        group = QGroupBox("Measurements")
        form_layout = QFormLayout()
        
        # Create a validator for decimal numbers
        validator = QDoubleValidator(0, 999, 1)
        
        # Chest
        self.chest_input = QLineEdit()
        self.chest_input.setValidator(validator)
        self.chest_input.setPlaceholderText("e.g., 96.5")
        form_layout.addRow("Chest:", self.chest_input)
        
        # Waist
        self.waist_input = QLineEdit()
        self.waist_input.setValidator(validator)
        self.waist_input.setPlaceholderText("e.g., 76.0")
        form_layout.addRow("Waist:", self.waist_input)
        
        # Hips
        self.hips_input = QLineEdit()
        self.hips_input.setValidator(validator)
        self.hips_input.setPlaceholderText("e.g., 101.0")
        form_layout.addRow("Hips:", self.hips_input)
        
        # Shoulder
        self.shoulder_input = QLineEdit()
        self.shoulder_input.setValidator(validator)
        self.shoulder_input.setPlaceholderText("e.g., 45.0")
        form_layout.addRow("Shoulder Width:", self.shoulder_input)
        
        # Sleeve Length
        self.sleeve_input = QLineEdit()
        self.sleeve_input.setValidator(validator)
        self.sleeve_input.setPlaceholderText("e.g., 62.0")
        form_layout.addRow("Sleeve Length:", self.sleeve_input)
        
        # Inseam
        self.inseam_input = QLineEdit()
        self.inseam_input.setValidator(validator)
        self.inseam_input.setPlaceholderText("e.g., 81.0")
        form_layout.addRow("Inseam:", self.inseam_input)
        
        group.setLayout(form_layout)
        layout.addWidget(group)
        
        # Notes section
        notes_group = QGroupBox("Additional Notes")
        notes_layout = QVBoxLayout()
        
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Enter any additional notes about measurements...")
        self.notes_input.setMaximumHeight(100)
        notes_layout.addWidget(self.notes_input)
        
        notes_group.setLayout(notes_layout)
        layout.addWidget(notes_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.save_btn = QPushButton("Save Measurements")
        self.save_btn.clicked.connect(self.save_measurements)
        self.save_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 8px;")
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def load_measurements(self):
        """Load existing measurements for the customer."""
        measurements = MeasurementModel.get_by_customer(self.customer_id)
        
        if measurements:
            # Populate fields with existing data
            if measurements['chest']:
                self.chest_input.setText(str(measurements['chest']))
            if measurements['waist']:
                self.waist_input.setText(str(measurements['waist']))
            if measurements['hips']:
                self.hips_input.setText(str(measurements['hips']))
            if measurements['shoulder']:
                self.shoulder_input.setText(str(measurements['shoulder']))
            if measurements['sleeve_length']:
                self.sleeve_input.setText(str(measurements['sleeve_length']))
            if measurements['inseam']:
                self.inseam_input.setText(str(measurements['inseam']))
            if measurements['notes']:
                self.notes_input.setPlainText(measurements['notes'])
    
    def get_measurement_value(self, input_widget):
        """
        Get measurement value from input widget.
        
        Returns:
            Float value or None if empty
        """
        text = input_widget.text().strip()
        if not text:
            return None
        return safe_float(text, None)
    
    def save_measurements(self):
        """Save the measurements to the database."""
        # Get all values
        chest = self.get_measurement_value(self.chest_input)
        waist = self.get_measurement_value(self.waist_input)
        hips = self.get_measurement_value(self.hips_input)
        shoulder = self.get_measurement_value(self.shoulder_input)
        sleeve_length = self.get_measurement_value(self.sleeve_input)
        inseam = self.get_measurement_value(self.inseam_input)
        notes = self.notes_input.toPlainText().strip() or None
        
        # Save to database
        success = MeasurementModel.create_or_update(
            self.customer_id,
            chest=chest,
            waist=waist,
            hips=hips,
            shoulder=shoulder,
            sleeve_length=sleeve_length,
            inseam=inseam,
            notes=notes
        )
        
        if success:
            show_info(self, "Success", "Measurements saved successfully!")
            self.accept()
        else:
            show_error(self, "Error", "Failed to save measurements.")
