"""Tests the database layer: Python objects <-> PostgreSQL tables.

Run it: right-click inside this file > Run 'check_repositories'
It adds a test patient, changes it, deletes it, and books an appointment.
"""
from datetime import datetime, timedelta

from database import (AppointmentRepository, Database, DatabaseError, DoctorRepository,
                      MedicalRecordRepository, PatientRepository)
from models import Appointment, Patient
from record_manager import RecordManager

database = Database().connect()
patients = PatientRepository(database)
doctors = DoctorRepository(database)
appointments = AppointmentRepository(database)
records = MedicalRecordRepository(database)

print("1. READ: load everything from PostgreSQL into RecordManagers")
patient_list = RecordManager("Patient")
patient_list.replace_all(patients.get_all())
print("   Patients:", len(patient_list))
print("   Doctors:", len(doctors.get_all()))
print("   Appointments:", len(appointments.get_all()))
print("   Medical records:", len(records.get_all()))
first_patient = patient_list.all_records()[0]
print("   First patient:", first_patient, "| visits:", first_patient.visit_count)

print("2. CREATE: save a new Patient object")
test_patient = Patient("test   person", "Other", "+232 76 555000", "2000-01-01")
patients.add(test_patient)
print("   Saved with ID", test_patient.record_id, "->", test_patient.full_name)

print("3. UPDATE: change the address")
test_patient.address = "Lumley, Freetown"
patients.update(test_patient)
print("   Updated")

print("4. Book an appointment through the stored procedure")
next_week = (datetime.now() + timedelta(days=7)).replace(hour=16, minute=45, second=0, microsecond=0)
appointments.add(Appointment(test_patient.record_id, 1, next_week, "Test booking"))
print("   Booked for", next_week)

print("5. A rule from the database: book the same doctor at the same time again")
try:
    appointments.add(Appointment(test_patient.record_id, 1, next_week, "Clash"))
except DatabaseError as error:
    print("   Refused ->", error)

print("6. A rule from a trigger: book in the past")
try:
    appointments.add(Appointment(test_patient.record_id, 1, datetime.now() - timedelta(days=1), "Past"))
except DatabaseError as error:
    print("   Refused ->", error)

print("7. DELETE: remove the test patient (their appointment goes too: CASCADE)")
patients.delete(test_patient.record_id)
print("   Deleted. Patients now:", len(patients.get_all()))

database.close()
print("All database operations worked!")