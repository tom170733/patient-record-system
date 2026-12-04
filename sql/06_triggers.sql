CREATE TABLE IF NOT EXISTS audit_log (
audit_id    SERIAL       PRIMARY KEY,
table_name  VARCHAR(50)  NOT NULL,
operation   VARCHAR(10)  NOT NULL,
record_id   INTEGER      NOT NULL,
changed_by  VARCHAR(63)  NOT NULL DEFAULT CURRENT_USER,
changed_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
old_data    JSONB,
new_data    JSONB
);

CREATE OR REPLACE FUNCTION record_change_in_audit_log()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
old_values JSONB;
new_values JSONB;
BEGIN
IF TG_OP IN ('UPDATE', 'DELETE') THEN
old_values := to_jsonb(OLD);
END IF;
IF TG_OP IN ('INSERT', 'UPDATE') THEN
new_values := to_jsonb(NEW);
END IF;

INSERT INTO audit_log (table_name, operation, record_id, old_data, new_data)
VALUES (TG_TABLE_NAME, TG_OP,
(COALESCE(new_values, old_values) ->> TG_ARGV[0])::INTEGER,
old_values, new_values);
RETURN NULL;
END;
$$;

CREATE OR REPLACE TRIGGER audit_patients_changes
AFTER INSERT OR UPDATE OR DELETE ON patients
FOR EACH ROW EXECUTE FUNCTION record_change_in_audit_log('patient_id');

CREATE OR REPLACE TRIGGER audit_doctors_changes
AFTER INSERT OR UPDATE OR DELETE ON doctors
FOR EACH ROW EXECUTE FUNCTION record_change_in_audit_log('doctor_id');

CREATE OR REPLACE TRIGGER audit_appointments_changes
AFTER INSERT OR UPDATE OR DELETE ON appointments
FOR EACH ROW EXECUTE FUNCTION record_change_in_audit_log('appointment_id');

CREATE OR REPLACE TRIGGER audit_medical_records_changes
AFTER INSERT OR UPDATE OR DELETE ON medical_records
FOR EACH ROW EXECUTE FUNCTION record_change_in_audit_log('record_id');

CREATE OR REPLACE FUNCTION check_appointment_time()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
IF NEW.status = 'Scheduled'
AND NEW.scheduled_at < NOW()
AND (TG_OP = 'INSERT' OR NEW.scheduled_at IS DISTINCT FROM OLD.scheduled_at) THEN
RAISE EXCEPTION 'A new appointment cannot be booked in the past (%)', NEW.scheduled_at
USING ERRCODE = 'check_violation';
END IF;
RETURN NEW;
END;
$$;

CREATE OR REPLACE TRIGGER stop_past_appointments
BEFORE INSERT OR UPDATE ON appointments
FOR EACH ROW EXECUTE FUNCTION check_appointment_time();

CREATE OR REPLACE FUNCTION tidy_full_name()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
NEW.full_name := INITCAP(REGEXP_REPLACE(TRIM(NEW.full_name), '\s+', ' ', 'g'));
RETURN NEW;
END;
$$;

CREATE OR REPLACE TRIGGER tidy_patient_name
BEFORE INSERT OR UPDATE OF full_name ON patients
FOR EACH ROW EXECUTE FUNCTION tidy_full_name();

CREATE OR REPLACE TRIGGER tidy_doctor_name
BEFORE INSERT OR UPDATE OF full_name ON doctors
FOR EACH ROW EXECUTE FUNCTION tidy_full_name();