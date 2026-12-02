# Patient Record System - Hospital Edition

A desktop system for running a hospital's front desk, doctors' rooms, pharmacy and cashier,
built with **Python (OOP)**, **PyQt6** and **PostgreSQL**.
Group project for **PROG211 Object-Oriented Programming 1**. The database is in the
companion repository *patient-record-database* (DCOMP 114 Database Systems).

## Features
- **Secure sign-in** with hashed passwords and 4 roles: Admin, Doctor, Receptionist, Pharmacist
- **Dashboard** with charts, today's appointments and low-stock alerts
- **Patients** with a profile page and PDF summary
- **Appointments**: book, then complete the visit and write the medical record in one step
- **Prescriptions**: the doctor prescribes, the pharmacist marks them as dispensed
- **Pharmacy**: stock goes down automatically; low stock is highlighted
- **Billing**: invoices, payments by Cash, Orange Money, Afrimoney, bank, card or insurance, invoice PDF
- **Activity log**: who changed what and when
- **Dark mode** (Ctrl+T), keyboard shortcuts, CSV export

## OOP concepts used
- **Abstraction**: Entity, Person, StaffUser and Repository are abstract classes
- **Inheritance**: Patient and Doctor come from Person; the 4 role classes come from StaffUser
- **Polymorphism**: each role answers allowed_pages(), can() and can_see_medical_details() differently
- **Encapsulation**: private attributes with checked properties (for example medicine stock)
- **Factory method**: StaffUser.from_dictionary() builds the right role class

## How to run
1. Build the database first (see *patient-record-database*).
2. Type `pip install -r requirements.txt`
3. Make a `.env` file in this folder with your own PostgreSQL password (never upload it).
   It has these 5 lines: `DB_HOST=localhost`, `DB_PORT=5432`, `DB_NAME=patient_records`,
   `DB_USER=postgres`, `DB_PASSWORD=your_password`
4. Run `main.py`

## Demo accounts
| Username | Password | Role |
|---|---|---|
| admin | Arisa170 | Admin |
| dr.koroma | Doctor@2026 | Doctor |
| reception | Reception@2026 | Receptionist |
| pharmacy | Pharmacy@2026 | Pharmacist |

## Group members
| Name               | Student ID |
|--------------------|------------|
| Aroun Thomas Turay | 905006039  |
| Mamadu Jan Jalloh  | 905006380  |
| Paul S. K. Bangura | 905006216  |
| Foday Turay        | 905005733  |
| Mustapha Mansaray  | 905005889  |

## Licence
MIT (open source)