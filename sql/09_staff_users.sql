CREATE TABLE IF NOT EXISTS staff_users (
user_id        SERIAL       PRIMARY KEY,
username       VARCHAR(40)  NOT NULL,
full_name      VARCHAR(100) NOT NULL,
role           VARCHAR(20)  NOT NULL
               CHECK (role IN ('Admin', 'Doctor', 'Receptionist', 'Pharmacist')),
doctor_id      INTEGER      REFERENCES doctors(doctor_id) ON DELETE RESTRICT,
password_hash  VARCHAR(200) NOT NULL,
is_active      BOOLEAN      NOT NULL DEFAULT TRUE,
last_login     TIMESTAMP,
created_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
CONSTRAINT doctor_account_needs_doctor CHECK (role <> 'Doctor' OR doctor_id IS NOT NULL)
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_staff_username ON staff_users (LOWER(username));

CREATE TABLE IF NOT EXISTS medicines (
medicine_id    SERIAL        PRIMARY KEY,
name           VARCHAR(100)  NOT NULL UNIQUE,
form           VARCHAR(20)   NOT NULL
               CHECK (form IN ('Tablet', 'Capsule', 'Syrup', 'Injection', 'Cream',
                               'Sachet', 'Inhaler', 'Drops')),
strength       VARCHAR(30),
unit_price     NUMERIC(10,2) NOT NULL CHECK (unit_price >= 0),     -- in New Leones (SLE)
stock_quantity INTEGER       NOT NULL DEFAULT 0  CHECK (stock_quantity >= 0),
reorder_level  INTEGER       NOT NULL DEFAULT 20 CHECK (reorder_level >= 0),
created_at     TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
);
