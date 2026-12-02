"""The main window: a hospital-style sidebar, a top bar and one page per department.
Which pages and buttons you see depends on your role (polymorphism: user.allowed_pages())."""
import csv

from PyQt6.QtCore import QSettings, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtWidgets import (QApplication, QButtonGroup, QFileDialog, QFrame, QHBoxLayout, QLabel, QMainWindow,
                             QMessageBox, QPushButton, QStackedWidget, QVBoxLayout, QWidget)

from database import (AppointmentRepository, DoctorRepository, InvoiceRepository, MedicalRecordRepository,
                      MedicineRepository, PatientRepository, PrescriptionRepository, ReportRepository,
                      StaffUserRepository)
from models import ALL_PAGES

from . import style
from .activity_log_tab import ActivityLogTab
from .base_tab import BaseTab
from .billing_page import BillingPage
from .dashboard_page import DashboardPage
from .icons import make_icon
from .login_dialog import logo_pixmap
from .patient_profile_dialog import PatientProfileDialog
from .pharmacy_tab import MedicinesTab
from .prescribe_dialog import PrescribeDialog
from .read_only_page import PrescriptionsPage
from .staff_tab import StaffTab
from .tabs import AppointmentsTab, DoctorsTab, MedicalRecordsTab, PatientsTab

PAGE_TITLES = dict(ALL_PAGES)
PAGE_SUBTITLES = {
    "dashboard": "Today at a glance",
    "patients": "Register patients and open their full profile",
    "doctors": "Medical staff and their specialisations",
    "appointments": "Book, reschedule and complete visits",
    "records": "Diagnoses, treatments and prescriptions",
    "prescriptions": "Every medicine given to patients",
    "pharmacy": "Medicines, prices and stock levels",
    "billing": "Invoices and payments in New Leones",
    "staff": "Who can sign in, and what they can do",
    "activity": "Every change, who made it and when (audit trail)",
}
SECTIONS = (("CLINICAL", ("dashboard", "patients", "doctors", "appointments", "records")),
            ("PHARMACY", ("prescriptions", "pharmacy")),
            ("FINANCE", ("billing",)),
            ("ADMINISTRATION", ("staff", "activity")))


class MainWindow(QMainWindow):
    logged_out = pyqtSignal()           # main.py shows the sign-in window again

    def __init__(self, database, user):
        super().__init__()
        self.database = database
        self.user = user
        self.signing_out = False
        self.settings = QSettings("PatientRecordSystem", "HospitalEdition")
        style.set_theme(self.settings.value("theme", "light"))
        self.setWindowTitle(f"Patient Record System - {user.full_name} ({user.role})")
        self.resize(1400, 840)

        repositories = {
            "patients": PatientRepository(database), "doctors": DoctorRepository(database),
            "appointments": AppointmentRepository(database), "records": MedicalRecordRepository(database),
            "medicines": MedicineRepository(database), "prescriptions": PrescriptionRepository(database),
            "invoices": InvoiceRepository(database), "staff": StaffUserRepository(database),
        }
        self.repositories = repositories
        self.reports = ReportRepository(database)
        self.pages = {}
        self.page_stack = QStackedWidget()
        for key in user.allowed_pages():
            page = self.create_page(key)
            if isinstance(page, BaseTab):
                page.set_permissions(user.can("add", key), user.can("edit", key), user.can("delete", key))
            page.status_message.connect(self.show_status)
            self.pages[key] = page
            self.page_stack.addWidget(page)

        if "appointments" in self.pages and not user.can_see_medical_details():
            self.pages["appointments"].complete_button.setVisible(False)   # only doctors write diagnoses

        central = QWidget()
        outer = QHBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        outer.addWidget(self.build_sidebar())
        right_side = QVBoxLayout()
        right_side.setContentsMargins(0, 0, 0, 0)
        right_side.setSpacing(0)
        right_side.addWidget(self.build_top_bar())
        page_holder = QWidget()
        holder_layout = QVBoxLayout(page_holder)
        holder_layout.setContentsMargins(22, 18, 22, 12)
        holder_layout.addWidget(self.page_stack)
        right_side.addWidget(page_holder, 1)
        outer.addLayout(right_side, 1)
        self.setCentralWidget(central)
        self.build_menu()
        self.apply_theme()
        self.open_page(user.allowed_pages()[0])
        self.show_status(f"Signed in as {user.full_name} ({user.role}).")

    # ----- building the window -----
    def create_page(self, key):
        r = self.repositories
        if key == "dashboard":
            return DashboardPage(self.reports, self.user)
        if key == "patients":
            page = PatientsTab(r["patients"])
            page.open_profile_requested.connect(self.open_patient_profile)
            return page
        if key == "doctors":
            return DoctorsTab(r["doctors"])
        if key == "appointments":
            page = AppointmentsTab(r["appointments"], r["patients"], r["doctors"])
            page.visit_completed.connect(self.offer_prescription)
            return page
        if key == "records":
            page = MedicalRecordsTab(r["records"], r["patients"], r["doctors"])
            page.prescribe_requested.connect(self.open_prescribe)
            return page
        if key == "prescriptions":
            return PrescriptionsPage(r["prescriptions"], self.user)
        if key == "pharmacy":
            return MedicinesTab(r["medicines"])
        if key == "billing":
            return BillingPage(r["invoices"], self.user)
        if key == "staff":
            return StaffTab(r["staff"], r["doctors"], self.user)
        if key == "activity":
            return ActivityLogTab(self.database)
        raise ValueError(f"Unknown page {key}")

    def build_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(250)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 18, 0, 16)
        layout.setSpacing(2)

        brand = QHBoxLayout()
        brand.setContentsMargins(18, 0, 18, 10)
        logo = QLabel()
        logo.setPixmap(logo_pixmap(38))
        names = QVBoxLayout()
        names.setSpacing(0)
        name = QLabel("Patient Record")
        name.setObjectName("brandName")
        tag = QLabel("Hospital edition")
        tag.setObjectName("brandTag")
        names.addWidget(name)
        names.addWidget(tag)
        brand.addWidget(logo)
        brand.addLayout(names, 1)
        layout.addLayout(brand)

        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        self.nav_buttons = {}
        for section, keys in SECTIONS:
            visible = [key for key in keys if key in self.pages]
            if not visible:
                continue
            label = QLabel(section)
            label.setObjectName("sectionLabel")
            layout.addWidget(label)
            for key in visible:
                button = QPushButton("  " + PAGE_TITLES[key])
                button.setObjectName("navButton")
                button.setCheckable(True)
                button.setIconSize(QSize(18, 18))
                button.setCursor(Qt.CursorShape.PointingHandCursor)
                button.setAccessibleName(PAGE_TITLES[key])
                button.clicked.connect(lambda checked, page_key=key: self.open_page(page_key))
                self.nav_group.addButton(button)
                self.nav_buttons[key] = button
                layout.addWidget(button)
        layout.addStretch()

        user_box = QFrame()
        user_box.setObjectName("userBox")
        user_layout = QVBoxLayout(user_box)
        user_layout.setContentsMargins(14, 10, 14, 10)
        user_name = QLabel(self.user.full_name)
        user_name.setObjectName("userName")
        user_role = QLabel(f"{self.user.role}  ·  @{self.user.username}")
        user_role.setObjectName("userRole")
        user_layout.addWidget(user_name)
        user_layout.addWidget(user_role)
        box_holder = QHBoxLayout()
        box_holder.setContentsMargins(12, 0, 12, 8)
        box_holder.addWidget(user_box)
        layout.addLayout(box_holder)

        self.theme_button = QPushButton()
        self.theme_button.setObjectName("sidebarSmall")
        self.theme_button.clicked.connect(self.toggle_theme)
        self.logout_button = QPushButton("  Sign out")
        self.logout_button.setObjectName("sidebarSmall")
        self.logout_button.clicked.connect(self.sign_out)
        for button in (self.theme_button, self.logout_button):
            holder = QHBoxLayout()
            holder.setContentsMargins(12, 2, 12, 2)
            holder.addWidget(button)
            layout.addLayout(holder)
        return sidebar

    def build_top_bar(self):
        bar = QFrame()
        bar.setObjectName("topBar")
        bar.setFixedHeight(78)
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(24, 10, 24, 10)
        titles = QVBoxLayout()
        titles.setSpacing(0)
        self.page_title = QLabel()
        self.page_title.setObjectName("pageTitle")
        self.page_subtitle = QLabel()
        self.page_subtitle.setObjectName("pageSubtitle")
        titles.addWidget(self.page_title)
        titles.addWidget(self.page_subtitle)
        layout.addLayout(titles, 1)
        role_chip = QLabel(self.user.role.upper())
        role_chip.setObjectName("roleChip")
        role_chip.setFixedHeight(26)
        layout.addWidget(role_chip, 0, Qt.AlignmentFlag.AlignVCenter)
        return bar

    def build_menu(self):
        file_menu = self.menuBar().addMenu("&File")
        refresh_action = QAction("&Refresh", self, shortcut=QKeySequence("F5"))
        refresh_action.triggered.connect(self.refresh_current_page)
        export_action = QAction("&Export this page to CSV...", self, shortcut=QKeySequence("Ctrl+E"))
        export_action.triggered.connect(self.export_to_csv)
        theme_action = QAction("Switch &light / dark theme", self, shortcut=QKeySequence("Ctrl+T"))
        theme_action.triggered.connect(self.toggle_theme)
        logout_action = QAction("Sign &out", self, shortcut=QKeySequence("Ctrl+L"))
        logout_action.triggered.connect(self.sign_out)
        exit_action = QAction("E&xit", self, shortcut=QKeySequence("Ctrl+Q"))
        exit_action.triggered.connect(self.close)
        file_menu.addActions([refresh_action, export_action, theme_action, logout_action, exit_action])
        help_menu = self.menuBar().addMenu("&Help")
        about_action = QAction("&About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    # ----- theme -----
    def apply_theme(self):
        colours = style.colours()
        self.setStyleSheet(style.build_style_sheet())
        for key, button in self.nav_buttons.items():
            button.setIcon(make_icon(key, colours["sidebar_text"], colours["sidebar_active_text"]))
        dark = style.current_theme == "dark"
        self.theme_button.setText("  Light mode" if dark else "  Dark mode")
        self.theme_button.setIcon(make_icon("sun" if dark else "moon", colours["sidebar_text"]))
        self.logout_button.setIcon(make_icon("logout", colours["sidebar_text"]))
        current = self.page_stack.currentWidget()
        if current is not None:
            current.load()                 # redraw colours (charts, coloured rows)

    def toggle_theme(self):
        style.set_theme("light" if style.current_theme == "dark" else "dark")
        self.settings.setValue("theme", style.current_theme)
        self.apply_theme()

    # ----- moving between pages -----
    def open_page(self, key):
        self.nav_buttons[key].setChecked(True)
        self.page_stack.setCurrentWidget(self.pages[key])
        self.page_title.setText(PAGE_TITLES[key])
        self.page_subtitle.setText(PAGE_SUBTITLES[key])
        self.refresh_current_page()

    def refresh_current_page(self, *ignored):
        page = self.page_stack.currentWidget()
        page.refresh_choices()
        page.load()

    def show_status(self, message):
        self.statusBar().showMessage(message, 6000)

    # ----- windows opened from pages -----
    def open_patient_profile(self, patient):
        PatientProfileDialog(patient, self.reports, self.user, self).exec()

    def open_prescribe(self, medical_record):
        PrescribeDialog(medical_record, self.repositories["medicines"],
                        self.repositories["prescriptions"], self).exec()
        self.show_status(f"Prescription updated for {medical_record.patient_name}.")

    def offer_prescription(self, appointment):
        """After 'Complete visit', offer to prescribe medicines straight away."""
        if "prescriptions" not in self.pages:
            return
        answer = QMessageBox.question(self, "Prescribe medicines?",
                                      f"Visit saved for {appointment.patient_name}.\n"
                                      "Do you want to prescribe medicines now?")
        if answer != QMessageBox.StandardButton.Yes:
            return
        records = [record for record in self.repositories["records"].get_all()
                   if record.patient_id == appointment.patient_id]
        if records:
            newest = max(records, key=lambda record: record.record_id)
            self.open_prescribe(newest)

    # ----- other actions -----
    def export_to_csv(self):
        """Digital Public Good rule: data can be taken out in an open format (CSV)."""
        page = self.page_stack.currentWidget()
        if not page.column_headings:
            self.show_status("This page has no table to export.")
            return
        suggested_name = page.title.lower().replace(" ", "_") + "s.csv"
        file_path, _ = QFileDialog.getSaveFileName(self, "Export to CSV", suggested_name, "CSV files (*.csv)")
        if not file_path:
            return
        if hasattr(page, "records"):
            rows = [page.table_row(record) for record in page.records.all_records()]
        else:
            rows = page.rows
        with open(file_path, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(page.column_headings)
            writer.writerows(rows)
        self.show_status(f"Exported {len(rows)} rows to {file_path}")

    def show_about(self):
        QMessageBox.about(self, "About",
                          "<b>Patient Record System - Hospital Edition</b><br><br>"
                          "Python + PyQt6 + PostgreSQL<br>"
                          "Open source (MIT Licence) - a Digital Public Good.<br><br>"
                          "Shortcuts: Ctrl+N add, Ctrl+S update, Delete delete, Esc clear,<br>"
                          "F5 refresh, Ctrl+E export, Ctrl+T theme, Ctrl+L sign out.")

    def sign_out(self):
        self.signing_out = True
        self.close()

    def closeEvent(self, event):
        super().closeEvent(event)
        if self.signing_out:
            self.logged_out.emit()
        else:
            self.database.close()
            QApplication.quit()