CREATE OR REPLACE FUNCTION patient_balance(input_patient_id INTEGER)
RETURNS NUMERIC
LANGUAGE sql
AS $$
SELECT COALESCE(SUM(invoices.total_amount), 0)
- COALESCE((SELECT SUM(payments.amount)
FROM payments
JOIN invoices AS paid_invoices ON paid_invoices.invoice_id = payments.invoice_id
WHERE paid_invoices.patient_id = input_patient_id), 0)
FROM invoices
WHERE invoices.patient_id = input_patient_id;
$$;

CREATE OR REPLACE PROCEDURE create_invoice_for_visit(
input_record_id        INTEGER,
input_consultation_fee NUMERIC,
INOUT new_invoice_id   INTEGER DEFAULT NULL)
LANGUAGE plpgsql
AS $$
DECLARE
visit         medical_records%ROWTYPE;
medicine_cost NUMERIC(10,2);
BEGIN
SELECT * INTO visit FROM medical_records WHERE record_id = input_record_id;
IF NOT FOUND THEN
RAISE EXCEPTION 'Medical record % does not exist', input_record_id;
END IF;
IF EXISTS (SELECT 1 FROM invoices WHERE record_id = input_record_id) THEN
RAISE EXCEPTION 'This visit already has an invoice';
END IF;

SELECT COALESCE(SUM(quantity * unit_price), 0) INTO medicine_cost
FROM prescriptions WHERE record_id = input_record_id;

INSERT INTO invoices (patient_id, record_id, consultation_fee, medicines_total)
VALUES (visit.patient_id, input_record_id, input_consultation_fee, medicine_cost)
RETURNING invoice_id INTO new_invoice_id;

RAISE NOTICE 'Invoice % created: Le %', new_invoice_id, input_consultation_fee + medicine_cost;
END;
$$;