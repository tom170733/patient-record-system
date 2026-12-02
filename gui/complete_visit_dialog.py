"""A small window that asks for the diagnosis when a visit is completed."""
from PyQt6.QtWidgets import (QDialog, QDialogButtonBox, QFormLayout, QLabel, QLineEdit,
                             QMessageBox, QPlainTextEdit, QVBoxLayout)


class CompleteVisitDialog(QDialog):
    def __init__(self, appointment, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Complete visit")
        self.setMinimumWidth(480)
        layout = QVBoxLayout(self)

        about = QLabel(f"<b>{appointment.patient_name}</b> with Dr. {appointment.doctor_name}<br>"
                       f"{appointment.scheduled_at:%A %d %B %Y, %H:%M} - {appointment.reason}")
        layout.addWidget(about)

        form = QFormLayout()
        self.diagnosis_box = QLineEdit()
        self.diagnosis_box.setPlaceholderText("e.g. Malaria (uncomplicated)")
        self.treatment_box = QPlainTextEdit()
        self.treatment_box.setPlaceholderText("e.g. ACT course, 3 days")
        self.treatment_box.setFixedHeight(70)
        self.notes_box = QPlainTextEdit()
        self.notes_box.setPlaceholderText("e.g. Return if the fever continues")
        self.notes_box.setFixedHeight(70)
        form.addRow("Diagnosis *", self.diagnosis_box)
        form.addRow("Treatment", self.treatment_box)
        form.addRow("Notes", self.notes_box)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save |
                                   QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Save).setText("Complete visit")
        buttons.button(QDialogButtonBox.StandardButton.Save).setObjectName("primaryButton")
        buttons.accepted.connect(self.check_and_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def check_and_accept(self):
        if not self.diagnosis_box.text().strip():
            QMessageBox.warning(self, "Please check", "Please type the diagnosis.")
            return
        self.accept()

    def answers(self):
        return (self.diagnosis_box.text().strip(),
                self.treatment_box.toPlainText().strip(),
                self.notes_box.toPlainText().strip())