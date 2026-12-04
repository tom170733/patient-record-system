INSERT INTO doctors (full_name, gender, phone, email, specialization, staff_number) VALUES
 ('Fatmata Conteh', 'Female', '+232 76 100200', 'f.conteh@clinic.example',  'Paediatrics',              'DOC-001'),
 ('Ibrahim Koroma', 'Male',   '+232 77 300400', 'i.koroma@clinic.example',  'General Practice',         'DOC-002'),
 ('Hawa Bangura',   'Female', '+232 78 500600', 'h.bangura@clinic.example', 'Internal Medicine',        'DOC-003'),
 ('Abdul Kamara',   'Male',   '+232 79 700800', NULL,                       'Obstetrics & Gynaecology', 'DOC-004'),
 ('Mariama Sesay',  'Female', '+232 30 900100', 'm.sesay@clinic.example',   'Cardiology',               'DOC-005');

INSERT INTO patients (full_name, gender, date_of_birth, phone, email, address, blood_group) VALUES
 ('Aminata Kamara',   'Female', '1995-04-12', '+232 76 123456', NULL,                     'Wilberforce, Freetown', 'O+'),
 ('Mohamed Sesay',    'Male',   '1988-11-03', '+232 79 654321', 'm.sesay@mail.example',   'Bo Town',               'A+'),
 ('Isatu Jalloh',     'Female', '2016-07-21', '+232 88 222333', NULL,                     'Makeni',                'B-'),
 ('Alhaji Turay',     'Male',   '1960-01-30', '+232 30 444555', NULL,                     'Kenema',                'Unknown'),
 ('Kadiatu Bah',      'Female', '2001-05-09', '+232 99 777888', 'k.bah@mail.example',     'Waterloo',              'B+'),
 ('Foday Mansaray',   'Male',   '1975-08-17', '+232 76 909090', NULL,                     'Lumley, Freetown',      'O-'),
 ('Zainab Koroma',    'Female', '1992-02-28', '+232 77 121212', NULL,                     'Port Loko',             'A-'),
 ('Ishmael Kargbo',   'Male',   '2010-12-05', '+232 78 343434', NULL,                     'Kissy, Freetown',       'AB+'),
 ('Hawanatu Fofanah', 'Female', '1983-06-14', '+232 79 565656', 'h.fofanah@mail.example', 'Kono',                  'O+'),
 ('Sahr Lebbie',      'Male',   '1999-09-23', '+232 30 787878', NULL,                     'Kailahun',              'A+'),
 ('Memunatu Kanu',    'Female', '2020-03-11', '+232 88 989898', NULL,                     'Lunsar',                'Unknown'),
 ('Osman Conteh',     'Male',   '1955-10-01', '+232 99 010101', NULL,                     'Kabala',                'B+');

INSERT INTO appointments (patient_id, doctor_id, scheduled_at, reason, status) VALUES
 ( 1, 2, CURRENT_DATE - 10 + TIME '09:00', 'Fever and headache',       'Completed'),
 ( 4, 3, CURRENT_DATE -  3 + TIME '14:00', 'Blood pressure review',    'Completed'),
 ( 3, 1, CURRENT_DATE - 30 + TIME '10:30', 'Cough and runny nose',     'Completed'),
 ( 6, 5, CURRENT_DATE - 21 + TIME '11:00', 'Chest pain on exertion',   'Completed'),
 ( 7, 4, CURRENT_DATE - 14 + TIME '09:30', 'Antenatal visit',          'Completed'),
 ( 8, 1, CURRENT_DATE -  7 + TIME '15:00', 'Stomach pain',             'Completed'),
 ( 9, 3, CURRENT_DATE - 45 + TIME '13:00', 'Diabetes check',           'Completed'),
 (12, 5, CURRENT_DATE -  5 + TIME '10:00', 'Irregular heartbeat',      'Completed'),
 ( 2, 2, CURRENT_DATE -  6 + TIME '16:00', 'Routine check-up',         'Cancelled'),
 ( 5, 2, CURRENT_DATE -  1 + TIME '11:30', 'Skin rash',                'Scheduled'),
 ( 1, 2, CURRENT_DATE +  1 + TIME '09:00', 'Follow-up check',          'Scheduled'),
 ( 3, 1, CURRENT_DATE +  2 + TIME '10:30', 'Routine immunisation',     'Scheduled'),
 ( 7, 4, CURRENT_DATE +  7 + TIME '09:30', 'Antenatal visit',          'Scheduled'),
 ( 4, 3, CURRENT_DATE + 27 + TIME '14:00', 'Blood pressure review',    'Scheduled'),
 (10, 2, CURRENT_DATE +  1 + TIME '10:00', 'Sports injury, left knee', 'Scheduled'),
 (11, 1, CURRENT_DATE +  3 + TIME '08:30', 'Child growth check',       'Scheduled'),
 ( 6, 5, CURRENT_DATE + 14 + TIME '11:00', 'Cardiology follow-up',     'Scheduled'),
 ( 9, 3, CURRENT_DATE +  4 + TIME '13:00', 'Diabetes review',          'Scheduled');

INSERT INTO medical_records (patient_id, doctor_id, visit_date, diagnosis, treatment, notes) VALUES
 ( 1, 2, CURRENT_DATE - 10, 'Malaria (uncomplicated)',     'ACT course, 3 days',          'Return if fever persists'),
 ( 4, 3, CURRENT_DATE -  3, 'Hypertension',                'Amlodipine 5mg daily',        'Review in 1 month'),
 ( 3, 1, CURRENT_DATE - 30, 'Upper respiratory infection', 'Rest and fluids',             NULL),
 ( 6, 5, CURRENT_DATE - 21, 'Stable angina',               'Aspirin, lifestyle advice',   'ECG booked'),
 ( 7, 4, CURRENT_DATE - 14, 'Normal pregnancy, 24 weeks',  'Iron and folic acid',         'Next visit in 3 weeks'),
 ( 8, 1, CURRENT_DATE -  7, 'Gastroenteritis',             'Oral rehydration salts',      'Advise clean water'),
 ( 9, 3, CURRENT_DATE - 45, 'Type 2 diabetes',             'Metformin 500mg twice daily', 'Diet counselling given'),
 (12, 5, CURRENT_DATE -  5, 'Atrial fibrillation',         'Referred for further tests',  'Urgent review if dizzy'),
 ( 1, 2, CURRENT_DATE - 90, 'Typhoid fever',               'Antibiotics, 7 days',         NULL),
 ( 4, 3, CURRENT_DATE - 60, 'Hypertension',                'Lifestyle advice',            'First diagnosis');