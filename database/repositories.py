"""Repositories: one class per table. They turn objects into SQL and
database rows back into objects.

Repository is an ABSTRACT base class; each child only says which table it
uses and how to build its object (inheritance + polymorphism again).
"""
from abc import ABC, abstractmethod

from psycopg2 import sql

from models import (Appointment, Doctor, Invoice, MedicalRecord, Medicine, Patient,
                    Prescription, StaffUser)
from security import check_password_strength, hash_password, verify_password

from .connection import DatabaseError


class Repository(ABC):
    table_name = ""           # the table we write to
    read_from = ""            # the table or VIEW we read from
    id_column = ""

    def __init__(self, database):
        self.database = database

    @abstractmethod
    def build_object(self, row):
        """Turn one database row (a dictionary) into a model object."""

    def get_all(self):
        query = sql.SQL("SELECT * FROM {} ORDER BY {}").format(
            sql.Identifier(self.read_from or self.table_name), sql.Identifier(self.id_column))
        return [self.build_object(row) for row in self.database.run(query, fetch="all")]

    def add(self, record):
        record.validate()
        data = record.to_dictionary()
        query = sql.SQL("INSERT INTO {} ({}) VALUES ({}) RETURNING {}").format(
            sql.Identifier(self.table_name),
            sql.SQL(", ").join(sql.Identifier(column) for column in data),
            sql.SQL(", ").join(sql.Placeholder() for _ in data),
            sql.Identifier(self.id_column))
        row = self.database.run(query, list(data.values()), fetch="one")
        record.record_id = row[self.id_column]
        return record

    def update(self, record):
        record.validate()
        data = record.to_dictionary()
        query = sql.SQL("UPDATE {} SET {} WHERE {} = %s").format(
            sql.Identifier(self.table_name),
            sql.SQL(", ").join(sql.SQL("{} = %s").format(sql.Identifier(column)) for column in data),
            sql.Identifier(self.id_column))
        self.database.run(query, list(data.values()) + [record.record_id])
        return record

    def delete(self, record_id):
        query = sql.SQL("DELETE FROM {} WHERE {} = %s").format(
            sql.Identifier(self.table_name), sql.Identifier(self.id_column))
        self.database.run(query, [record_id])


class PatientRepository(Repository):
    table_name, id_column = "patients", "patient_id"

    def get_all(self):
        """Also uses our SQL FUNCTION patient_visit_count for every patient."""
        rows = self.database.run(
            "SELECT *, patient_visit_count(patient_id) AS visit_count "
            "FROM patients ORDER BY patient_id", fetch="all")
        return [self.build_object(row) for row in rows]

    def build_object(self, row):
        patient = Patient.from_dictionary(row)
        patient.visit_count = row.get("visit_count", 0)
        return patient


class DoctorRepository(Repository):
    table_name, id_column = "doctors", "doctor_id"

    def build_object(self, row):
        return Doctor.from_dictionary(row)


class AppointmentRepository(Repository):
    table_name, read_from, id_column = "appointments", "v_appointments", "appointment_id"

    def build_object(self, row):
        return Appointment.from_dictionary(row)

    def add(self, appointment):
        """Booking uses our STORED PROCEDURE book_appointment, so the
        clinic's rules are checked inside the database."""
        appointment.validate()
        self.database.run("CALL book_appointment(%s, %s, %s, %s)",
                          [appointment.patient_id, appointment.doctor_id,
                           appointment.scheduled_at, appointment.reason])
        return appointment

    def complete_visit(self, appointment_id, diagnosis, treatment, notes):
        """Uses our STORED PROCEDURE complete_visit: the appointment becomes
        Completed AND the medical record is written, in ONE transaction."""
        self.database.run("CALL complete_visit(%s, %s, %s, %s)",
                          [appointment_id, diagnosis, treatment, notes])


class MedicalRecordRepository(Repository):
    table_name, read_from, id_column = "medical_records", "v_medical_records", "record_id"

    def build_object(self, row):
        return MedicalRecord.from_dictionary(row)


class StaffUserRepository(Repository):
    table_name, id_column = "staff_users", "user_id"

    def build_object(self, row):
        user = StaffUser.from_dictionary(row)
        user.last_login = row.get("last_login")
        user.doctor_name = row.get("doctor_name", "")
        return user

    def get_all(self):
        rows = self.database.run(
            "SELECT staff_users.*, doctors.full_name AS doctor_name FROM staff_users "
            "LEFT JOIN doctors ON doctors.doctor_id = staff_users.doctor_id ORDER BY staff_users.user_id",
            fetch="all")
        return [self.build_object(row) for row in rows]

    def authenticate(self, username, password):
        """Return the logged-in StaffUser, or raise DatabaseError with a safe message."""
        row = self.database.run("SELECT * FROM staff_users WHERE LOWER(username) = LOWER(%s)",
                                [(username or "").strip()], fetch="one")
        # the same message for a wrong username or a wrong password (safer)
        if row is None or not verify_password(password or "", row["password_hash"]):
            raise DatabaseError("Wrong username or password.")
        if not row["is_active"]:
            raise DatabaseError("This account is disabled. Please contact the administrator.")
        self.database.run("UPDATE staff_users SET last_login = NOW() WHERE user_id = %s", [row["user_id"]])
        return self.build_object(row)

    def add(self, user):
        user.validate()
        check_password_strength(user.new_password)
        data = user.to_dictionary() | {"password_hash": hash_password(user.new_password)}
        row = self.database.run(
            "INSERT INTO staff_users (username, full_name, role, doctor_id, is_active, password_hash) "
            "VALUES (%(username)s, %(full_name)s, %(role)s, %(doctor_id)s, %(is_active)s, %(password_hash)s) "
            "RETURNING user_id", data, fetch="one")
        user.record_id = row["user_id"]
        return user

    def update(self, user):
        """Saves the details; the password only changes if a new one was typed."""
        super().update(user)
        if user.new_password:
            check_password_strength(user.new_password)
            self.database.run("UPDATE staff_users SET password_hash = %s WHERE user_id = %s",
                              [hash_password(user.new_password), user.record_id])
        return user


class MedicineRepository(Repository):
    table_name, id_column = "medicines", "medicine_id"

    def build_object(self, row):
        return Medicine.from_dictionary(row)


class PrescriptionRepository(Repository):
    table_name, read_from, id_column = "prescriptions", "v_prescriptions", "prescription_id"

    def build_object(self, row):
        return Prescription.from_dictionary(row)

    def get_all(self):
        rows = self.database.run("SELECT * FROM v_prescriptions ORDER BY prescribed_at DESC", fetch="all")
        return [self.build_object(row) for row in rows]

    def for_visit(self, medical_record_id):
        rows = self.database.run("SELECT * FROM v_prescriptions WHERE record_id = %s "
                                 "ORDER BY prescription_id", [medical_record_id], fetch="all")
        return [self.build_object(row) for row in rows]

    def dispense(self, prescription_id):
        """Uses our STORED PROCEDURE dispense_prescription (saves who and when)."""
        self.database.run("CALL dispense_prescription(%s)", [prescription_id])


class InvoiceRepository(Repository):
    table_name, read_from, id_column = "invoices", "v_invoice_balances", "invoice_id"

    def build_object(self, row):
        return Invoice.from_dictionary(row)

    def get_all(self):
        rows = self.database.run("SELECT * FROM v_invoice_balances ORDER BY invoice_id DESC", fetch="all")
        return [self.build_object(row) for row in rows]

    def dispense(self, prescription_id):
        """Uses our STORED PROCEDURE dispense_prescription (saves who and when)."""
        self.database.run("CALL dispense_prescription(%s)", [prescription_id])

    def create_for_visit(self, medical_record_id, consultation_fee):
        """Uses our STORED PROCEDURE create_invoice_for_visit; returns the new invoice number."""
        row = self.database.run("CALL create_invoice_for_visit(%s, %s, NULL)",
                                [medical_record_id, consultation_fee], fetch="one")
        return row["new_invoice_id"]

    def visits_without_invoice(self):
        return self.database.run(
            "SELECT medical_records.record_id, medical_records.visit_date, medical_records.diagnosis, "
            "patients.full_name AS patient_name, "
            "(SELECT COALESCE(SUM(quantity * unit_price), 0) FROM prescriptions "
            " WHERE prescriptions.record_id = medical_records.record_id) AS medicines_total "
            "FROM medical_records JOIN patients ON patients.patient_id = medical_records.patient_id "
            "WHERE NOT EXISTS (SELECT 1 FROM invoices WHERE invoices.record_id = medical_records.record_id) "
            "ORDER BY medical_records.visit_date DESC", fetch="all")

    def record_payment(self, payment):
        payment.validate()
        row = self.database.run(
            "INSERT INTO payments (invoice_id, amount, method, reference) "
            "VALUES (%s, %s, %s, %s) RETURNING payment_id",
            [payment.invoice_id, payment.amount, payment.method, payment.reference], fetch="one")
        payment.record_id = row["payment_id"]
        return payment

    def payments_for(self, invoice_id):
        return self.database.run("SELECT * FROM payments WHERE invoice_id = %s ORDER BY paid_at",
                                 [invoice_id], fetch="all")


class ReportRepository:
    """Read-only questions for the dashboard and the patient profile.
    Every answer comes from one of our SQL views or functions."""

    def __init__(self, database):
        self.database = database

    def summary(self):
        return self.database.run(
            "SELECT (SELECT COUNT(*) FROM patients) AS patients, "
            "(SELECT COUNT(*) FROM v_todays_appointments WHERE status <> 'Cancelled') AS today, "
            "(SELECT COUNT(*) FROM v_upcoming_appointments) AS upcoming, "
            "(SELECT COALESCE(SUM(balance), 0) FROM v_invoice_balances) AS unpaid, "
            "(SELECT COUNT(*) FROM v_low_stock) AS low_stock, "
            "(SELECT COUNT(*) FROM prescriptions WHERE dispensed_at IS NULL) AS waiting_to_dispense, "
            "(SELECT COUNT(*) FROM medical_records WHERE visit_date >= CURRENT_DATE - 30) AS visits_30_days",
            fetch="one")

    def visits_per_day(self):
        return self.database.run("SELECT * FROM v_visits_per_day", fetch="all")

    def top_diagnoses(self):
        return self.database.run("SELECT * FROM v_top_diagnoses", fetch="all")

    def todays_appointments(self, doctor_id=None):
        if doctor_id:
            return self.database.run("SELECT * FROM v_todays_appointments WHERE doctor_id = %s",
                                     [doctor_id], fetch="all")
        return self.database.run("SELECT * FROM v_todays_appointments", fetch="all")

    def low_stock(self):
        return self.database.run("SELECT * FROM v_low_stock", fetch="all")

    def patient_timeline(self, patient_id):
        return self.database.run("SELECT * FROM v_patient_timeline WHERE patient_id = %s "
                                 "ORDER BY happened_at DESC", [patient_id], fetch="all")

    def patient_balance(self, patient_id):
        return self.database.run("SELECT patient_balance(%s) AS balance", [patient_id], fetch="one")["balance"]