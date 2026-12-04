# Patient Record System - Hospital Edition

A desktop system for running a hospital's front desk, doctors' rooms, pharmacy and cashier,
built with **Python (OOP)**, **PyQt6** and **PostgreSQL**.

**PROG211 - Object-Oriented Programming 1** group project, Limkokwing University of Creative Technology, Sierra Leone.
The database back end is also in its own repository, *patient-record-database* (DCOMP 114 Database Systems).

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
| Concept | Where in the code |
|---|---|
| Classes and objects | Patient, Doctor, Appointment, MedicalRecord, Medicine, Prescription, Invoice, Payment (models/) |
| Instance, class and static methods | summary(), from_dictionary(), Person.is_valid_phone(), Patient.calculate_age() |
| Data structures | RecordManager stores objects in a dictionary {id: object}; lists, tuples and sets |
| Encapsulation | Private attributes with @property setters (date of birth, blood group, medicine stock, username) |
| Inheritance | Single: Patient(Person). Multiple: Doctor(Person, StaffMixin). Hierarchical: 4 role classes from StaffUser |
| Polymorphism | Each role answers allowed_pages(), can() and can_see_medical_details() differently |
| Abstract base classes | Entity, Person, StaffUser and Repository use the abc module |
| Database connection | psycopg2 with parameterised queries and one Repository class per table (database/) |

## How to run
1. Install PostgreSQL 18, Python 3 and the libraries: `pip install -r requirements.txt`
2. Build the database: in pgAdmin, run the files in the `sql` folder in number order (`00` to `17`).
3. Make a `.env` file in this folder with your own PostgreSQL password (never upload it). It has these 5 lines:
   `DB_HOST=localhost`, `DB_PORT=5432`, `DB_NAME=patient_records`, `DB_USER=postgres`, `DB_PASSWORD=your_password`
4. Run `main.py`

## Database schema
The full PostgreSQL schema is in the `sql` folder: tables, keys and constraints (`01_tables.sql`, `09`-`11`),
sample data, indexes, views, functions, stored procedures, triggers and transactions.

## Example usage (sample input and output)

**1. Signing in**

    Input:   username = reception      password = Reception@2026
    Output:  Main window opens for "Mariatu Kanu (Receptionist)".
             The sidebar shows only: Dashboard, Patients, Doctors, Appointments, Billing.

    Input:   username = reception      password = wrong123
    Output:  "Wrong username or password."

**2. Registering a patient**

    Input:   Full name = Aminata Kamara, Gender = Female, Date of birth = 1995-03-14,
             Phone = +232 76 123456, Blood group = O+   -> click Add
    Output:  "Saved: Aminata Kamara ..." and the patient appears in the table with an ID.

    Input:   Phone = 12   -> click Add
    Output:  "Phone must contain 7 to 15 digits, e.g. +232 76 123456."

**3. Paying a bill**

    Input:   Invoice balance Le 160.00, payment Le 100.00 by Orange Money
    Output:  Status changes to "Part paid", balance Le 60.00

    Input:   Payment Le 500.00 on a balance of Le 60.00
    Output:  "Payment of Le 500.00 is more than the balance of Le 60.00." (refused by the database)

**4. OOP demo without the window** (`python demo_console.py`)

    === 4. Abstract base class ===
    Cannot create a plain Person -> Can't instantiate abstract class Person ...

    === 8. Hospital edition: staff roles (inheritance + polymorphism + factory) ===
    DoctorUser        sees diagnoses: True  | pages: dashboard, patients, appointments, ...
    ReceptionistUser  sees diagnoses: False | pages: dashboard, patients, doctors, ...
    Can the receptionist delete a patient? False

## Demo accounts
| Username | Password | Role |
|---|---|---|
| admin | Arisa170 | Admin |
| dr.koroma | Doctor@2026 | Doctor |
| reception | Reception@2026 | Receptionist |
| pharmacy | Pharmacy@2026 | Pharmacist |

## Digital Public Goods (DPG) alignment
| DPG indicator | How this project meets it |
|---|---|
| 1. Relevance to the SDGs | Supports **SDG 3: Good Health and Well-being** with better records, medicine control and access to care |
| 2. Open licence | MIT licence (see the LICENSE file) |
| 3. Clear ownership | Group members are listed below; the code is in a public GitHub repository |
| 4. Platform independence | Only open-source tools (Python, PyQt6, PostgreSQL) that run on Windows, macOS and Linux |
| 5. Documentation | This README, setup steps, demo accounts, example usage and comments in the code |
| 6. Data in open formats | Every table can be exported to CSV; patient summaries and invoices are saved as PDF |
| 7. Privacy and applicable laws | Role-based access hides diagnoses from non-medical staff; passwords are hashed; the .env file is never uploaded |
| 8. Open standards and best practice | SQL standard, parameterised queries, transactions, Git version control |
| 9. Do no harm by design | All sample data is fictional; an audit log records every change; database rules stop dangerous mistakes |

## Project structure
| Folder or file | What it holds |
|---|---|
| main.py | Start here: splash, sign in, main window |
| models/ | The OOP classes |
| database/ | Connection and one repository class per table |
| gui/ | All PyQt6 windows, pages and dialogs |
| sql/ | PostgreSQL schema and scripts |
| security.py | Password hashing |
| record_manager.py | Dictionary-based store of objects |
| demo_console.py | Shows every OOP concept without the window |

## Group members
| Name | Student ID |
|---|---|
| Aroun Thomas Turay | 905006039 |
| Mamadu Jan Jalloh | 905006380 |
| Paul S. K. Bangura | 905006216 |
| Foday Turay | 905005733 |
| Mustapha Mansaray | 905005889 |

Examiner: Amandus Benjamin Coker

## Licence
MIT (open source)