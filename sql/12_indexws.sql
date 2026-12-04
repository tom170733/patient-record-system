CREATE INDEX IF NOT EXISTS idx_prescriptions_record   ON prescriptions (record_id);
CREATE INDEX IF NOT EXISTS idx_prescriptions_medicine ON prescriptions (medicine_id);
CREATE INDEX IF NOT EXISTS idx_invoices_patient       ON invoices (patient_id);
CREATE INDEX IF NOT EXISTS idx_payments_invoice       ON payments (invoice_id);
CREATE INDEX IF NOT EXISTS idx_medicines_name_lower   ON medicines (LOWER(name));