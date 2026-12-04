CREATE TABLE patients (
patient_id     SERIAL       PRIMARY KEY,
full_name      VARCHAR(100) NOT NULL,
gender         VARCHAR(10)  NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
date_of_birth  DATE         NOT NULL CHECK (date_of_birth <= CURRENT_DATE),
phone          VARCHAR(20)  NOT NULL,
email          VARCHAR(100),
address        VARCHAR(200),
blood_group    VARCHAR(7)   NOT NULL DEFAULT 'Unknown'
               CHECK (blood_group IN ('A+','A-','B+','B-','AB+','AB-','O+','O-','Unknown')),
created_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE doctors (
doctor_id      SERIAL       PRIMARY KEY,
full_name      VARCHAR(100) NOT NULL,
gender         VARCHAR(10)  NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
phone          VARCHAR(20)  NOT NULL,
email          VARCHAR(100),
specialization VARCHAR(50)  NOT NULL,
staff_number   VARCHAR(12)  NOT NULL UNIQUE,
created_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE appointments (
appointment_id SERIAL       PRIMARY KEY,
patient_id     INTEGER      NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
doctor_id      INTEGER      NOT NULL REFERENCES doctors(doctor_id)  ON DELETE RESTRICT,
scheduled_at   TIMESTAMP    NOT NULL,
reason         VARCHAR(200) NOT NULL,
status         VARCHAR(10)  NOT NULL DEFAULT 'Scheduled'
               CHECK (status IN ('Scheduled', 'Completed', 'Cancelled')),
created_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
CONSTRAINT uq_doctor_slot UNIQUE (doctor_id, scheduled_at)
);

CREATE TABLE medical_records (
record_id      SERIAL       PRIMARY KEY,
patient_id     INTEGER      NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
doctor_id      INTEGER      NOT NULL REFERENCES doctors(doctor_id)  ON DELETE RESTRICT,
visit_date     DATE         NOT NULL CHECK (visit_date <= CURRENT_DATE),
diagnosis      VARCHAR(200) NOT NULL,
treatment      TEXT,
notes          TEXT,
created_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);