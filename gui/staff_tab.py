"""Staff accounts (Admin only): who can sign in and what role they have."""
from PyQt6.QtWidgets import QCheckBox, QLineEdit

from database import DatabaseError
from models import ROLES, StaffUser

from . import style
from .base_tab import BaseTab
from .tabs import text_box


class StaffTab(BaseTab):
    title = "Staff account"
    column_headings = ("ID", "Username", "Full name", "Role", "Linked doctor", "Status", "Last sign-in")

    def __init__(self, repository, doctor_repository, current_user, parent=None):
        self.doctor_repository = doctor_repository
        self.current_user = current_user
        super().__init__(repository, parent)

    def build_form(self, form):
        self.username_box = self.add_field(form, "&Username *", text_box("e.g. dr.bangura"),
                                           "Lower-case letters, numbers, dot, dash or underscore")
        self.name_box = self.add_field(form, "Full &name *", text_box("e.g. Dr. Hawa Bangura"))
        self.role_box = self.add_field(form, "&Role *", self.drop_down(ROLES))
        self.doctor_box = self.add_field(form, "Linked &doctor", self.drop_down([]),
                                         "Only for Doctor accounts: which doctor this person is")
        self.role_box.currentTextChanged.connect(self.role_changed)
        self.active_box = QCheckBox("Account can sign in")
        self.add_field(form, "Status", self.active_box)
        self.password_box = QLineEdit()
        self.password_box.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_box.setPlaceholderText("New accounts: at least 8 characters with a number")
        self.add_field(form, "&Password", self.password_box,
                       "Leave empty when updating to keep the current password")

    def refresh_choices(self):
        current = self.doctor_box.currentData()
        self.doctor_box.clear()
        self.doctor_box.addItem("(none)", None)
        try:
            for doctor in self.doctor_repository.get_all():
                self.doctor_box.addItem(f"Dr. {doctor.full_name} ({doctor.staff_number})", doctor.record_id)
        except DatabaseError:
            pass
        self.choose_value(self.doctor_box, current)

    def role_changed(self, role):
        """Only Doctor accounts are linked to a doctor. For other roles the box is set to (none) and greyed out."""
        is_doctor = role == "Doctor"
        self.doctor_box.setEnabled(is_doctor)
        if not is_doctor:
            self.doctor_box.setCurrentIndex(0)          # (none)

    def read_form(self):
        role = self.role_box.currentText()
        doctor_id = self.doctor_box.currentData() if role == "Doctor" else None
        user = StaffUser.create(role, self.username_box.text(), self.name_box.text(),
                                doctor_id, self.active_box.isChecked())
        user.new_password = self.password_box.text()
        return user

    def fill_form(self, user):
        self.username_box.setText(user.username)
        self.name_box.setText(user.full_name)
        self.role_box.setCurrentText(user.role)
        self.choose_value(self.doctor_box, user.doctor_id)
        self.active_box.setChecked(user.is_active)
        self.password_box.clear()

    def clear_form(self):
        for box in (self.username_box, self.name_box, self.password_box):
            box.clear()
        self.role_box.setCurrentIndex(0)
        self.doctor_box.setCurrentIndex(0)
        self.active_box.setChecked(True)

    def table_row(self, user):
        last = f"{user.last_login:%Y-%m-%d %H:%M}" if getattr(user, "last_login", None) else "never"
        return (user.record_id, user.username, user.full_name, user.role,
                getattr(user, "doctor_name", "") or "", "Active" if user.is_active else "Disabled", last)

    def row_colour(self, user):
        return None if user.is_active else style.colours()["muted"]

    def delete_record(self):
        """Overrides BaseTab.delete_record(): you cannot delete your own account."""
        if self.selected_id == self.current_user.record_id:
            self.show_error("You cannot delete the account you are signed in with.")
            return
        super().delete_record()

    def update_record(self):
        if self.selected_id == self.current_user.record_id and not self.active_box.isChecked():
            self.show_error("You cannot disable the account you are signed in with.")
            return
        super().update_record()