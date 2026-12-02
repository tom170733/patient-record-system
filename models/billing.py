"""Billing: invoices and payments, in New Leones (Le)."""
from .entity import Entity

PAYMENT_METHODS = ("Cash", "Orange Money", "Afrimoney", "Bank transfer", "Card", "Insurance")


def money(amount):
    """Format an amount like 'Le 1,250.00'."""
    return f"Le {float(amount):,.2f}"


class Invoice(Entity):
    """Read from the view v_invoice_balances (totals are calculated by PostgreSQL)."""

    def __init__(self, patient_id, patient_name, total_amount, amount_paid, issued_on,
                 consultation_fee=0, medicines_total=0, medical_record_id=None,
                 diagnosis="", invoice_id=None):
        super().__init__(record_id=invoice_id)
        self.patient_id = patient_id
        self.patient_name = patient_name
        self.total_amount = float(total_amount)
        self.amount_paid = float(amount_paid)
        self.issued_on = issued_on
        self.consultation_fee = float(consultation_fee)
        self.medicines_total = float(medicines_total)
        self.medical_record_id = medical_record_id
        self.diagnosis = diagnosis or ""

    @property
    def balance(self):
        return round(self.total_amount - self.amount_paid, 2)

    @property
    def status(self):
        if self.amount_paid <= 0:
            return "Unpaid"
        return "Paid" if self.balance <= 0 else "Part paid"

    def validate(self):
        if self.total_amount < 0:
            raise ValueError("An invoice total cannot be negative.")

    def summary(self):
        return (f"Invoice {self.record_id} - {self.patient_name}: {money(self.total_amount)} "
                f"({self.status}, balance {money(self.balance)})")

    def to_dictionary(self):
        return {"patient_id": self.patient_id, "record_id": self.medical_record_id,
                "consultation_fee": self.consultation_fee, "medicines_total": self.medicines_total}

    @classmethod
    def from_dictionary(cls, data):
        return cls(data["patient_id"], data["patient_name"], data["total_amount"],
                   data["amount_paid"], data["issued_on"], data["consultation_fee"],
                   data["medicines_total"], data.get("record_id"), data.get("diagnosis"),
                   data.get("invoice_id"))


class Payment(Entity):
    def __init__(self, invoice_id, amount, method, reference="", payment_id=None):
        super().__init__(record_id=payment_id)
        self.invoice_id = int(invoice_id)
        self.amount = round(float(amount), 2)
        self.method = method
        self.reference = (reference or "").strip()

    def validate(self):
        if self.amount <= 0:
            raise ValueError("The payment amount must be more than 0.")
        if self.method not in PAYMENT_METHODS:
            raise ValueError(f"Payment method must be one of {PAYMENT_METHODS}.")

    def summary(self):
        return f"Payment of {money(self.amount)} by {self.method}"

    def to_dictionary(self):
        return {"invoice_id": self.invoice_id, "amount": self.amount,
                "method": self.method, "reference": self.reference}