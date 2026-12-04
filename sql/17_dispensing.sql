ALTER TABLE prescriptions ADD COLUMN IF NOT EXISTS dispensed_at TIMESTAMP;
ALTER TABLE prescriptions ADD COLUMN IF NOT EXISTS dispensed_by VARCHAR(63);

CREATE OR REPLACE PROCEDURE dispense_prescription(input_prescription_id INTEGER)
LANGUAGE plpgsql
AS $$
DECLARE
    already_dispensed TIMESTAMP;
BEGIN
    SELECT dispensed_at INTO already_dispensed
    FROM prescriptions WHERE prescription_id = input_prescription_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Prescription % does not exist', input_prescription_id;
    END IF;
    IF already_dispensed IS NOT NULL THEN
        RAISE EXCEPTION 'This medicine was already dispensed on %', to_char(already_dispensed, 'YYYY-MM-DD HH24:MI');
    END IF;

    UPDATE prescriptions
    SET dispensed_at = CURRENT_TIMESTAMP,
        dispensed_by = COALESCE(NULLIF(current_setting('app.current_user', TRUE), ''), CURRENT_USER)
    WHERE prescription_id = input_prescription_id;
END;
$$;

CREATE OR REPLACE FUNCTION stop_deleting_dispensed()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF OLD.dispensed_at IS NOT NULL THEN
        RAISE EXCEPTION 'This medicine was already given to the patient, so it cannot be cancelled.';
    END IF;
    RETURN OLD;
END;
$$;

CREATE OR REPLACE TRIGGER stop_deleting_dispensed_prescription
    BEFORE DELETE ON prescriptions
    FOR EACH ROW EXECUTE FUNCTION stop_deleting_dispensed();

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
       prescriptions.prescribed_at,
       prescriptions.medicine_id,
       prescriptions.dispensed_at,
       prescriptions.dispensed_by,
       CASE WHEN prescriptions.dispensed_at IS NULL THEN 'Waiting' ELSE 'Dispensed' END AS status
FROM prescriptions
JOIN medical_records ON medical_records.record_id = prescriptions.record_id
JOIN patients        ON patients.patient_id      = medical_records.patient_id
JOIN doctors         ON doctors.doctor_id        = medical_records.doctor_id
JOIN medicines       ON medicines.medicine_id    = prescriptions.medicine_id;

SELECT status, COUNT(*) FROM v_prescriptions GROUP BY status;