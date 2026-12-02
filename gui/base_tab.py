"""BaseTab: the shared screen layout used by all the record pages.

Left side: a form and the Add / Update / Delete / Clear buttons.
Right side: a search box and a table of records.

Each page (Patients, Doctors, ...) INHERITS from BaseTab and OVERRIDES
the "hook" methods below - that is polymorphism. (PyQt widgets cannot
also inherit from ABC, so the hooks raise NotImplementedError instead.)
"""
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QKeySequence
from PyQt6.QtWidgets import (QAbstractItemView, QComboBox, QFormLayout, QGridLayout,
                             QGroupBox, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                             QMessageBox, QPushButton, QTableWidget, QTableWidgetItem,
                             QVBoxLayout, QWidget)

from database import DatabaseError
from record_manager import RecordManager


class BaseTab(QWidget):
    status_message = pyqtSignal(str)      # sends messages to the window's status bar

    title = "Record"
    column_headings = ("ID",)

    def __init__(self, repository, parent=None):
        super().__init__(parent)
        self.repository = repository
        self.records = RecordManager(self.title)     # dictionary of objects in memory
        self.selected_id = None
        self.allow_add = self.allow_edit = self.allow_delete = True   # changed by set_permissions()
        self.build_layout()

    # ----- hook methods: every page overrides these -----
    def build_form(self, form):
        raise NotImplementedError

    def read_form(self):
        """Create a model object from what the user typed."""
        raise NotImplementedError

    def fill_form(self, record):
        raise NotImplementedError

    def clear_form(self):
        raise NotImplementedError

    def table_row(self, record):
        raise NotImplementedError

    def refresh_choices(self):
        """Pages with patient/doctor drop-down lists override this."""

    def row_colour(self, record):
        """Pages can override this to colour a row (e.g. low stock). None = normal colour."""
        return None

    # ----- what the logged-in user may do on this page -----
    def set_permissions(self, can_add, can_edit, can_delete):
        self.allow_add, self.allow_edit, self.allow_delete = can_add, can_edit, can_delete
        self.add_button.setVisible(can_add)
        self.update_button.setVisible(can_edit)
        self.delete_button.setVisible(can_delete)
        self.update_buttons()

    # ----- layout -----
    def build_layout(self):
        page = QHBoxLayout(self)

        left_side = QVBoxLayout()
        form_box = QGroupBox(f"{self.title} details")
        self.form = QFormLayout(form_box)
        self.build_form(self.form)
        left_side.addWidget(form_box)

        buttons = QGridLayout()
        self.add_button = self.make_button("&Add", "Save a new record (Ctrl+N)", self.add_record, "Ctrl+N")
        self.update_button = self.make_button("&Update", "Save changes to the selected record (Ctrl+S)",
                                              self.update_record, "Ctrl+S")
        self.delete_button = self.make_button("&Delete", "Delete the selected record (Delete key)",
                                              self.delete_record, "Delete")
        self.clear_button = self.make_button("&Clear", "Empty the form (Esc)", self.clear_all, "Esc")
        self.add_button.setObjectName("primaryButton")      # teal button (see style.py)
        self.delete_button.setObjectName("dangerButton")    # red button
        buttons.addWidget(self.add_button, 0, 0)
        buttons.addWidget(self.update_button, 0, 1)
        buttons.addWidget(self.delete_button, 1, 0)
        buttons.addWidget(self.clear_button, 1, 1)
        left_side.addLayout(buttons)
        left_side.addStretch()
        page.addLayout(left_side, 5)

        right_side = QVBoxLayout()
        search_row = QHBoxLayout()
        search_label = QLabel("&Search:")
        self.search_box = QLineEdit(placeholderText=f"Type to search {self.title.lower()}s...")
        self.search_box.setAccessibleName(f"Search {self.title.lower()}s")
        search_label.setBuddy(self.search_box)
        self.search_box.textChanged.connect(self.search)
        search_row.addWidget(search_label)
        search_row.addWidget(self.search_box)
        right_side.addLayout(search_row)

        self.table = QTableWidget(0, len(self.column_headings))
        self.table.setHorizontalHeaderLabels(self.column_headings)
        self.table.setAccessibleName(f"{self.title} list")
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.itemSelectionChanged.connect(self.row_selected)
        right_side.addWidget(self.table)
        self.count_label = QLabel()
        right_side.addWidget(self.count_label)
        page.addLayout(right_side, 6)

        self.clear_form()
        self.update_buttons()

    def make_button(self, text, tooltip, action, shortcut):
        button = QPushButton(text)
        button.setToolTip(tooltip)
        button.setAccessibleName(text.replace("&", ""))
        button.setShortcut(QKeySequence(shortcut))
        button.clicked.connect(action)
        return button

    def add_field(self, form, label_text, widget, help_text=""):
        """Add a labelled field; screen readers can read the label."""
        label = QLabel(label_text)
        label.setBuddy(widget)
        widget.setAccessibleName(label_text.replace("&", "").rstrip(" *"))
        if help_text:
            widget.setToolTip(help_text)
        form.addRow(label, widget)
        return widget

    @staticmethod
    def drop_down(choices):
        box = QComboBox()
        box.addItems(choices)
        return box

    @staticmethod
    def choose_value(drop_down_box, value):
        position = drop_down_box.findData(value)
        drop_down_box.setCurrentIndex(max(position, 0))

    # ----- loading and showing data -----
    def load(self):
        try:
            self.records.replace_all(self.repository.get_all())
        except DatabaseError as error:
            self.show_error(error)
            return
        self.search(self.search_box.text())

    def show_records(self, record_list):
        self.table.setRowCount(0)
        for record in record_list:
            row_number = self.table.rowCount()
            self.table.insertRow(row_number)
            colour = self.row_colour(record)
            for column_number, value in enumerate(self.table_row(record)):
                cell = QTableWidgetItem("" if value is None else str(value))
                if colour:
                    cell.setForeground(QColor(colour))
                if column_number == 0:
                    cell.setData(Qt.ItemDataRole.UserRole, record.record_id)
                self.table.setItem(row_number, column_number, cell)
        self.count_label.setText(f"Showing {len(record_list)} of {len(self.records)}")

    # ----- button actions -----
    def add_record(self):
        try:
            record = self.read_form()
            self.repository.add(record)
        except (ValueError, DatabaseError) as error:
            self.show_error(error)
            return
        self.load()
        self.clear_all()
        self.status_message.emit(f"Saved: {record.summary()}")

    def update_record(self):
        if self.selected_id is None:
            return
        try:
            record = self.read_form()
            record.record_id = self.selected_id
            self.repository.update(record)
        except (ValueError, DatabaseError) as error:
            self.show_error(error)
            return
        self.load()
        self.status_message.emit(f"{self.title} {self.selected_id} updated.")

    def delete_record(self):
        if self.selected_id is None:
            return
        record = self.records.get(self.selected_id)
        answer = QMessageBox.question(self, f"Delete {self.title.lower()}",
                                      f"Delete this {self.title.lower()}?\n\n{record.summary()}\n\n"
                                      "This cannot be undone.")
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            self.repository.delete(self.selected_id)
        except DatabaseError as error:
            self.show_error(error)
            return
        self.clear_all()
        self.load()
        self.status_message.emit(f"{self.title} deleted.")

    def clear_all(self):
        self.table.clearSelection()
        self.selected_id = None
        self.clear_form()
        self.update_buttons()

    def row_selected(self):
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            return
        record_id = self.table.item(selected_rows[0].row(), 0).data(Qt.ItemDataRole.UserRole)
        record = self.records.get(record_id)
        if record:
            self.selected_id = record_id
            self.fill_form(record)
            self.update_buttons()

    def search(self, text):
        self.show_records(self.records.search(text) if text else self.records.all_records())

    def update_buttons(self):
        something_selected = self.selected_id is not None
        self.add_button.setEnabled(self.allow_add)
        self.update_button.setEnabled(something_selected and self.allow_edit)
        self.delete_button.setEnabled(something_selected and self.allow_delete)

    def show_error(self, error):
        QMessageBox.warning(self, "Please check", str(error))


class PeopleChoicesMixin:
    """Fills the Patient and Doctor drop-down lists from the database.
    Used together with BaseTab: another example of MULTIPLE inheritance."""

    def fill_people_choices(self, patient_box, doctor_box, patient_repository, doctor_repository):
        for drop_down_box, repository in ((patient_box, patient_repository),
                                          (doctor_box, doctor_repository)):
            current_choice = drop_down_box.currentData()
            drop_down_box.clear()
            try:
                people = repository.get_all()
            except DatabaseError:
                people = []
            for person in people:
                drop_down_box.addItem(f"{person.full_name} ({person.record_id})", person.record_id)
            self.choose_value(drop_down_box, current_choice)