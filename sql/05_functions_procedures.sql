DROP FUNCTION IF EXISTS fn_patient_age(DATE);
DROP FUNCTION IF EXISTS fn_patient_visit_count(INTEGER);
DROP FUNCTION IF EXISTS fn_doctor_schedule(INTEGER, DATE);
DROP PROCEDURE IF EXISTS sp_book_appointment(INTEGER, INTEGER, TIMESTAMP, VARCHAR);
DROP PROCEDURE IF EXISTS sp_complete_visit(INTEGER, VARCHAR, TEXT, TEXT);

CREATE OR REPLACE FUNCTION patient_age(input_date_of_birth DATE)
RETURNS INTEGER
LANGUAGE sql
AS $$
    SELECT DATE_PART('year', AGE(CURRENT_DATE, input_date_of_birth))::INTEGER;
$$;

CREATE OR REPLACE FUNCTION patient_visit_count(input_patient_id INTEGER)
RETURNS INTEGER
LANGUAGE sql
AS $$
    SELECT COUNT(*)::INTEGER FROM medical_records
    WHERE medical_records.patient_id = input_patient_id;
$$;

CREATE OR REPLACE FUNCTION doctor_schedule(input_doctor_id INTEGER, input_day DATE)
RETURNS TABLE (appointment_id INTEGER, start_time TIME, patient_name VARCHAR,
               reason VARCHAR, status VARCHAR)
LANGUAGE sql
AS $$
    SELECT appointments.appointment_id, appointments.scheduled_at::TIME,
           patients.full_name, appointments.reason, appointments.status
    FROM appointments
    JOIN patients ON patients.patient_id = appointments.patient_id
    WHERE appointments.doctor_id = input_doctor_id
      AND appointments.scheduled_at::DATE = input_day
    ORDER BY appointments.scheduled_at;
$$;

CREATE OR REPLACE PROCEDURE book_appointment(
    input_patient_id   INTEGER,
    input_doctor_id    INTEGER,
    input_scheduled_at TIMESTAMP,
    input_reason       VARCHAR)
LANGUAGE plpgsql
AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM patients WHERE patient_id = input_patient_id) THEN
        RAISE EXCEPTION 'Patient % does not exist', input_patient_id;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM doctors WHERE doctor_id = input_doctor_id) THEN
        RAISE EXCEPTION 'Doctor % does not exist', input_doctor_id;
    END IF;
    IF EXISTS (SELECT 1 FROM appointments
               WHERE doctor_id = input_doctor_id AND scheduled_at = input_scheduled_at) THEN
        RAISE EXCEPTION 'This doctor is already booked at %', input_scheduled_at;
    END IF;

    INSERT INTO appointments (patient_id, doctor_id, scheduled_at, reason)
    VALUES (input_patient_id, input_doctor_id, input_scheduled_at, input_reason);

    RAISE NOTICE 'Appointment booked for patient % with doctor %', input_patient_id, input_doctor_id;
END;
$$;

CREATE OR REPLACE PROCEDURE complete_visit(
    input_appointment_id INTEGER,
    input_diagnosis      VARCHAR,
    input_treatment      TEXT,
    input_notes          TEXT)
LANGUAGE plpgsql
AS $$
DECLARE
    chosen_appointment appointments%ROWTYPE;
BEGIN
    SELECT * INTO chosen_appointment FROM appointments
    WHERE appointment_id = input_appointment_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Appointment % does not exist', input_appointment_id;
    END IF;
    IF chosen_appointment.status <> 'Scheduled' THEN
        RAISE EXCEPTION 'Appointment % is already %', input_appointment_id, chosen_appointment.status;
    END IF;
    IF chosen_appointment.scheduled_at > NOW() THEN
        RAISE EXCEPTION 'Appointment % is in the future and cannot be completed yet', input_appointment_id;
    END IF;

    UPDATE appointments SET status = 'Completed' WHERE appointment_id = input_appointment_id;

    INSERT INTO medical_records (patient_id, doctor_id, visit_date, diagnosis, treatment, notes)
    VALUES (chosen_appointment.patient_id, chosen_appointment.doctor_id,
            chosen_appointment.scheduled_at::DATE, input_diagnosis, input_treatment, input_notes);

    RAISE NOTICE 'Visit % completed and recorded', input_appointment_id;
END;
$$;