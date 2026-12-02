"""A simple page that only SHOWS rows (with search). Children say which rows."""
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (QAbstractItemView, QComboBox, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                             QMessageBox, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from database import DatabaseError
from models import money

from . import style


class ReadOnlyPage(QWidget):
    status_message = pyqtSignal(str)
    title = "Rows"
    column_headings = ()
    explanation = ""

    def __init__(self, database, parent=None):
        super().__init__(parent)
        self.database = database
        self.rows = []
        layout = QVBoxLayout(self)
        if self.explanation:
            note = QLabel(self.explanation)
            note.setObjectName("hint")
            layout.addWidget(note)
        search_row = QHBoxLayout()
        search_label = QLabel("&Search:")
        self.search_box = QLineEdit(placeholderText=f"Type to search {self.title.lower()}...")
        search_label.setBuddy(self.search_box)
        self.search_box.textChanged.connect(self.show_rows)
        search_row.addWidget(search_label)
        search_row.addWidget(self.search_box)
        layout.addLayout(search_row)
        self.table = QTableWidget(0, len(self.column_headings))
        self.table.setHorizontalHeaderLabels(self.column_headings)
        self.table.setAccessibleName(self.title)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)
        self.count_label = QLabel()
        layout.addWidget(self.count_label)

    def fetch_rows(self):
        """Children override this: return a list of tuples to show."""
        raise NotImplementedError

    def refresh_choices(self):
        """Nothing to refresh (kept so every page has the same methods)."""

    def load(self):
        try:
            self.rows = self.fetch_rows()
        except DatabaseError as error:
            self.count_label.setText(str(error))
            return
        self.show_rows(self.search_box.text())

    def show_rows(self, text=""):
        text = (text or "").lower().strip()
        matching = [row for row in self.rows
                    if not text or text in " ".join(str(value) for value in row).lower()]
        self.table.setRowCount(0)
        for row in matching:
            row_number = self.table.rowCount()
            self.table.insertRow(row_number)
            for column_number, value in enumerate(row):
                self.table.setItem(row_number, column_number, QTableWidgetItem("" if value is None else str(value)))
        self.count_label.setText(f"Showing {len(matching)} of {len(self.rows)}")


class PrescriptionsPage(ReadOnlyPage):
    """Every medicine prescribed. The pharmacist hands it out with 'Mark as dispensed'."""
    title = "Prescriptions"
    column_headings = ("Date", "Patient", "Doctor", "Medicine", "Quantity", "How to take", "Cost",
                       "Status", "Given by")
    explanation = ("Medicines prescribed by doctors, newest first. Waiting = not yet handed to the patient. "
                   "Stock is taken out automatically by the database.")
    STATUS_FILTERS = ("All", "Waiting", "Dispensed")

    def __init__(self, prescription_repository, user, parent=None):
        self.prescription_repository = prescription_repository
        self.user = user
        self.prescriptions = []
        self.shown = []
        super().__init__(prescription_repository.database, parent)
        tools = QHBoxLayout()
        self.filter_box = QComboBox()
        self.filter_box.addItems(self.STATUS_FILTERS)
        self.filter_box.setAccessibleName("Show")
        self.filter_box.currentTextChanged.connect(lambda *ignored: self.show_rows(self.search_box.text()))
        self.dispense_button = QPushButton("Mark as dispensed")
        self.dispense_button.setObjectName("primaryButton")
        self.dispense_button.setToolTip("The medicine has been handed to the patient")
        self.dispense_button.clicked.connect(self.dispense)
        self.dispense_button.setVisible(user.can_dispense())     # polymorphism: each role answers
        tools.addWidget(QLabel("Show:"))
        tools.addWidget(self.filter_box)
        tools.addStretch()
        tools.addWidget(self.dispense_button)
        self.layout().insertLayout(1, tools)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.itemSelectionChanged.connect(self.update_buttons)
        if user.can_dispense():
            self.filter_box.setCurrentText("Waiting")             # the pharmacist's to-do list
        self.update_buttons()

    def fetch_rows(self):
        self.prescriptions = self.prescription_repository.get_all()
        return [self.row_for(prescription) for prescription in self.prescriptions]

    def row_for(self, prescription):
        details = prescription.details
        dispensed = ""
        if prescription.is_dispensed:
            dispensed = f"{details['dispensed_by']} ({details['dispensed_at']:%Y-%m-%d %H:%M})"
        return (f"{details['prescribed_at']:%Y-%m-%d %H:%M}", details["patient_name"],
                f"Dr. {details['doctor_name']}",
                f"{details['medicine_name']} {details.get('strength') or ''}".strip(),
                prescription.quantity, prescription.dosage, money(details["line_total"]),
                prescription.status, dispensed)

    def show_rows(self, text=""):
        """Overrides ReadOnlyPage.show_rows(): also filters by status and colours it."""
        text = (text or "").lower().strip()
        wanted = self.filter_box.currentText() if hasattr(self, "filter_box") else "All"
        self.shown = [prescription for prescription, row in zip(self.prescriptions, self.rows)
                      if (wanted == "All" or prescription.status == wanted)
                      and (not text or text in " ".join(str(value) for value in row).lower())]
        colours = style.colours()
        self.table.setRowCount(0)
        for prescription in self.shown:
            row_number = self.table.rowCount()
            self.table.insertRow(row_number)
            for column_number, value in enumerate(self.row_for(prescription)):
                cell = QTableWidgetItem("" if value is None else str(value))
                if column_number == 7:
                    cell.setForeground(QColor(colours["success"] if prescription.is_dispensed
                                              else colours["warning"]))
                self.table.setItem(row_number, column_number, cell)
        waiting = sum(1 for prescription in self.prescriptions if not prescription.is_dispensed)
        self.count_label.setText(f"Showing {len(self.shown)} of {len(self.prescriptions)}  ·  "
                                 f"{waiting} waiting to be dispensed")
        if hasattr(self, "dispense_button"):
            self.update_buttons()

    def selected_prescription(self):
        rows = self.table.selectionModel().selectedRows()
        return self.shown[rows[0].row()] if rows else None

    def update_buttons(self):
        prescription = self.selected_prescription()
        self.dispense_button.setEnabled(prescription is not None and not prescription.is_dispensed)

    def dispense(self):
        prescription = self.selected_prescription()
        if prescription is None:
            return
        details = prescription.details
        answer = QMessageBox.question(self, "Dispense medicine",
                                      f"Give {prescription.quantity} x {details['medicine_name']} "
                                      f"to {details['patient_name']}?\n\nHow to take: {prescription.dosage}")
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            self.prescription_repository.dispense(prescription.record_id)
        except DatabaseError as error:
            QMessageBox.warning(self, "Could not dispense", str(error))
            return
        self.load()
        self.status_message.emit(f"Dispensed {details['medicine_name']} to {details['patient_name']}.")