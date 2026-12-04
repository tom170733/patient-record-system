CREATE INDEX idx_appointments_patient ON appointments (patient_id);
CREATE INDEX idx_appointments_doctor  ON appointments (doctor_id);
CREATE INDEX idx_records_patient      ON medical_records (patient_id);
CREATE INDEX idx_records_doctor       ON medical_records (doctor_id);

CREATE INDEX idx_patients_name        ON patients (full_name);
CREATE INDEX idx_patients_phone       ON patients (phone);

CREATE INDEX idx_patients_name_lower  ON patients (LOWER(full_name));

CREATE INDEX idx_appointments_time    ON appointments (scheduled_at);
CREATE INDEX idx_records_visit_date   ON medical_records (visit_date);

CREATE INDEX idx_appointments_open    ON appointments (scheduled_at)
    WHERE status = 'Scheduled';