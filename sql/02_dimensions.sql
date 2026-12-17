CREATE TABLE IF NOT EXISTS dw.dim_expense_type (
    expense_type_key  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    expense_type_name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS dw.dim_supplier (
    supplier_key  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    supplier_doc  TEXT NOT NULL UNIQUE,
    supplier_name TEXT,
    person_type   TEXT CHECK (person_type IN ('PJ', 'PF'))
);

CREATE TABLE IF NOT EXISTS dw.dim_deputy (
    deputy_key     INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    deputy_id      INTEGER NOT NULL,
    name           TEXT NOT NULL,
    electoral_name TEXT,
    party_acronym  TEXT,
    state_acronym  CHAR(2),
    valid_from     DATE NOT NULL,
    valid_to       DATE NOT NULL DEFAULT '9999-12-31',
    is_current     BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE (deputy_id, valid_from)
);