CREATE OR REPLACE FUNCTION record_change_in_audit_log()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
old_values JSONB;
new_values JSONB;
BEGIN
IF TG_OP IN ('UPDATE', 'DELETE') THEN
    old_values := to_jsonb(OLD) - 'password_hash';
    END IF;
IF TG_OP IN ('INSERT', 'UPDATE') THEN
    new_values := to_jsonb(NEW) - 'password_hash';
END IF;

INSERT INTO audit_log (table_name, operation, record_id, changed_by, old_data, new_data)
VALUES (TG_TABLE_NAME, TG_OP,
        (COALESCE(new_values, old_values) ->> TG_ARGV[0])::INTEGER,
         COALESCE(NULLIF(current_setting('app.current_user', TRUE), ''), CURRENT_USER),
          old_values, new_values);
RETURN NULL;
END;
$$;

CREATE OR REPLACE TRIGGER audit_staff_users_changes
    AFTER INSERT OR DELETE OR UPDATE OF username, full_name, role, doctor_id, password_hash, is_active
    ON staff_users
    FOR EACH ROW EXECUTE FUNCTION record_change_in_audit_log('user_id');
CREATE OR REPLACE TRIGGER audit_medicines_changes
    AFTER INSERT OR UPDATE OR DELETE ON medicines
    FOR EACH ROW EXECUTE FUNCTION record_change_in_audit_log('medicine_id');
CREATE OR REPLACE TRIGGER audit_prescriptions_changes
    AFTER INSERT OR UPDATE OR DELETE ON prescriptions
    FOR EACH ROW EXECUTE FUNCTION record_change_in_audit_log('prescription_id');
CREATE OR REPLACE TRIGGER audit_invoices_changes
    AFTER INSERT OR UPDATE OR DELETE ON invoices
    FOR EACH ROW EXECUTE FUNCTION record_change_in_audit_log('invoice_id');
CREATE OR REPLACE TRIGGER audit_payments_changes
    AFTER INSERT OR UPDATE OR DELETE ON payments
    FOR EACH ROW EXECUTE FUNCTION record_change_in_audit_log('payment_id');

CREATE OR REPLACE FUNCTION take_medicine_from_stock()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
medicine_name TEXT;
left_in_stock INTEGER;
BEGIN
UPDATE medicines
SET stock_quantity = stock_quantity - NEW.quantity
WHERE medicine_id = NEW.medicine_id AND stock_quantity >= NEW.quantity
RETURNING unit_price INTO NEW.unit_price;          

IF NOT FOUND THEN
SELECT name, stock_quantity INTO medicine_name, left_in_stock
FROM medicines WHERE medicine_id = NEW.medicine_id;
RAISE EXCEPTION 'Not enough % in stock (only % left).', medicine_name, left_in_stock
USING ERRCODE = 'check_violation';
END IF;
RETURN NEW;
END;
$$;

CREATE OR REPLACE TRIGGER take_stock_on_prescription
BEFORE INSERT ON prescriptions
FOR EACH ROW EXECUTE FUNCTION take_medicine_from_stock();

CREATE OR REPLACE FUNCTION return_medicine_to_stock()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
UPDATE medicines SET stock_quantity = stock_quantity + OLD.quantity
WHERE medicine_id = OLD.medicine_id;
RETURN NULL;
END;
$$;

CREATE OR REPLACE TRIGGER return_stock_on_cancel
AFTER DELETE ON prescriptions
FOR EACH ROW EXECUTE FUNCTION return_medicine_to_stock();

CREATE OR REPLACE FUNCTION stop_overpayment()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
still_owed NUMERIC(10,2);
BEGIN
SELECT invoices.total_amount - COALESCE(SUM(payments.amount), 0)
INTO still_owed
FROM invoices
LEFT JOIN payments ON payments.invoice_id = invoices.invoice_id
WHERE invoices.invoice_id = NEW.invoice_id
GROUP BY invoices.total_amount;

IF NEW.amount > still_owed THEN
RAISE EXCEPTION 'Payment of Le % is more than the balance of Le %.', NEW.amount, still_owed
USING ERRCODE = 'check_violation';
END IF;
RETURN NEW;
END;
$$;

CREATE OR REPLACE TRIGGER stop_overpayment_on_payment
BEFORE INSERT ON payments
FOR EACH ROW EXECUTE FUNCTION stop_overpayment();

CREATE OR REPLACE FUNCTION update_invoice_medicines_total()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
changed_record_id INTEGER := COALESCE(NEW.record_id, OLD.record_id);
BEGIN
UPDATE invoices
SET medicines_total = (SELECT COALESCE(SUM(quantity * unit_price), 0)
                       FROM prescriptions
                       WHERE prescriptions.record_id = changed_record_id)
WHERE invoices.record_id = changed_record_id;
RETURN NULL;
END;
$$;

CREATE OR REPLACE TRIGGER keep_invoice_up_to_date
AFTER INSERT OR DELETE ON prescriptions
FOR EACH ROW EXECUTE FUNCTION update_invoice_medicines_total();