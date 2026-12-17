CREATE TABLE IF NOT EXISTS dw.fact_expense (
    expense_key         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    competence_date_key INTEGER NOT NULL REFERENCES dw.dim_date (date_key),
    deputy_key          INTEGER NOT NULL REFERENCES dw.dim_deputy (deputy_key),
    supplier_key        INTEGER NOT NULL REFERENCES dw.dim_supplier (supplier_key),
    expense_type_key    INTEGER NOT NULL REFERENCES dw.dim_expense_type (expense_type_key),
    document_code       TEXT NOT NULL,
    document_number     TEXT,
    document_date       DATE,
    document_url        TEXT,
    document_amount     NUMERIC(14, 2) NOT NULL,
    disallowed_amount   NUMERIC(14, 2) NOT NULL DEFAULT 0,
    net_amount          NUMERIC(14, 2) NOT NULL,
    loaded_at           TIMESTAMP NOT NULL DEFAULT now(),
    CONSTRAINT chk_net_amount CHECK (net_amount = document_amount - disallowed_amount)
);