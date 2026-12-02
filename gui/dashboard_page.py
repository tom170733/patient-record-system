"""Home page: today's numbers, two charts and lists that need attention.
What you see depends on your role (a doctor sees only their own appointments)."""
from datetime import datetime

from PyQt6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QHeaderView, QLabel, QTableWidget,
                             QTableWidgetItem, QVBoxLayout, QWidget, QAbstractItemView)
from PyQt6.QtCore import pyqtSignal

from database import DatabaseError
from models import money

from .charts import BarChart, ColumnChart


def panel(title):
    """A white rounded box with a title. Returns (box, layout inside it)."""
    box = QFrame()
    box.setObjectName("panel")
    layout = QVBoxLayout(box)
    layout.setContentsMargins(18, 14, 18, 16)
    heading = QLabel(title)
    heading.setObjectName("panelTitle")
    layout.addWidget(heading)
    return box, layout


def small_table(headings):
    table = QTableWidget(0, len(headings))
    table.setHorizontalHeaderLabels(headings)
    table.verticalHeader().setVisible(False)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
    table.setAlternatingRowColors(True)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    table.horizontalHeader().setSectionResizeMode(len(headings) - 1, QHeaderView.ResizeMode.Stretch)
    table.setMinimumHeight(170)
    return table


def fill_table(table, rows, empty_message=""):
    table.setRowCount(0)
    if not rows and empty_message:
        table.insertRow(0)
        table.setSpan(0, 0, 1, table.columnCount())
        table.setItem(0, 0, QTableWidgetItem(empty_message))
        return
    table.clearSpans()
    for row in rows:
        number = table.rowCount()
        table.insertRow(number)
        for column, value in enumerate(row):
            table.setItem(number, column, QTableWidgetItem(str(value)))


class SummaryCard(QFrame):
    def __init__(self, label, style_name="card"):
        super().__init__()
        self.setObjectName(style_name)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        self.number = QLabel("-")
        self.number.setObjectName("cardNumber")
        caption = QLabel(label)
        caption.setObjectName("cardLabel")
        layout.addWidget(self.number)
        layout.addWidget(caption)

    def set_value(self, value):
        self.number.setText(str(value))


class DashboardPage(QWidget):
    status_message = pyqtSignal(str)
    title = "Dashboard"
    column_headings = ()

    def __init__(self, report_repository, user, parent=None):
        super().__init__(parent)
        self.reports = report_repository
        self.user = user
        self.rows = []
        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        self.greeting = QLabel()
        self.greeting.setObjectName("greeting")
        layout.addWidget(self.greeting)

        cards = QHBoxLayout()
        cards.setSpacing(14)
        self.cards = {"patients": SummaryCard("Registered patients"),
                      "today": SummaryCard("Appointments today"),
                      "upcoming": SummaryCard("Upcoming appointments"),
                      "visits_30_days": SummaryCard("Visits in the last 30 days")}
        if user.can("view", "billing"):
            self.cards["unpaid"] = SummaryCard("Unpaid balance", "cardDanger")
        if user.can("view", "pharmacy"):
            self.cards["low_stock"] = SummaryCard("Medicines to re-order", "cardWarning")
        if user.can_dispense():
            self.cards["waiting_to_dispense"] = SummaryCard("Waiting to be dispensed", "cardWarning")
        for card in self.cards.values():
            cards.addWidget(card)
        layout.addLayout(cards)

        grid = QGridLayout()
        grid.setSpacing(16)
        visits_box, visits_layout = panel("Visits per day - last 14 days")
        self.visits_chart = ColumnChart()
        visits_layout.addWidget(self.visits_chart)
        wide = 1 if user.can_see_medical_details() else 2       # take the full width if alone
        grid.addWidget(visits_box, 0, 0, 1, wide)

        if user.can_see_medical_details():
            diagnoses_box, diagnoses_layout = panel("Most common diagnoses")
            self.diagnoses_chart = BarChart()
            diagnoses_layout.addWidget(self.diagnoses_chart)
            grid.addWidget(diagnoses_box, 0, 1)
        else:
            self.diagnoses_chart = None

        title = "My appointments today" if user.role == "Doctor" else "Today's appointments"
        today_box, today_layout = panel(title)
        self.today_table = small_table(("Time", "Patient", "Doctor", "Reason", "Status"))
        today_layout.addWidget(self.today_table)
        grid.addWidget(today_box, 1, 0, 1, 1 if user.can("view", "pharmacy") else 2)

        if user.can("view", "pharmacy"):
            stock_box, stock_layout = panel("Low stock - please re-order")
            self.stock_table = small_table(("Medicine", "Form", "In stock", "Re-order at"))
            stock_layout.addWidget(self.stock_table)
            grid.addWidget(stock_box, 1, 1)
        else:
            self.stock_table = None
        grid.setColumnStretch(0, 3)
        grid.setColumnStretch(1, 2)
        layout.addLayout(grid, 1)

    def refresh_choices(self):
        """Kept so every page has the same methods."""

    def load(self):
        hour = datetime.now().hour
        part_of_day = "morning" if hour < 12 else "afternoon" if hour < 17 else "evening"
        self.greeting.setText(f"Good {part_of_day}, {self.user.full_name}  ·  {datetime.now():%A %d %B %Y}")
        try:
            summary = self.reports.summary()
            for key, card in self.cards.items():
                card.set_value(money(summary[key]) if key == "unpaid" else summary[key])
            visits = self.reports.visits_per_day()
            self.visits_chart.set_data([f"{row['visit_day']:%d %b}" for row in visits],
                                       [row["visits"] for row in visits])
            if self.diagnoses_chart:
                diagnoses = self.reports.top_diagnoses()
                self.diagnoses_chart.set_data([row["diagnosis"] for row in diagnoses],
                                              [row["cases"] for row in diagnoses])
            doctor_id = self.user.doctor_id if self.user.role == "Doctor" else None
            fill_table(self.today_table, [(f"{row['start_time']:%H:%M}", row["patient_name"],
                                           f"Dr. {row['doctor_name']}", row["reason"], row["status"])
                                          for row in self.reports.todays_appointments(doctor_id)],
                       "No appointments booked for today.")
            if self.stock_table:
                fill_table(self.stock_table, [(f"{row['name']} {row['strength'] or ''}", row["form"],
                                               row["stock_quantity"], row["reorder_level"])
                                              for row in self.reports.low_stock()],
                           "All medicines are well stocked.")
        except DatabaseError as error:
            self.status_message.emit(str(error))