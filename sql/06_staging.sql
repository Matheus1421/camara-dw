CREATE TABLE IF NOT EXISTS staging.deputies (
    staging_id  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_file TEXT      NOT NULL,
    payload     JSONB     NOT NULL,
    loaded_at   TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS staging.deputy_history (
    staging_id  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_file TEXT      NOT NULL,
    payload     JSONB     NOT NULL,
    loaded_at   TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS staging.expenses (
    staging_id  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_file TEXT      NOT NULL,
    payload     JSONB     NOT NULL,
    loaded_at   TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_staging_deputies_source
    ON staging.deputies (source_file);
CREATE INDEX IF NOT EXISTS idx_staging_history_source
    ON staging.deputy_history (source_file);
CREATE INDEX IF NOT EXISTS idx_staging_expenses_source
    ON staging.expenses (source_file);