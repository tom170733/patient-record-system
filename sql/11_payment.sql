CREATE TABLE IF NOT EXISTS payments (
payment_id   SERIAL        PRIMARY KEY,
invoice_id   INTEGER       NOT NULL REFERENCES invoices(invoice_id) ON DELETE CASCADE,
amount       NUMERIC(10,2) NOT NULL CHECK (amount > 0),
method       VARCHAR(20)   NOT NULL
             CHECK (method IN ('Cash', 'Orange Money', 'Afrimoney', 'Bank transfer', 'Card', 'Insurance')),
reference    VARCHAR(60),
paid_at      TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
received_by  VARCHAR(63)   NOT NULL
             DEFAULT COALESCE(NULLIF(current_setting('app.current_user', TRUE), ''), CURRENT_USER)
);