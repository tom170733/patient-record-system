"""PhoneInput: a country-code drop-down + a box for the number.

It behaves like one text box: text() gives "+232 76 123456",
setText("+232 76 123456") fills both parts.
"""
from PyQt6.QtCore import QRegularExpression
from PyQt6.QtGui import QRegularExpressionValidator
from PyQt6.QtWidgets import QComboBox, QHBoxLayout, QLineEdit, QWidget

# (country, code) - a tuple of tuples: fixed values that never change
COUNTRY_CODES = (
    ("Sierra Leone", "+232"),
    ("Guinea", "+224"),
    ("Liberia", "+231"),
    ("Ghana", "+233"),
    ("Nigeria", "+234"),
    ("Gambia", "+220"),
    ("Senegal", "+221"),
    ("Côte d'Ivoire", "+225"),
    ("Kenya", "+254"),
    ("South Africa", "+27"),
    ("UK", "+44"),
    ("USA / Canada", "+1"),
    ("China", "+86"),
    ("India", "+91"),
)


class PhoneInput(QWidget):
    def __init__(self, sample_number="76 123 456"):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        self.code_box = QComboBox()
        for country, code in COUNTRY_CODES:
            self.code_box.addItem(f"{code} {country}", code)
        self.code_box.setToolTip("Country code")
        self.code_box.setAccessibleName("Country code")
        self.code_box.setFixedWidth(215)

        self.number_box = QLineEdit()
        self.number_box.setPlaceholderText(f"e.g. {sample_number}")
        self.number_box.setToolTip("Phone number without the country code")
        self.number_box.setMinimumWidth(140)
        # only digits and spaces can be typed
        self.number_box.setValidator(QRegularExpressionValidator(QRegularExpression(r"[0-9 ]{0,15}")))

        layout.addWidget(self.code_box)
        layout.addWidget(self.number_box, 1)

    def text(self):
        number = self.number_box.text().strip()
        if not number:
            return ""
        return f"{self.code_box.currentData()} {number}"

    def setText(self, full_number):
        """Split '+232 76 123456' into the code (+232) and the number (76 123456)."""
        full_number = (full_number or "").strip()
        self.code_box.setCurrentIndex(0)
        if full_number.startswith("+"):
            # try the longest codes first, so +231 is not mistaken for +23...
            for country, code in sorted(COUNTRY_CODES, key=lambda pair: -len(pair[1])):
                if full_number.startswith(code):
                    self.code_box.setCurrentIndex(self.code_box.findData(code))
                    full_number = full_number[len(code):].strip()
                    break
        self.number_box.setText(full_number)

    def clear(self):
        self.code_box.setCurrentIndex(0)
        self.number_box.clear()