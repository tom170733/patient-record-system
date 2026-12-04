-- 08_transactions.sql - BEGIN, COMMIT, ROLLBACK, SAVEPOINT
-- Run each line ONE AT A TIME (select it, then F5) and watch what happens.

-- ===== DEMO 1: COMMIT - two changes saved together =====
BEGIN;
UPDATE patients SET phone = '+232 76 123999' WHERE patient_id = 1;
INSERT INTO appointments (patient_id, doctor_id, scheduled_at, reason)
VALUES (1, 2, CURRENT_DATE + 8 + TIME '09:00', 'Follow-up after typhoid');
COMMIT;
SELECT patient_id, full_name, phone FROM patients WHERE patient_id = 1;


-- ===== DEMO 2: ROLLBACK - a big mistake is undone =====
BEGIN;
DELETE FROM medical_records;                              -- oops! deletes EVERY record
SELECT COUNT(*) AS records_now FROM medical_records;      -- shows 0
ROLLBACK;                                                 -- undo!
SELECT COUNT(*) AS records_after_rollback FROM medical_records;   -- all back


-- ===== DEMO 3: SAVEPOINT - undo only part of the work =====
BEGIN;
INSERT INTO doctors (full_name, gender, phone, specialization, staff_number)
VALUES ('Joseph Bockarie', 'Male', '+232 77 456456', 'Surgery', 'DOC-006');
SAVEPOINT before_wrong_entry;
INSERT INTO doctors (full_name, gender, phone, specialization, staff_number)
VALUES ('Wrong Entry', 'Male', '+232 77 000000', 'Other', 'DOC-999');
ROLLBACK TO SAVEPOINT before_wrong_entry;                 -- removes only 'Wrong Entry'
COMMIT;                                                   -- Joseph is saved
SELECT doctor_id, full_name, staff_number FROM doctors ORDER BY doctor_id;


-- ===== DEMO 4: a procedure that fails changes NOTHING =====
-- Find the 'Routine immunisation' appointment number (it is in the future)
SELECT appointment_id, scheduled_at, status FROM appointments
WHERE reason = 'Routine immunisation';
-- Use that number here (12 in our sample data). This gives an ERROR on purpose:
CALL complete_visit(12, 'Immunised', 'Measles vaccine', NULL);
-- Still 'Scheduled' and no new record: nothing was half-saved
SELECT appointment_id, status FROM appointments WHERE appointment_id = 12;


-- ===== DEMO 5: the same procedure succeeding - both changes saved =====
-- 'Skin rash' was yesterday, the visit happened but was not recorded yet
SELECT appointment_id, scheduled_at, status FROM appointments
WHERE reason = 'Skin rash';
-- Use that number here (10 in our sample data)
CALL complete_visit(10, 'Contact dermatitis', 'Hydrocortisone cream', 'Avoid the new soap');
-- Now the appointment is Completed AND a new medical record exists
SELECT appointment_id, status FROM appointments WHERE appointment_id = 10;
SELECT record_id, visit_date, diagnosis FROM medical_records ORDER BY record_id DESC LIMIT 1;