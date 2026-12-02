"""Prescribe medicines for one visit. The database checks the stock (trigger)."""
from PyQt6.QtWidgets import (QComboBox, QDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit,
                             QMessageBox, QPushButton, QSpinBox, QVBoxLayout)

from database import DatabaseError
from models import Prescription, money

from .dashboard_page import fill_table, small_table


class PrescribeDialog(QDialog):
    def __init__(self, medical_record, medicine_repository, prescription_repository, parent=None):
        super().__init__(parent)
        self.record = medical_record
        self.medicines = medicine_repository
        self.prescriptions = prescription_repository
        self.setWindowTitle("Prescribe medicines")
        self.resize(760, 540)
        layout = QVBoxLayout(self)
        heading = QLabel(f"{medical_record.patient_name}  ·  {medical_record.visit_date}  ·  "
                         f"{medical_record.diagnosis}")
        heading.setObjectName("panelTitle")
        layout.addWidget(heading)

        form = QFormLayout()
        self.medicine_box = QComboBox()
        self.medicine_box.setAccessibleName("Medicine")
        self.quantity_box = QSpinBox()
        self.quantity_box.setRange(1, 10_000)
        self.dosage_box = QLineEdit(placeholderText="e.g. 2 tablets three times a day for 5 days")
        form.addRow("&Medicine", self.medicine_box)
        form.addRow("&Quantity", self.quantity_box)
        form.addRow("&How to take", self.dosage_box)
        layout.addLayout(form)
        add_button = QPushButton("Add to prescription")
        add_button.setObjectName("primaryButton")
        add_button.clicked.connect(self.add_medicine)
        layout.addWidget(add_button)

        self.table = small_table(("Medicine", "Quantity", "How to take", "Cost"))
        layout.addWidget(self.table, 1)
        bottom = QHBoxLayout()
        self.total_label = QLabel()
        self.total_label.setObjectName("panelTitle")
        bottom.addWidget(self.total_label)
        bottom.addStretch()
        done_button = QPushButton("Done")
        done_button.clicked.connect(self.accept)
        bottom.addWidget(done_button)
        layout.addLayout(bottom)
        self.load()

    def load(self):
        self.medicine_box.clear()
        for medicine in self.medicines.get_all():
            self.medicine_box.addItem(f"{medicine.name} {medicine.strength} - {money(medicine.unit_price)} "
                                      f"({medicine.stock_quantity} in stock)", medicine.record_id)
        lines = self.prescriptions.for_visit(self.record.record_id)
        fill_table(self.table, [(f"{line.details['medicine_name']} {line.details.get('strength') or ''}",
                                 line.quantity, line.dosage, money(line.details["line_total"]))
                                for line in lines])
        total = sum(float(line.details["line_total"]) for line in lines)
        self.total_label.setText(f"Medicines total: {money(total)}")

    def add_medicine(self):
        if self.medicine_box.currentData() is None:
            QMessageBox.warning(self, "No medicine", "Add medicines on the Pharmacy page first.")
            return
        try:
            prescription = Prescription(self.record.record_id, self.medicine_box.currentData(),
                                        self.quantity_box.value(), self.dosage_box.text())
            self.prescriptions.add(prescription)
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "Could not prescribe", str(error))
            return
        self.dosage_box.clear()
        self.quantity_box.setValue(1)
        self.load()