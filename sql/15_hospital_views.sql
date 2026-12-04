CREATE OR REPLACE VIEW v_invoice_balances AS
SELECT invoices.invoice_id,
invoices.patient_id,
patients.full_name                               AS patient_name,
invoices.record_id,
medical_records.diagnosis,
invoices.issued_on,
invoices.consultation_fee,
invoices.medicines_total,
invoices.total_amount,
COALESCE(SUM(payments.amount), 0)                  AS amount_paid,
invoices.total_amount - COALESCE(SUM(payments.amount), 0) AS balance,
CASE WHEN COALESCE(SUM(payments.amount), 0) = 0 THEN 'Unpaid'
WHEN COALESCE(SUM(payments.amount), 0) < invoices.total_amount THEN 'Part paid'
ELSE 'Paid' END                                 AS status
FROM invoices
JOIN patients             ON patients.patient_id = invoices.patient_id
LEFT JOIN medical_records ON medical_records.record_id = invoices.record_id
LEFT JOIN payments        ON payments.invoice_id = invoices.invoice_id
GROUP BY invoices.invoice_id, patients.full_name, medical_records.diagnosis;

CREATE OR REPLACE VIEW v_prescriptions AS
SELECT prescriptions.prescription_id,
prescriptions.record_id,
medical_records.patient_id,
patients.full_name                               AS patient_name,
doctors.full_name                                AS doctor_name,
medical_records.visit_date,
medicines.name                                   AS medicine_name,
medicines.strength,
medicines.form,
prescriptions.quantity,
prescriptions.dosage,
prescriptions.unit_price,
prescriptions.quantity * prescriptions.unit_price AS line_total,
prescriptions.prescribed_at
FROM prescriptions
JOIN medical_records ON medical_records.record_id = prescriptions.record_id
JOIN patients        ON patients.patient_id      = medical_records.patient_id
JOIN doctors         ON doctors.doctor_id        = medical_records.doctor_id
JOIN medicines       ON medicines.medicine_id    = prescriptions.medicine_id;

CREATE OR REPLACE VIEW v_low_stock AS
SELECT medicine_id, name, strength, form, stock_quantity, reorder_level
FROM medicines
WHERE stock_quantity <= reorder_level
ORDER BY stock_quantity;

CREATE OR REPLACE VIEW v_visits_per_day AS
SELECT calendar.day::DATE               AS visit_day,
       COUNT(medical_records.record_id) AS visits
FROM generate_series(CURRENT_DATE - 13, CURRENT_DATE, INTERVAL '1 day') AS calendar(day)
LEFT JOIN medical_records ON medical_records.visit_date = calendar.day::DATE
GROUP BY calendar.day
ORDER BY calendar.day;

CREATE OR REPLACE VIEW v_top_diagnoses AS
SELECT diagnosis, COUNT(*) AS cases
FROM medical_records
GROUP BY diagnosis
ORDER BY cases DESC, diagnosis
LIMIT 6;

-- Today's appointments for the dashboard
CREATE OR REPLACE VIEW v_todays_appointments AS
SELECT appointments.appointment_id,
appointments.scheduled_at::TIME AS start_time,
patients.full_name              AS patient_name,
doctors.full_name               AS doctor_name,
doctors.doctor_id,
appointments.reason,
appointments.status
FROM appointments
JOIN patients ON patients.patient_id = appointments.patient_id
JOIN doctors  ON doctors.doctor_id   = appointments.doctor_id
WHERE appointments.scheduled_at::DATE = CURRENT_DATE
ORDER BY appointments.scheduled_at;

CREATE OR REPLACE VIEW v_patient_timeline AS
SELECT appointments.patient_id,
appointments.scheduled_at                     AS happened_at,
'Appointment'                                 AS event_type,
appointments.reason || ' (' || appointments.status || ')' AS description,
doctors.full_name                             AS doctor_name
FROM appointments
JOIN doctors ON doctors.doctor_id = appointments.doctor_id
UNION ALL
SELECT medical_records.patient_id,
medical_records.visit_date::TIMESTAMP,
'Visit',
medical_records.diagnosis || COALESCE(' - ' || NULLIF(medical_records.treatment, ''), ''),
doctors.full_name
FROM medical_records
JOIN doctors ON doctors.doctor_id = medical_records.doctor_id
UNION ALL
SELECT patient_id, prescribed_at, 'Medicine',
medicine_name || ' ' || COALESCE(strength, '') || ' x' || quantity || ' - ' || dosage,
doctor_name
FROM v_prescriptions
UNION ALL
SELECT patient_id, issued_on::TIMESTAMP, 'Invoice',
'Invoice ' || invoice_id || ': Le ' || total_amount || ' (' || status || ')',
 NULL
FROM v_invoice_balances
UNION ALL
SELECT invoices.patient_id, payments.paid_at, 'Payment',
'Le ' || payments.amount || ' by ' || payments.method,
NULL
FROM payments
JOIN invoices ON invoices.invoice_id = payments.invoice_id;