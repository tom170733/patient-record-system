"""Appointment and MedicalRecord: also children of Entity (hierarchical inheritance)."""
from datetime import date, datetime

from .entity import Entity

APPOINTMENT_STATUSES = ("Scheduled", "Completed", "Cancelled")


class Appointment(Entity):
    def __init__(self, patient_id, doctor_id, scheduled_at, reason,
                 status="Scheduled", appointment_id=None):
        super().__init__(record_id=appointment_id)
        self.patient_id = int(patient_id)
        self.doctor_id = int(doctor_id)
        if isinstance(scheduled_at, str):
            scheduled_at = datetime.fromisoformat(scheduled_at)
        self.scheduled_at = scheduled_at
        self.reason = (reason or "").strip()
        self.__status = "Scheduled"
        self.status = status
        self.patient_name = ""          # filled in from the database view, for display
        self.doctor_name = ""

    @property
    def status(self):
        return self.__status

    @status.setter
    def status(self, value):
        if value not in APPOINTMENT_STATUSES:
            raise ValueError(f"Status must be one of {APPOINTMENT_STATUSES}.")
        self.__status = value

    def cancel(self):
        if self.status == "Completed":
            raise ValueError("A completed appointment cannot be cancelled.")
        self.status = "Cancelled"

    def validate(self):
        if not self.reason:
            raise ValueError("Please enter the reason for the appointment.")

    def summary(self):
        who = self.patient_name or f"patient {self.patient_id}"
        return f"Appointment {self.scheduled_at:%Y-%m-%d %H:%M} for {who} [{self.status}]"

    def to_dictionary(self):
        return {"patient_id": self.patient_id, "doctor_id": self.doctor_id,
                "scheduled_at": self.scheduled_at, "reason": self.reason,
                "status": self.status}

    @classmethod
    def from_dictionary(cls, data):
        appointment = cls(data["patient_id"], data["doctor_id"], data["scheduled_at"],
                          data["reason"], data["status"], data.get("appointment_id"))
        appointment.patient_name = data.get("patient_name", "")
        appointment.doctor_name = data.get("doctor_name", "")
        return appointment


class MedicalRecord(Entity):
    def __init__(self, patient_id, doctor_id, visit_date, diagnosis,
                 treatment="", notes="", medical_record_id=None):
        super().__init__(record_id=medical_record_id)
        self.patient_id = int(patient_id)
        self.doctor_id = int(doctor_id)
        if isinstance(visit_date, str):
            visit_date = date.fromisoformat(visit_date)
        self.visit_date = visit_date
        self.diagnosis = (diagnosis or "").strip()
        self.treatment = (treatment or "").strip()
        self.notes = (notes or "").strip()
        self.patient_name = ""
        self.doctor_name = ""

    def validate(self):
        if not self.diagnosis:
            raise ValueError("Diagnosis is required.")
        if self.visit_date > date.today():
            raise ValueError("Visit date cannot be in the future.")

    def summary(self):
        who = self.patient_name or f"patient {self.patient_id}"
        return f"Record {self.visit_date:%Y-%m-%d}: {who} - {self.diagnosis}"

    def to_dictionary(self):
        return {"patient_id": self.patient_id, "doctor_id": self.doctor_id,
                "visit_date": self.visit_date, "diagnosis": self.diagnosis,
                "treatment": self.treatment, "notes": self.notes}

    @classmethod
    def from_dictionary(cls, data):
        record = cls(data["patient_id"], data["doctor_id"], data["visit_date"],
                     data["diagnosis"], data.get("treatment") or "",
                     data.get("notes") or "", data.get("record_id"))
        record.patient_name = data.get("patient_name", "")
        record.doctor_name = data.get("doctor_name", "")
        return record