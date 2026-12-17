CREATE INDEX IF NOT EXISTS idx_fact_expense_date
    ON dw.fact_expense (competence_date_key);
CREATE INDEX IF NOT EXISTS idx_fact_expense_deputy
    ON dw.fact_expense (deputy_key);
CREATE INDEX IF NOT EXISTS idx_fact_expense_supplier
    ON dw.fact_expense (supplier_key);
CREATE INDEX IF NOT EXISTS idx_fact_expense_type
    ON dw.fact_expense (expense_type_key);