CREATE OR REPLACE VIEW v_appointments AS
SELECT appointments.*,
patients.full_name AS patient_name,
doctors.full_name  AS doctor_name
FROM appointments
JOIN patients ON patients.patient_id = appointments.patient_id
JOIN doctors  ON doctors.doctor_id   = appointments.doctor_id;

CREATE OR REPLACE VIEW v_medical_records AS
SELECT medical_records.*,
patients.full_name AS patient_name,
doctors.full_name  AS doctor_name
FROM medical_records
JOIN patients ON patients.patient_id = medical_records.patient_id
JOIN doctors  ON doctors.doctor_id   = medical_records.doctor_id;

CREATE OR REPLACE VIEW v_patient_summary AS
SELECT patients.patient_id,
patients.full_name,
patients.gender,
DATE_PART('year', AGE(patients.date_of_birth))::INT AS age,
patients.blood_group,
patients.phone,
COUNT(DISTINCT medical_records.record_id)          AS total_visits,
MAX(medical_records.visit_date)                    AS last_visit,
MIN(appointments.scheduled_at) FILTER (WHERE appointments.status = 'Scheduled'
                               AND appointments.scheduled_at >= NOW()) AS next_appointment
FROM patients
LEFT JOIN medical_records ON medical_records.patient_id = patients.patient_id
LEFT JOIN appointments    ON appointments.patient_id    = patients.patient_id
GROUP BY patients.patient_id;

CREATE OR REPLACE VIEW v_doctor_workload AS
SELECT doctors.doctor_id,
doctors.full_name,
doctors.specialization,
COUNT(appointments.appointment_id) FILTER (WHERE appointments.status = 'Scheduled') AS scheduled,
COUNT(appointments.appointment_id) FILTER (WHERE appointments.status = 'Completed') AS completed,
COUNT(appointments.appointment_id) FILTER (WHERE appointments.status = 'Cancelled') AS cancelled
FROM doctors
LEFT JOIN appointments ON appointments.doctor_id = doctors.doctor_id
GROUP BY doctors.doctor_id;

CREATE OR REPLACE VIEW v_upcoming_appointments AS
SELECT appointments.appointment_id,
appointments.scheduled_at,
patients.full_name AS patient_name,
patients.phone     AS patient_phone,
doctors.full_name  AS doctor_name,
doctors.specialization,
appointments.reason
FROM appointments
JOIN patients ON patients.patient_id = appointments.patient_id
JOIN doctors  ON doctors.doctor_id   = appointments.doctor_id
WHERE appointments.status = 'Scheduled' AND appointments.scheduled_at >= NOW()
ORDER BY appointments.scheduled_at;