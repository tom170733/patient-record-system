"""Pharmacy: medicines in stock and the prescriptions given at visits."""
from .entity import Entity

MEDICINE_FORMS = ("Tablet", "Capsule", "Syrup", "Injection", "Cream", "Sachet", "Inhaler", "Drops")


class Medicine(Entity):
    def __init__(self, name, form, strength, unit_price, stock_quantity=0,
                 reorder_level=20, medicine_id=None):
        super().__init__(record_id=medicine_id)
        self.name = " ".join((name or "").split())
        self.form = form
        self.strength = (strength or "").strip()
        self.__unit_price = 0.0
        self.__stock_quantity = 0
        self.unit_price = unit_price
        self.stock_quantity = stock_quantity
        self.reorder_level = int(reorder_level)

    @property
    def unit_price(self):
        return self.__unit_price

    @unit_price.setter
    def unit_price(self, value):
        value = float(value)
        if value < 0:
            raise ValueError("The price cannot be negative.")
        self.__unit_price = round(value, 2)

    @property
    def stock_quantity(self):
        return self.__stock_quantity

    @stock_quantity.setter
    def stock_quantity(self, value):
        value = int(value)
        if value < 0:
            raise ValueError("Stock cannot be negative.")
        self.__stock_quantity = value

    @property
    def is_low_stock(self):
        """Read-only property: True when it is time to re-order."""
        return self.stock_quantity <= self.reorder_level

    def validate(self):
        if len(self.name) < 2:
            raise ValueError("Please enter the medicine name.")
        if self.form not in MEDICINE_FORMS:
            raise ValueError(f"Form must be one of {MEDICINE_FORMS}.")

    def summary(self):
        warning = "  LOW STOCK" if self.is_low_stock else ""
        return f"{self.name} {self.strength} ({self.form}) - {self.stock_quantity} in stock{warning}"

    def to_dictionary(self):
        return {"name": self.name, "form": self.form, "strength": self.strength,
                "unit_price": self.unit_price, "stock_quantity": self.stock_quantity,
                "reorder_level": self.reorder_level}

    @classmethod
    def from_dictionary(cls, data):
        return cls(data["name"], data["form"], data.get("strength") or "", data["unit_price"],
                   data["stock_quantity"], data["reorder_level"], data.get("medicine_id"))


class Prescription(Entity):
    def __init__(self, record_id, medicine_id, quantity, dosage, prescription_id=None):
        super().__init__(record_id=prescription_id)
        self.medical_record_id = int(record_id)
        self.medicine_id = int(medicine_id)
        self.quantity = int(quantity)
        self.dosage = (dosage or "").strip()
        # extra details filled in from the view v_prescriptions, for display
        self.details = {}
    @property
    def is_dispensed(self):
        """True once the pharmacist has handed the medicine to the patient."""
        return self.details.get("dispensed_at") is not None

    @property
    def status(self):
        return "Dispensed" if self.is_dispensed else "Waiting"
    def validate(self):
        if self.quantity <= 0:
            raise ValueError("Quantity must be more than 0.")
        if not self.dosage:
            raise ValueError("Please write how to take the medicine, e.g. 2 tablets three times a day.")

    def summary(self):
        name = self.details.get("medicine_name", f"medicine {self.medicine_id}")
        return f"{name} x{self.quantity} - {self.dosage}"

    def to_dictionary(self):
        return {"record_id": self.medical_record_id, "medicine_id": self.medicine_id,
                "quantity": self.quantity, "dosage": self.dosage}

    @classmethod
    def from_dictionary(cls, data):
        prescription = cls(data["record_id"], data.get("medicine_id", 0) or 0, data["quantity"],
                           data["dosage"], data.get("prescription_id"))
        prescription.details = dict(data)
        return prescription