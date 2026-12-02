"""Pharmacy page: the medicines in stock. Low-stock medicines are shown in colour."""
from PyQt6.QtWidgets import QDoubleSpinBox, QSpinBox

from models import MEDICINE_FORMS, Medicine, money

from . import style
from .base_tab import BaseTab
from .tabs import text_box


class MedicinesTab(BaseTab):
    title = "Medicine"
    column_headings = ("ID", "Medicine", "Strength", "Form", "Price", "In stock", "Re-order at", "Status")

    def build_form(self, form):
        self.name_box = self.add_field(form, "&Medicine name *", text_box("e.g. Paracetamol"))
        self.form_box = self.add_field(form, "&Form *", self.drop_down(MEDICINE_FORMS))
        self.strength_box = self.add_field(form, "S&trength", text_box("e.g. 500 mg"))
        self.price_box = QDoubleSpinBox()
        self.price_box.setPrefix("Le ")
        self.price_box.setMaximum(1_000_000)
        self.price_box.setDecimals(2)
        self.add_field(form, "&Price per unit *", self.price_box, "Price of ONE tablet, bottle, tube...")
        self.stock_box = QSpinBox()
        self.stock_box.setMaximum(10_000_000)
        self.add_field(form, "&In stock *", self.stock_box, "How many units are on the shelf now")
        self.reorder_box = QSpinBox()
        self.reorder_box.setMaximum(1_000_000)
        self.add_field(form, "&Re-order at", self.reorder_box,
                       "When the stock falls to this number, the medicine is marked LOW STOCK")

    def read_form(self):
        return Medicine(self.name_box.text(), self.form_box.currentText(), self.strength_box.text(),
                        self.price_box.value(), self.stock_box.value(), self.reorder_box.value())

    def fill_form(self, medicine):
        self.name_box.setText(medicine.name)
        self.form_box.setCurrentText(medicine.form)
        self.strength_box.setText(medicine.strength)
        self.price_box.setValue(medicine.unit_price)
        self.stock_box.setValue(medicine.stock_quantity)
        self.reorder_box.setValue(medicine.reorder_level)

    def clear_form(self):
        self.name_box.clear()
        self.strength_box.clear()
        self.form_box.setCurrentIndex(0)
        self.price_box.setValue(0)
        self.stock_box.setValue(0)
        self.reorder_box.setValue(20)

    def table_row(self, medicine):
        status = "LOW STOCK - re-order" if medicine.is_low_stock else "OK"
        return (medicine.record_id, medicine.name, medicine.strength, medicine.form,
                money(medicine.unit_price), medicine.stock_quantity, medicine.reorder_level, status)

    def row_colour(self, medicine):
        """Overrides BaseTab.row_colour(): low-stock medicines stand out."""
        return style.colours()["warning"] if medicine.is_low_stock else None