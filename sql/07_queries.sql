-- 07_queries.sql - queries for the presentation
-- Run them ONE AT A TIME: select a query with the mouse, then press F5.

-- ===== A. CRUD: Create, Read, Update, Delete =====

-- A1. CREATE: register a new patient
INSERT INTO patients (full_name, gender, date_of_birth, phone, address, blood_group)
VALUES ('Christiana Williams', 'Female', '1998-07-04', '+232 76 555444', 'Goderich, Freetown', 'A+')
RETURNING patient_id, full_name;

-- A2. READ: all patients, newest first
SELECT patient_id, full_name, gender, date_of_birth, phone, blood_group
FROM patients
ORDER BY patient_id DESC;

-- A3. UPDATE: the patient moved house
UPDATE patients
SET address = 'Aberdeen, Freetown'
WHERE full_name = 'Christiana Williams'
RETURNING patient_id, full_name, address;

-- A4. DELETE: remove the patient
DELETE FROM patients
WHERE full_name = 'Christiana Williams'
RETURNING patient_id, full_name;


-- ===== B. Searching and sorting =====

-- B1. Search by name, ignoring capital letters
SELECT patient_id, full_name, phone
FROM patients
WHERE LOWER(full_name) LIKE '%kamara%';

-- B2. Patients with blood group O
SELECT full_name, blood_group
FROM patients
WHERE blood_group IN ('O+', 'O-')
ORDER BY full_name;

-- B3. Children under 18 (uses our function)
SELECT full_name, date_of_birth, patient_age(date_of_birth) AS age
FROM patients
WHERE patient_age(date_of_birth) < 18
ORDER BY age;

-- B4. Appointments in the next 7 days
SELECT appointment_id, scheduled_at, reason
FROM appointments
WHERE scheduled_at BETWEEN NOW() AND NOW() + INTERVAL '7 days'
ORDER BY scheduled_at;


-- ===== C. JOINs: combining tables =====

-- C1. Every appointment with patient and doctor names
SELECT appointments.appointment_id, appointments.scheduled_at,
       patients.full_name AS patient, doctors.full_name AS doctor, appointments.status
FROM appointments
JOIN patients ON patients.patient_id = appointments.patient_id
JOIN doctors  ON doctors.doctor_id   = appointments.doctor_id
ORDER BY appointments.scheduled_at;

-- C2. One patient's full medical history (patient 1)
SELECT medical_records.visit_date, doctors.full_name AS doctor,
       doctors.specialization, medical_records.diagnosis, medical_records.treatment
FROM medical_records
JOIN doctors ON doctors.doctor_id = medical_records.doctor_id
WHERE medical_records.patient_id = 1
ORDER BY medical_records.visit_date DESC;

-- C3. Patients who have NEVER had a medical record (LEFT JOIN)
SELECT patients.patient_id, patients.full_name
FROM patients
LEFT JOIN medical_records ON medical_records.patient_id = patients.patient_id
WHERE medical_records.record_id IS NULL;


-- ===== D. Summaries: COUNT, GROUP BY, HAVING =====

-- D1. Number of patients per blood group
SELECT blood_group, COUNT(*) AS total_patients
FROM patients
GROUP BY blood_group
ORDER BY total_patients DESC;

-- D2. Number of appointments per status
SELECT status, COUNT(*) AS total
FROM appointments
GROUP BY status;

-- D3. Patients with more than one visit
SELECT patients.full_name, COUNT(medical_records.record_id) AS visits
FROM patients
JOIN medical_records ON medical_records.patient_id = patients.patient_id
GROUP BY patients.full_name
HAVING COUNT(medical_records.record_id) > 1;

-- D4. Most common diagnoses
SELECT diagnosis, COUNT(*) AS cases
FROM medical_records
GROUP BY diagnosis
ORDER BY cases DESC, diagnosis;


-- ===== E. Advanced queries =====

-- E1. Subquery: patients older than the average age
SELECT full_name, patient_age(date_of_birth) AS age
FROM patients
WHERE patient_age(date_of_birth) > (SELECT AVG(patient_age(date_of_birth)) FROM patients);

-- E2. Rank doctors by number of visits (WITH + window function)
WITH doctor_visits AS (
    SELECT doctor_id, COUNT(*) AS total FROM medical_records GROUP BY doctor_id
)
SELECT doctors.full_name, doctors.specialization,
       COALESCE(doctor_visits.total, 0) AS visits,
       RANK() OVER (ORDER BY COALESCE(doctor_visits.total, 0) DESC) AS ranking
FROM doctors
LEFT JOIN doctor_visits ON doctor_visits.doctor_id = doctors.doctor_id;

-- E3. Age groups with CASE
SELECT full_name,
       CASE WHEN patient_age(date_of_birth) < 18 THEN 'Child'
            WHEN patient_age(date_of_birth) < 60 THEN 'Adult'
            ELSE 'Senior' END AS age_group
FROM patients
ORDER BY age_group, full_name;


-- ===== F. Views, functions, procedures, triggers, indexes =====

SELECT * FROM v_patient_summary;
SELECT * FROM v_doctor_workload;
SELECT * FROM v_upcoming_appointments;

SELECT patient_visit_count(1);
SELECT * FROM doctor_schedule(2, CURRENT_DATE + 1);

-- If this time is already taken, change 17:00 to another time
CALL book_appointment(5, 1, CURRENT_DATE + 6 + TIME '17:00', 'Routine check-up');

SELECT audit_id, table_name, operation, record_id, changed_by, changed_at
FROM audit_log ORDER BY audit_id DESC LIMIT 10;

SELECT tablename, indexname FROM pg_indexes
WHERE schemaname = 'public' ORDER BY tablename;