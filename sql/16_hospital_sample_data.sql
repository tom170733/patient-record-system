INSERT INTO medicines (name, form, strength, unit_price, stock_quantity, reorder_level) VALUES
 ('Paracetamol',                   'Tablet',  '500 mg',        0.50, 900, 200),
 ('Artemether/Lumefantrine (ACT)', 'Tablet',  '20/120 mg',     2.50, 360, 100),
 ('Amoxicillin',                   'Capsule', '500 mg',        1.50, 400, 100),
 ('Oral Rehydration Salts',        'Sachet',  '20.5 g',        3.00, 150,  50),
 ('Metformin',                     'Tablet',  '500 mg',        1.00, 500, 100),
 ('Amlodipine',                    'Tablet',  '5 mg',          1.20, 300, 100),
 ('Ferrous Sulphate + Folic Acid', 'Tablet',  '200/0.4 mg',    0.40, 600, 150),
 ('Ibuprofen',                     'Tablet',  '400 mg',        0.60, 450, 100),
 ('Ciprofloxacin',                 'Tablet',  '500 mg',        2.00,  60,  80),
 ('Hydrocortisone Cream',          'Cream',   '1% (15 g)',    25.00,  18,  10),
 ('Aspirin',                       'Tablet',  '75 mg',         0.30, 250, 100),
 ('Zinc Sulphate',                 'Tablet',  '20 mg',         0.50,  35,  50),
 ('Salbutamol Inhaler',            'Inhaler', '100 mcg',      60.00,   8,  10),
 ('Metronidazole',                 'Tablet',  '400 mg',        0.80, 220, 100),
 ('Paracetamol Syrup',             'Syrup',   '120 mg/5 ml',  18.00,  40,  20)
ON CONFLICT (name) DO NOTHING;

-- Sample staff accounts. Passwords (change them after the first login!):
--   admin / Arisa170        dr.koroma / Doctor@2026      dr.conteh / Doctor@2026
--   reception / Reception@2026        pharmacy / Pharmacy@2026
INSERT INTO staff_users (username, full_name, role, doctor_id, password_hash) VALUES
 ('admin', 'System Administrator', 'Admin', NULL,
  'pbkdf2_sha256$200000$1a678b0880ee49f576a558f9deb2fcb7$5ecbe60e5fe7a26a769372a0d5a96c1197e2cd8da9dada94700a0309d9f8ad65'),
 ('dr.koroma', 'Dr. Ibrahim Koroma', 'Doctor',
  (SELECT doctor_id FROM doctors WHERE staff_number = 'DOC-002'),
  'pbkdf2_sha256$200000$bbdc5de9fcffa187c34325cc9e98f396$dd19b398853ca34588915a7dd24b04cfa2d7be28772b01a2ccfb6f1f082a8b2c'),
 ('dr.conteh', 'Dr. Fatmata Conteh', 'Doctor',
  (SELECT doctor_id FROM doctors WHERE staff_number = 'DOC-001'),
  'pbkdf2_sha256$200000$256a98e232dceda47620944827a31b08$ee384b33c690c335b6435cdfdc3a3f5f17ff66a7e0aa7e652bd3f7d0c523f884'),
 ('reception', 'Mariatu Kanu', 'Receptionist', NULL,
  'pbkdf2_sha256$200000$876965c04b8acc5f4094d868b77e9404$35f60da00a4413ef7abffe8144da5198f7ce20f41add99c9ccbc5aca1ec5c6d9'),
 ('pharmacy', 'Abu Bakarr Jalloh', 'Pharmacist', NULL,
  'pbkdf2_sha256$200000$0e8d46e9d31d73fdb4a05fa45bf82c65$689bb03bbfd71350183d2d9513c0b83c6b87b9356c9614ccd18b81424fcea1f1')
ON CONFLICT ((LOWER(username))) DO NOTHING;

-- Prescriptions for some past visits (only the first time this script runs)
INSERT INTO prescriptions (record_id, medicine_id, quantity, dosage)
SELECT medical_records.record_id, medicines.medicine_id, sample.quantity, sample.dosage
FROM (VALUES
('Malaria (uncomplicated)',     'Artemether/Lumefantrine (ACT)', 24, '4 tablets twice a day for 3 days'),
('Malaria (uncomplicated)',     'Paracetamol',                   18, '2 tablets three times a day'),
('Hypertension',                'Amlodipine',                    30, '1 tablet every morning'),
('Gastroenteritis',             'Oral Rehydration Salts',         6, '1 sachet after each loose stool'),
('Gastroenteritis',             'Zinc Sulphate',                 10, '1 tablet daily for 10 days'),
('Type 2 diabetes',             'Metformin',                     60, '1 tablet twice a day with food'),
('Normal pregnancy, 24 weeks',  'Ferrous Sulphate + Folic Acid', 30, '1 tablet daily'),
('Stable angina',               'Aspirin',                       30, '1 tablet daily after food'),
('Upper respiratory infection', 'Paracetamol Syrup',              1, '5 ml three times a day')
) AS sample(diagnosis, medicine_name, quantity, dosage)
JOIN LATERAL (SELECT record_id FROM medical_records
WHERE medical_records.diagnosis = sample.diagnosis
ORDER BY visit_date DESC LIMIT 1) AS medical_records ON TRUE
JOIN medicines ON medicines.name = sample.medicine_name
WHERE NOT EXISTS (SELECT 1 FROM prescriptions);

DO $$
DECLARE
visit RECORD;
new_invoice INTEGER;
counter INTEGER := 0;
BEGIN
IF EXISTS (SELECT 1 FROM invoices) THEN
RETURN;
END IF;
FOR visit IN SELECT record_id FROM medical_records
WHERE visit_date >= CURRENT_DATE - 50 ORDER BY visit_date LOOP
counter := counter + 1;
new_invoice := NULL;
CALL create_invoice_for_visit(visit.record_id, 100.00, new_invoice);
IF counter % 3 = 1 THEN          
INSERT INTO payments (invoice_id, amount, method)
SELECT new_invoice, total_amount, 'Orange Money' FROM invoices WHERE invoice_id = new_invoice;
ELSIF counter % 3 = 2 THEN       
INSERT INTO payments (invoice_id, amount, method) VALUES (new_invoice, 50.00, 'Cash');
END IF;                          -- the rest stay unpaid
END LOOP;
END $$;