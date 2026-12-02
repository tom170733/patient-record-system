"""Billing: invoices for visits, payments (Cash, Orange Money, Afrimoney...) and invoice PDFs."""
from html import escape

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (QAbstractItemView, QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox,
                             QFormLayout, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMessageBox,
                             QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)
from PyQt6.QtGui import QColor

from database import DatabaseError
from models import PAYMENT_METHODS, Payment, money

from . import style
from .dashboard_page import SummaryCard
from .pdf import page_html, save_html_as_pdf, table_html

STATUS_FILTERS = ("All invoices", "Unpaid", "Part paid", "Paid")


class BillVisitDialog(QDialog):
    """Choose a visit that has no invoice yet and set the consultation fee."""

    def __init__(self, visits, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Bill a visit")
        self.setMinimumWidth(560)
        form = QFormLayout(self)
        self.visit_box = QComboBox()
        for visit in visits:
            self.visit_box.addItem(f"{visit['visit_date']}  ·  {visit['patient_name']}  ·  "
                                   f"medicines {money(visit['medicines_total'])}", visit["record_id"])
        self.fee_box = QDoubleSpinBox()
        self.fee_box.setPrefix("Le ")
        self.fee_box.setMaximum(1_000_000)
        self.fee_box.setValue(100)
        form.addRow("&Visit", self.visit_box)
        form.addRow("&Consultation fee", self.fee_box)
        note = QLabel("Medicines prescribed in this visit are added automatically by the database.")
        note.setObjectName("hint")
        form.addRow(note)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)


class PaymentDialog(QDialog):
    def __init__(self, invoice, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Record payment - invoice {invoice.record_id}")
        self.setMinimumWidth(460)
        form = QFormLayout(self)
        form.addRow(QLabel(f"<b>{escape(invoice.patient_name)}</b> - balance {money(invoice.balance)}"))
        self.amount_box = QDoubleSpinBox()
        self.amount_box.setPrefix("Le ")
        self.amount_box.setMaximum(1_000_000)
        self.amount_box.setValue(invoice.balance)
        self.method_box = QComboBox()
        self.method_box.addItems(PAYMENT_METHODS)
        self.reference_box = QLineEdit(placeholderText="e.g. Orange Money transaction ID (optional)")
        form.addRow("&Amount", self.amount_box)
        form.addRow("&Method", self.method_box)
        form.addRow("&Reference", self.reference_box)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)


class BillingPage(QWidget):
    status_message = pyqtSignal(str)
    title = "Invoice"
    column_headings = ("Invoice", "Date", "Patient", "Diagnosis", "Consultation", "Medicines",
                       "Total", "Paid", "Balance", "Status")

    def __init__(self, invoice_repository, user, parent=None):
        super().__init__(parent)
        self.invoices = invoice_repository
        self.user = user
        self.all_invoices = []
        self.rows = []
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        cards = QHBoxLayout()
        self.billed_card = SummaryCard("Total billed")
        self.paid_card = SummaryCard("Total received")
        self.owed_card = SummaryCard("Still owed", "cardDanger")
        for card in (self.billed_card, self.paid_card, self.owed_card):
            cards.addWidget(card)
        layout.addLayout(cards)

        tools = QHBoxLayout()
        self.filter_box = QComboBox()
        self.filter_box.addItems(STATUS_FILTERS)
        self.filter_box.currentTextChanged.connect(self.show_invoices)
        self.search_box = QLineEdit(placeholderText="Search patient or invoice number...")
        self.search_box.textChanged.connect(self.show_invoices)
        self.bill_button = QPushButton("Bill a visit...")
        self.bill_button.setObjectName("primaryButton")
        self.bill_button.clicked.connect(self.bill_visit)
        self.pay_button = QPushButton("Record payment...")
        self.pay_button.clicked.connect(self.record_payment)
        self.pdf_button = QPushButton("Invoice PDF...")
        self.pdf_button.clicked.connect(self.save_invoice_pdf)
        tools.addWidget(self.filter_box)
        tools.addWidget(self.search_box, 1)
        for button in (self.bill_button, self.pay_button, self.pdf_button):
            tools.addWidget(button)
        layout.addLayout(tools)

        self.table = QTableWidget(0, len(self.column_headings))
        self.table.setHorizontalHeaderLabels(self.column_headings)
        self.table.setAccessibleName("Invoices")
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.itemSelectionChanged.connect(self.update_buttons)
        layout.addWidget(self.table, 1)
        self.update_buttons()

    def refresh_choices(self):
        """Kept so every page has the same methods."""

    def load(self):
        try:
            self.all_invoices = self.invoices.get_all()
        except DatabaseError as error:
            self.status_message.emit(str(error))
            return
        self.billed_card.set_value(money(sum(i.total_amount for i in self.all_invoices)))
        self.paid_card.set_value(money(sum(i.amount_paid for i in self.all_invoices)))
        self.owed_card.set_value(money(sum(i.balance for i in self.all_invoices)))
        self.show_invoices()

    def row_for(self, invoice):
        diagnosis = invoice.diagnosis if self.user.can_see_medical_details() else "(private)"
        return (invoice.record_id, f"{invoice.issued_on}", invoice.patient_name, diagnosis,
                money(invoice.consultation_fee), money(invoice.medicines_total), money(invoice.total_amount),
                money(invoice.amount_paid), money(invoice.balance), invoice.status)

    def show_invoices(self, *ignored):
        wanted = self.filter_box.currentText()
        text = self.search_box.text().lower().strip()
        self.shown = [invoice for invoice in self.all_invoices
                      if (wanted == STATUS_FILTERS[0] or invoice.status == wanted)
                      and (not text or text in invoice.patient_name.lower() or text == str(invoice.record_id))]
        self.rows = [self.row_for(invoice) for invoice in self.shown]
        colours = style.colours()
        status_colour = {"Paid": colours["success"], "Part paid": colours["warning"], "Unpaid": colours["danger"]}
        self.table.setRowCount(0)
        for invoice, row in zip(self.shown, self.rows):
            number = self.table.rowCount()
            self.table.insertRow(number)
            for column, value in enumerate(row):
                cell = QTableWidgetItem(str(value))
                if column == len(row) - 1:
                    cell.setForeground(QColor(status_colour[invoice.status]))
                self.table.setItem(number, column, cell)
        self.update_buttons()

    def selected_invoice(self):
        rows = self.table.selectionModel().selectedRows() if self.table.selectionModel() else []
        return self.shown[rows[0].row()] if rows else None

    def update_buttons(self):
        invoice = self.selected_invoice() if hasattr(self, "shown") else None
        self.pay_button.setEnabled(invoice is not None and invoice.balance > 0)
        self.pdf_button.setEnabled(invoice is not None)

    def bill_visit(self):
        try:
            visits = self.invoices.visits_without_invoice()
        except DatabaseError as error:
            QMessageBox.warning(self, "Billing", str(error))
            return
        if not visits:
            QMessageBox.information(self, "Billing", "Every visit already has an invoice.")
            return
        dialog = BillVisitDialog(visits, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            invoice_id = self.invoices.create_for_visit(dialog.visit_box.currentData(), dialog.fee_box.value())
        except DatabaseError as error:
            QMessageBox.warning(self, "Could not create invoice", str(error))
            return
        self.load()
        self.status_message.emit(f"Invoice {invoice_id} created.")

    def record_payment(self):
        invoice = self.selected_invoice()
        if not invoice:
            return
        dialog = PaymentDialog(invoice, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            self.invoices.record_payment(Payment(invoice.record_id, dialog.amount_box.value(),
                                                 dialog.method_box.currentText(), dialog.reference_box.text()))
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "Payment refused", str(error))
            return
        self.load()
        self.status_message.emit(f"Payment saved for invoice {invoice.record_id}.")

    def invoice_html(self, invoice):
        payments = self.invoices.payments_for(invoice.record_id)
        lines = [("Consultation", money(invoice.consultation_fee)),
                 ("Medicines", money(invoice.medicines_total)),
                 ("TOTAL", money(invoice.total_amount))]
        body = (f"<h2 style='color:#0F5C6E;'>Invoice No. {invoice.record_id}</h2>"
                f"<p><b>Patient:</b> {escape(invoice.patient_name)}<br><b>Date:</b> {invoice.issued_on}</p>"
                + table_html(("Item", "Amount"), lines)
                + "<h3>Payments</h3>"
                + table_html(("Date", "Method", "Reference", "Amount"),
                             [(f"{p['paid_at']:%Y-%m-%d %H:%M}", p["method"], p["reference"] or "",
                               money(p["amount"])) for p in payments] or [("-", "-", "-", "-")])
                + f"<h3>Balance due: {money(invoice.balance)}  ({invoice.status})</h3>"
                + "<p>Thank you. Payments accepted: Cash, Orange Money, Afrimoney, bank transfer, card, insurance.</p>")
        return page_html("Invoice", body, f"{self.user.full_name} ({self.user.role})")

    def save_invoice_pdf(self):
        invoice = self.selected_invoice()
        if not invoice:
            return
        path = save_html_as_pdf(self, self.invoice_html(invoice), f"invoice_{invoice.record_id}.pdf")
        if path:
            self.status_message.emit(f"Invoice saved to {path}")