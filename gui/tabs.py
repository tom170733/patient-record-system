"""The four record screens. Each one overrides the BaseTab hook methods."""
from PyQt6.QtCore import QDate, QDateTime, QTime, pyqtSignal
from PyQt6.QtWidgets import QDateEdit, QDateTimeEdit, QDialog, QLineEdit, QPlainTextEdit, QPushButton

from models import (APPOINTMENT_STATUSES, BLOOD_GROUPS, GENDERS, SPECIALIZATIONS,
                    Appointment, Doctor, MedicalRecord, Patient)

from database import DatabaseError

from .base_tab import BaseTab, PeopleChoicesMixin
from .complete_visit_dialog import CompleteVisitDialog
from .phone_input import PhoneInput


def text_box(sample):
    """A text box with a grey sample of what to type."""
    box = QLineEdit()
    box.setPlaceholderText(sample)
    return box


def date_box():
    box = QDateEdit(calendarPopup=True)
    box.setDisplayFormat("yyyy-MM-dd")
    box.setMaximumDate(QDate.currentDate())        # no dates in the future
    return box


class PatientsTab(BaseTab):
    title = "Patient"
    column_headings = ("ID", "Full name", "Gender", "Date of birth", "Age",
                       "Phone", "Blood group", "Visits")
    open_profile_requested = pyqtSignal(object)     # the main window opens the profile

    def __init__(self, repository, parent=None):
        super().__init__(repository, parent)
        self.table.doubleClicked.connect(self.open_profile)

    def build_form(self, form):
        self.name_box = self.add_field(form, "Full &name *", text_box("e.g. Aminata Kamara"),
                                       "The patient's full name")
        self.gender_box = self.add_field(form, "&Gender *", self.drop_down(GENDERS))
        self.birth_box = self.add_field(form, "Date of &birth *", date_box())
        self.phone_box = self.add_field(form, "&Phone *", PhoneInput("76 123 456"),
                                        "Choose the country code, then type the number")
        self.email_box = self.add_field(form, "&Email", text_box("e.g. aminata.kamara@gmail.com (optional)"))
        self.address_box = self.add_field(form, "Add&ress", text_box("e.g. 12 Wilkinson Road, Freetown"))
        self.blood_box = self.add_field(form, "B&lood group", self.drop_down(BLOOD_GROUPS))
        self.profile_button = QPushButton("Open patient profile")
        self.profile_button.setToolTip("Full history, balance and PDF summary (or double-click a row)")
        self.profile_button.clicked.connect(self.open_profile)
        form.addRow("", self.profile_button)

    def update_buttons(self):
        super().update_buttons()
        self.profile_button.setEnabled(self.selected_id is not None)

    def open_profile(self, *ignored):
        patient = self.records.get(self.selected_id) if self.selected_id else None
        if patient:
            self.open_profile_requested.emit(patient)

    def read_form(self):
        return Patient(self.name_box.text(), self.gender_box.currentText(), self.phone_box.text(),
                       self.birth_box.date().toPyDate(), self.blood_box.currentText(),
                       self.address_box.text(), self.email_box.text())

    def fill_form(self, patient):
        self.name_box.setText(patient.full_name)
        self.gender_box.setCurrentText(patient.gender)
        self.birth_box.setDate(QDate(patient.date_of_birth))
        self.phone_box.setText(patient.phone)
        self.email_box.setText(patient.email)
        self.address_box.setText(patient.address)
        self.blood_box.setCurrentText(patient.blood_group)

    def clear_form(self):
        for box in (self.name_box, self.phone_box, self.email_box, self.address_box):
            box.clear()
        self.gender_box.setCurrentIndex(0)
        self.blood_box.setCurrentText("Unknown")
        self.birth_box.setDate(QDate(2000, 1, 1))

    def table_row(self, patient):
        return (patient.record_id, patient.full_name, patient.gender, patient.date_of_birth,
                patient.age, patient.phone, patient.blood_group,
                getattr(patient, "visit_count", ""))


class DoctorsTab(BaseTab):
    title = "Doctor"
    column_headings = ("ID", "Full name", "Specialization", "Staff number", "Phone", "Email")

    def build_form(self, form):
        self.name_box = self.add_field(form, "Full &name *", text_box("e.g. Fatmata Conteh"),
                                       "The doctor's full name")
        self.gender_box = self.add_field(form, "&Gender *", self.drop_down(GENDERS))
        self.phone_box = self.add_field(form, "&Phone *", PhoneInput("77 300 400"),
                                        "Choose the country code, then type the number")
        self.email_box = self.add_field(form, "&Email", text_box("e.g. f.conteh@clinic.org (optional)"))
        self.specialization_box = self.add_field(form, "Speciali&zation *", self.drop_down(SPECIALIZATIONS))
        self.staff_box = self.add_field(form, "S&taff number *", text_box("e.g. DOC-006"),
                                        "Letters, a dash, then numbers")

    def read_form(self):
        return Doctor(self.name_box.text(), self.gender_box.currentText(), self.phone_box.text(),
                      self.specialization_box.currentText(), self.staff_box.text(),
                      self.email_box.text())

    def fill_form(self, doctor):
        self.name_box.setText(doctor.full_name)
        self.gender_box.setCurrentText(doctor.gender)
        self.phone_box.setText(doctor.phone)
        self.email_box.setText(doctor.email)
        self.specialization_box.setCurrentText(doctor.specialization)
        self.staff_box.setText(doctor.staff_number)

    def clear_form(self):
        for box in (self.name_box, self.phone_box, self.email_box, self.staff_box):
            box.clear()
        self.gender_box.setCurrentIndex(0)
        self.specialization_box.setCurrentIndex(0)

    def table_row(self, doctor):
        return (doctor.record_id, doctor.full_name, doctor.specialization,
                doctor.staff_number, doctor.phone, doctor.email)


class AppointmentsTab(PeopleChoicesMixin, BaseTab):
    title = "Appointment"
    column_headings = ("ID", "Date and time", "Patient", "Doctor", "Reason", "Status")
    visit_completed = pyqtSignal(object)        # the main window offers to prescribe medicines

    def __init__(self, repository, patient_repository, doctor_repository, parent=None):
        self.patient_repository = patient_repository
        self.doctor_repository = doctor_repository
        super().__init__(repository, parent)

    def build_form(self, form):
        self.patient_box = self.add_field(form, "&Patient *", self.drop_down([]))
        self.doctor_box = self.add_field(form, "&Doctor *", self.drop_down([]))
        self.time_box = QDateTimeEdit(calendarPopup=True)
        self.time_box.setDisplayFormat("yyyy-MM-dd HH:mm")
        self.add_field(form, "Date and &time *", self.time_box)
        self.reason_box = self.add_field(form, "&Reason *", text_box("e.g. Follow-up check"))
        self.status_box = self.add_field(form, "&Status", self.drop_down(APPOINTMENT_STATUSES))
        self.complete_button = QPushButton("Complete &visit...")
        self.complete_button.setObjectName("primaryButton")
        self.complete_button.setToolTip("Mark the selected appointment as Completed "
                                        "and write its medical record")
        self.complete_button.clicked.connect(self.complete_visit)
        form.addRow("", self.complete_button)

    def update_buttons(self):
        """Overrides BaseTab.update_buttons(): the Complete visit button only
        works for a selected appointment that is still Scheduled."""
        super().update_buttons()
        selected = self.records.get(self.selected_id) if self.selected_id else None
        self.complete_button.setEnabled(selected is not None and selected.status == "Scheduled")

    def complete_visit(self):
        appointment = self.records.get(self.selected_id)
        if appointment is None:
            return
        dialog = CompleteVisitDialog(appointment, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        diagnosis, treatment, notes = dialog.answers()
        try:
            self.repository.complete_visit(appointment.record_id, diagnosis, treatment, notes)
        except DatabaseError as error:
            self.show_error(error)
            return
        self.load()
        self.clear_all()
        self.status_message.emit(f"Visit completed and medical record saved for {appointment.patient_name}.")
        self.visit_completed.emit(appointment)

    def refresh_choices(self):
        self.fill_people_choices(self.patient_box, self.doctor_box,
                                 self.patient_repository, self.doctor_repository)

    def read_form(self):
        if self.patient_box.currentData() is None or self.doctor_box.currentData() is None:
            raise ValueError("Please add a patient and a doctor first, then choose them here.")
        chosen_time = self.time_box.dateTime().toPyDateTime().replace(second=0, microsecond=0)
        return Appointment(self.patient_box.currentData(), self.doctor_box.currentData(),
                           chosen_time, self.reason_box.text(), self.status_box.currentText())

    def fill_form(self, appointment):
        self.choose_value(self.patient_box, appointment.patient_id)
        self.choose_value(self.doctor_box, appointment.doctor_id)
        self.time_box.setDateTime(QDateTime(appointment.scheduled_at))
        self.reason_box.setText(appointment.reason)
        self.status_box.setCurrentText(appointment.status)

    def clear_form(self):
        tomorrow_morning = QDateTime(QDate.currentDate().addDays(1), QTime(9, 0))
        self.time_box.setDateTime(tomorrow_morning)
        self.reason_box.clear()
        self.status_box.setCurrentIndex(0)

    def table_row(self, appointment):
        return (appointment.record_id, f"{appointment.scheduled_at:%Y-%m-%d %H:%M}",
                appointment.patient_name, f"Dr. {appointment.doctor_name}",
                appointment.reason, appointment.status)


class MedicalRecordsTab(PeopleChoicesMixin, BaseTab):
    title = "Medical record"
    column_headings = ("ID", "Visit date", "Patient", "Doctor", "Diagnosis", "Treatment")
    prescribe_requested = pyqtSignal(object)    # the main window opens the prescribe window

    def __init__(self, repository, patient_repository, doctor_repository, parent=None):
        self.patient_repository = patient_repository
        self.doctor_repository = doctor_repository
        super().__init__(repository, parent)

    def build_form(self, form):
        self.patient_box = self.add_field(form, "&Patient *", self.drop_down([]))
        self.doctor_box = self.add_field(form, "&Doctor *", self.drop_down([]))
        self.visit_box = self.add_field(form, "&Visit date *", date_box())
        self.diagnosis_box = self.add_field(form, "Dia&gnosis *", text_box("e.g. Malaria (uncomplicated)"))
        self.treatment_box = QPlainTextEdit()
        self.treatment_box.setPlaceholderText("e.g. ACT course, 3 days")
        self.treatment_box.setFixedHeight(70)
        self.treatment_box.setTabChangesFocus(True)
        self.add_field(form, "&Treatment", self.treatment_box, "Medicines or procedures given")
        self.notes_box = QPlainTextEdit()
        self.notes_box.setPlaceholderText("e.g. Return if the fever continues")
        self.notes_box.setFixedHeight(70)
        self.notes_box.setTabChangesFocus(True)
        self.add_field(form, "N&otes", self.notes_box, "Anything else")
        self.prescribe_button = QPushButton("Prescribe medicines...")
        self.prescribe_button.setObjectName("primaryButton")
        self.prescribe_button.setToolTip("Add medicines from the pharmacy to the selected visit")
        self.prescribe_button.clicked.connect(self.prescribe)
        form.addRow("", self.prescribe_button)

    def update_buttons(self):
        super().update_buttons()
        self.prescribe_button.setEnabled(self.selected_id is not None)

    def prescribe(self):
        record = self.records.get(self.selected_id) if self.selected_id else None
        if record:
            self.prescribe_requested.emit(record)

    def refresh_choices(self):
        self.fill_people_choices(self.patient_box, self.doctor_box,
                                 self.patient_repository, self.doctor_repository)

    def read_form(self):
        if self.patient_box.currentData() is None or self.doctor_box.currentData() is None:
            raise ValueError("Please add a patient and a doctor first, then choose them here.")
        return MedicalRecord(self.patient_box.currentData(), self.doctor_box.currentData(),
                             self.visit_box.date().toPyDate(), self.diagnosis_box.text(),
                             self.treatment_box.toPlainText(), self.notes_box.toPlainText())

    def fill_form(self, record):
        self.choose_value(self.patient_box, record.patient_id)
        self.choose_value(self.doctor_box, record.doctor_id)
        self.visit_box.setDate(QDate(record.visit_date))
        self.diagnosis_box.setText(record.diagnosis)
        self.treatment_box.setPlainText(record.treatment)
        self.notes_box.setPlainText(record.notes)

    def clear_form(self):
        self.visit_box.setDate(QDate.currentDate())
        self.diagnosis_box.clear()
        self.treatment_box.clear()
        self.notes_box.clear()

    def table_row(self, record):
        return (record.record_id, record.visit_date, record.patient_name,
                f"Dr. {record.doctor_name}", record.diagnosis, record.treatment)