from datetime import datetime, timedelta

from models import Appointment, Doctor, MedicalRecord, Patient, Person
from record_manager import RecordManager


def heading(text):
    print()
    print("=== " + text + " ===")


heading("1. Classes and objects")
aminata = Patient("aminata kamara", "Female", "+232 76 123456", "1995-04-12",
                  "O+", "Wilberforce, Freetown", patient_id=1)
mohamed = Patient("mohamed sesay", "Male", "+232 79 654321", "1988-11-03",
                  "A+", "Bo Town", patient_id=2)
doctor = Doctor("fatmata conteh", "Female", "+232 76 100200", "Paediatrics",
                "doc-001", doctor_id=1)
print(aminata)
print(doctor)

heading("2. Encapsulation: private data, checked by @property setters")
print("Age is calculated, never stored:", aminata.age)
try:
    aminata.phone = "abc"
except ValueError as error:
    print("Rejected a bad phone ->", error)
try:
    aminata.blood_group = "Z+"
except ValueError as error:
    print("Rejected a bad blood group ->", error)

heading("3. Inheritance")
print("Patient family line:", " -> ".join(parent_class.__name__ for parent_class in Patient.__mro__))
print("Doctor family line (multiple):", " -> ".join(parent_class.__name__ for parent_class in Doctor.__mro__))
print("Doctor got staff_badge() from StaffMixin:", doctor.staff_badge())

heading("4. Abstract base class")
try:
    Person("someone", "Male", "+232 76 000000")
except TypeError as error:
    print("Cannot create a plain Person ->", error)

heading("5. Polymorphism: one loop, a different summary() for each class")
appointment = Appointment(1, 1, datetime.now() + timedelta(days=1), "Follow-up check",
                          appointment_id=1)
record = MedicalRecord(1, 1, "2026-11-01", "Malaria", "ACT course", medical_record_id=1)
for item in (aminata, doctor, appointment, record):
    print(f"{type(item).__name__:<14}", item.summary())

heading("6. Data structures: RecordManager keeps objects in a dictionary")
patients = RecordManager("Patient")
patients.add(aminata)
patients.add(mohamed)
print("All patients:", patients.display())
print("Search 'sesay':", [patient.full_name for patient in patients.search("sesay")])
patients.delete(2)
print("After deleting patient 2, number of patients =", len(patients))

heading("7. Class methods and static methods")
print("Patient objects created so far:", Patient.objects_created())
print("Static method - is '076 12' a valid phone?", Person.is_valid_phone("076 12"))
copy = Patient.from_dictionary(mohamed.to_dictionary() | {"patient_id": 9})
print("Class method from_dictionary built:", copy)