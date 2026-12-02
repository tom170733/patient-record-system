"""Patient profile: personal details, balance and full history, with Save as PDF."""
from html import escape

from PyQt6.QtWidgets import (QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QMessageBox,
                             QPushButton, QVBoxLayout)

from database import DatabaseError
from models import money

from . import style
from .dashboard_page import fill_table, small_table
from .icons import make_icon
from .pdf import page_html, save_html_as_pdf, table_html

MEDICAL_EVENTS = {"Visit", "Medicine"}       # hidden from staff who may not see medical details


class PatientProfileDialog(QDialog):
    def __init__(self, patient, report_repository, user, parent=None):
        super().__init__(parent)
        self.patient, self.reports, self.user = patient, report_repository, user
        self.setWindowTitle(f"Patient profile - {patient.full_name}")
        self.resize(940, 640)
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        top = QFrame()
        top.setObjectName("panel")
        top_layout = QHBoxLayout(top)
        top_layout.setContentsMargins(20, 16, 20, 16)
        initials = "".join(word[0] for word in patient.full_name.split()[:2]).upper()
        badge = QLabel(initials)
        badge.setFixedSize(64, 64)
        colours = style.colours()
        badge.setStyleSheet(f"background: {colours['primary']}; color: {colours['on_primary']};"
                            "border-radius: 32px; font-size: 20pt; font-weight: 700; qproperty-alignment: AlignCenter;")
        top_layout.addWidget(badge)
        details = QGridLayout()
        name = QLabel(patient.full_name)
        name.setObjectName("pageTitle")
        details.addWidget(name, 0, 0, 1, 4)
        facts = [("Patient ID", patient.record_id), ("Gender", patient.gender),
                 ("Date of birth", f"{patient.date_of_birth} (age {patient.age})"),
                 ("Blood group", patient.blood_group), ("Phone", patient.phone),
                 ("Address", patient.address or "-")]
        for index, (label, value) in enumerate(facts):
            caption = QLabel(label)
            caption.setObjectName("hint")
            details.addWidget(caption, 1 + index // 3 * 2, index % 3)
            details.addWidget(QLabel(str(value)), 2 + index // 3 * 2, index % 3)
        top_layout.addLayout(details, 1)
        self.balance_label = QLabel()
        self.balance_label.setObjectName("cardNumber")
        balance_box = QVBoxLayout()
        balance_caption = QLabel("Balance owed")
        balance_caption.setObjectName("hint")
        balance_box.addWidget(balance_caption)
        balance_box.addWidget(self.balance_label)
        top_layout.addLayout(balance_box)
        layout.addWidget(top)

        history_title = QLabel("History (newest first)")
        history_title.setObjectName("panelTitle")
        layout.addWidget(history_title)
        if not user.can_see_medical_details():
            note = QLabel("Diagnoses and medicines are hidden for your role (patient privacy).")
            note.setObjectName("hint")
            layout.addWidget(note)
        self.table = small_table(("Date", "Type", "Details", "Doctor"))
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table, 1)

        buttons = QHBoxLayout()
        buttons.addStretch()
        pdf_button = QPushButton("  Save summary as PDF")
        pdf_button.setIcon(make_icon("pdf", colours["on_primary"]))
        pdf_button.setObjectName("primaryButton")
        pdf_button.clicked.connect(self.save_pdf)
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.accept)
        buttons.addWidget(pdf_button)
        buttons.addWidget(close_button)
        layout.addLayout(buttons)
        self.load()

    def load(self):
        try:
            self.balance = self.reports.patient_balance(self.patient.record_id)
            rows = self.reports.patient_timeline(self.patient.record_id)
        except DatabaseError as error:
            QMessageBox.warning(self, "Could not load profile", str(error))
            self.balance, rows = 0, []
        self.balance_label.setText(money(self.balance))
        self.history = [(f"{row['happened_at']:%Y-%m-%d %H:%M}", row["event_type"], row["description"],
                         f"Dr. {row['doctor_name']}" if row["doctor_name"] else "")
                        for row in rows
                        if self.user.can_see_medical_details() or row["event_type"] not in MEDICAL_EVENTS]
        fill_table(self.table, self.history)

    def save_pdf(self):
        patient = self.patient
        body = (f"<h2 style='color:#0F5C6E;'>{escape(patient.full_name)}</h2>"
                + table_html(("Patient ID", "Gender", "Date of birth", "Blood group", "Phone"),
                             [(patient.record_id, patient.gender, f"{patient.date_of_birth} (age {patient.age})",
                               patient.blood_group, patient.phone)])
                + f"<p><b>Address:</b> {escape(patient.address or '-')}<br>"
                  f"<b>Balance owed:</b> {money(self.balance)}</p>"
                + "<h3>History</h3>" + table_html(("Date", "Type", "Details", "Doctor"), self.history))
        html = page_html("Patient summary", body, f"{self.user.full_name} ({self.user.role})")
        safe_name = patient.full_name.lower().replace(" ", "_")
        path = save_html_as_pdf(self, html, f"patient_{patient.record_id}_{safe_name}.pdf")
        if path:
            QMessageBox.information(self, "Saved", f"PDF saved to:\n{path}")