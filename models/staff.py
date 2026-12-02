"""Staff accounts and what each role is allowed to do.

StaffUser is ABSTRACT. Each role is a child class that OVERRIDES
allowed_pages() and can() - a clear example of POLYMORPHISM:
the app asks every user the same question, and each role answers differently.
"""
import re
from abc import abstractmethod

from .entity import Entity

ROLES = ("Admin", "Doctor", "Receptionist", "Pharmacist")

# Every page of the app (the key and the title shown in the sidebar)
ALL_PAGES = (
    ("dashboard", "Dashboard"),
    ("patients", "Patients"),
    ("doctors", "Doctors"),
    ("appointments", "Appointments"),
    ("records", "Medical Records"),
    ("prescriptions", "Prescriptions"),
    ("pharmacy", "Pharmacy"),
    ("billing", "Billing"),
    ("staff", "Staff Accounts"),
    ("activity", "Activity Log"),
)


class StaffUser(Entity):
    def __init__(self, username, full_name, doctor_id=None, is_active=True,
                 password_hash="", user_id=None):
        super().__init__(record_id=user_id)
        self.__username = ""
        self.username = username
        self.full_name = " ".join((full_name or "").split())
        self.doctor_id = doctor_id
        self.is_active = bool(is_active)
        self.password_hash = password_hash
        self.new_password = ""             # only set when creating or resetting a password

    @property
    def username(self):
        return self.__username

    @username.setter
    def username(self, value):
        value = (value or "").strip().lower()
        if not re.fullmatch(r"[a-z][a-z0-9._-]{2,39}", value):
            raise ValueError("Username: 3 to 40 characters, start with a letter "
                             "(letters, numbers, dot, dash or underscore).")
        self.__username = value

    @property
    @abstractmethod
    def role(self):
        """The role name, as stored in the database."""

    @abstractmethod
    def allowed_pages(self):
        """The page keys this role may open."""

    def can(self, action, page):
        """May this user 'add', 'edit' or 'delete' on this page? Children override."""
        return page in self.allowed_pages()

    def can_see_medical_details(self):
        """Diagnoses and treatments are private: only medical staff see them."""
        return False

    def can_dispense(self):
        """May this user hand medicines to patients? Children override."""
        return False

    def validate(self):
        if len(self.full_name) < 2:
            raise ValueError("Please enter the staff member's full name.")

    def summary(self):
        status = "active" if self.is_active else "disabled"
        return f"{self.full_name} ({self.username}) - {self.role}, {status}"

    def to_dictionary(self):
        return {"username": self.username, "full_name": self.full_name, "role": self.role,
                "doctor_id": self.doctor_id, "is_active": self.is_active}

    @staticmethod
    def from_dictionary(data):
        """Factory: builds the RIGHT child class for the role in the database row."""
        role_classes = {"Admin": AdminUser, "Doctor": DoctorUser,
                        "Receptionist": ReceptionistUser, "Pharmacist": PharmacistUser}
        role_class = role_classes[data["role"]]
        return role_class(data["username"], data["full_name"], data.get("doctor_id"),
                          data.get("is_active", True), data.get("password_hash", ""),
                          data.get("user_id"))

    @staticmethod
    def create(role, username, full_name, doctor_id=None, is_active=True):
        return StaffUser.from_dictionary({"role": role, "username": username, "full_name": full_name,
                                          "doctor_id": doctor_id, "is_active": is_active})


class AdminUser(StaffUser):
    role = "Admin"

    def allowed_pages(self):
        return [key for key, _ in ALL_PAGES]           # everything

    def can_see_medical_details(self):
        return True

    def can_dispense(self):
        return True


class DoctorUser(StaffUser):
    role = "Doctor"

    def allowed_pages(self):
        return ["dashboard", "patients", "appointments", "records", "prescriptions", "pharmacy"]

    def can(self, action, page):
        if page == "pharmacy":
            return action == "view"                    # doctors see the stock but do not change it
        if action == "delete" and page == "patients":
            return False                               # only an admin deletes a patient
        return super().can(action, page)

    def can_see_medical_details(self):
        return True

    def validate(self):
        super().validate()
        if self.doctor_id is None:
            raise ValueError("A Doctor account must be linked to a doctor.")


class ReceptionistUser(StaffUser):
    role = "Receptionist"

    def allowed_pages(self):
        return ["dashboard", "patients", "doctors", "appointments", "billing"]

    def can(self, action, page):
        if action == "delete" and page in ("patients", "doctors"):
            return False
        return super().can(action, page)


class PharmacistUser(StaffUser):
    role = "Pharmacist"

    def allowed_pages(self):
        return ["dashboard", "prescriptions", "pharmacy"]

    def can_dispense(self):
        return True                                    # the pharmacist hands out medicines