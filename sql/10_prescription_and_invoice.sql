CREATE TABLE IF NOT EXISTS prescriptions (
prescription_id SERIAL        PRIMARY KEY,
record_id       INTEGER       NOT NULL REFERENCES medical_records(record_id) ON DELETE CASCADE,
medicine_id     INTEGER       NOT NULL REFERENCES medicines(medicine_id)     ON DELETE RESTRICT,
quantity        INTEGER       NOT NULL CHECK (quantity > 0),
dosage          VARCHAR(150)  NOT NULL,
unit_price      NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (unit_price >= 0),
prescribed_at   TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS invoices (
invoice_id       SERIAL        PRIMARY KEY,
patient_id       INTEGER       NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
record_id        INTEGER       UNIQUE REFERENCES medical_records(record_id) ON DELETE SET NULL,
issued_on        DATE          NOT NULL DEFAULT CURRENT_DATE,
consultation_fee NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (consultation_fee >= 0),
medicines_total  NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (medicines_total >= 0),
total_amount     NUMERIC(10,2) GENERATED ALWAYS AS (consultation_fee + medicines_total) STORED,
notes            TEXT,
created_at       TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
);