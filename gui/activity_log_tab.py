"""Activity log: shows the audit_log table, which our database TRIGGERS fill
automatically every time a row is added, changed or deleted."""
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (QAbstractItemView, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                             QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from database import DatabaseError

ACTION_WORDS = {"INSERT": "Added", "UPDATE": "Changed", "DELETE": "Deleted"}
TABLE_WORDS = {"patients": "Patient", "doctors": "Doctor",
               "appointments": "Appointment", "medical_records": "Medical record",
               "staff_users": "Staff account", "medicines": "Medicine",
               "prescriptions": "Prescription", "invoices": "Invoice", "payments": "Payment"}
HIDDEN_FIELDS = {"created_at", "patient_id", "doctor_id", "appointment_id", "record_id",
                 "user_id", "medicine_id", "prescription_id", "invoice_id", "payment_id",
                 "last_login", "total_amount"}


def describe_change(row):
    """Turn the old and new values into one short sentence."""
    old, new = row["old_data"] or {}, row["new_data"] or {}
    if row["operation"] == "UPDATE":
        changed = [key for key in new if key not in HIDDEN_FIELDS and new.get(key) != old.get(key)]
        if not changed:
            return "No visible change"
        return "; ".join(f"{key.replace('_', ' ')}: {old.get(key)} -> {new.get(key)}" for key in changed)
    values = new or old
    if row["table_name"] == "payments":
        return f"Le {values.get('amount')} by {values.get('method')}"
    if row["table_name"] == "invoices":
        return f"Le {values.get('total_amount')}"
    for key in ("full_name", "name", "diagnosis", "reason", "dosage"):
        if values.get(key):
            return str(values[key])
    return ""


class ActivityLogTab(QWidget):
    status_message = pyqtSignal(str)
    title = "Activity"
    column_headings = ("When", "What", "Action", "ID", "By", "Details")

    def __init__(self, database, parent=None):
        super().__init__(parent)
        self.database = database
        self.rows = []
        layout = QVBoxLayout(self)

        explanation = QLabel("Every change is recorded automatically by the database "
                             "(audit trigger). Newest first.")
        explanation.setObjectName("cardLabel")
        layout.addWidget(explanation)

        search_row = QHBoxLayout()
        search_label = QLabel("&Search:")
        self.search_box = QLineEdit(placeholderText="e.g. Patient, Deleted, Aminata...")
        search_label.setBuddy(self.search_box)
        self.search_box.textChanged.connect(self.show_rows)
        search_row.addWidget(search_label)
        search_row.addWidget(self.search_box)
        layout.addLayout(search_row)

        self.table = QTableWidget(0, len(self.column_headings))
        self.table.setHorizontalHeaderLabels(self.column_headings)
        self.table.setAccessibleName("Activity log")
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)
        self.count_label = QLabel()
        layout.addWidget(self.count_label)

    def refresh_choices(self):
        """Nothing to refresh here (kept so every page has the same methods)."""

    def load(self):
        try:
            records = self.database.run(
                "SELECT changed_at, table_name, operation, record_id, changed_by, old_data, new_data "
                "FROM audit_log ORDER BY audit_id DESC LIMIT 300", fetch="all")
        except DatabaseError as error:
            self.count_label.setText(str(error))
            return
        self.rows = [(f"{row['changed_at']:%Y-%m-%d %H:%M:%S}",
                      TABLE_WORDS.get(row["table_name"], row["table_name"]),
                      ACTION_WORDS.get(row["operation"], row["operation"]),
                      row["record_id"], row["changed_by"], describe_change(row))
                     for row in records]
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
                self.table.setItem(row_number, column_number, QTableWidgetItem(str(value)))
        self.count_label.setText(f"Showing {len(matching)} of {len(self.rows)} recent changes")