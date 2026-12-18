"""Load raw JSON files from data/raw into the staging schema."""
import json
import logging
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

RAW_DIR = Path("data/raw")

logger = logging.getLogger(__name__)


def get_connection() -> psycopg.Connection:
    """Open a connection using the credentials from .env."""
    return psycopg.connect(
        host="localhost",
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        autocommit=True,
    )


def load_file(conn: psycopg.Connection, table: str, path: Path) -> int:
    """Replace the rows of one JSON file in a staging table; return the row count."""
    source_file = path.relative_to(RAW_DIR).as_posix()
    with open(path, encoding="utf-8") as file:
        items = json.load(file)

    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(f"DELETE FROM staging.{table} WHERE source_file = %s", (source_file,))
            with cur.copy(f"COPY staging.{table} (source_file, payload) FROM STDIN") as copy:
                for item in items:
                    copy.write_row((source_file, json.dumps(item, ensure_ascii=False)))
    return len(items)


def load_deputies(conn: psycopg.Connection) -> int:
    """Load the deputies file into staging; return the number of rows."""
    rows = load_file(conn, "deputies", RAW_DIR / "deputados_2024_2025.json")
    logger.info("Loaded %d deputy rows", rows)
    return rows


def load_history(conn: psycopg.Connection) -> int:
    """Load every history file into staging; return the number of rows."""
    paths = sorted((RAW_DIR / "historico").glob("*.json"))
    total = 0
    for position, path in enumerate(paths, start=1):
        total += load_file(conn, "deputy_history", path)
        if position % 100 == 0 or position == len(paths):
            logger.info("History: %d/%d files", position, len(paths))
    return total


def load_expenses(conn: psycopg.Connection) -> int:
    """Load every expenses file into staging; return the number of rows."""
    paths = sorted((RAW_DIR / "despesas").glob("*/*.json"))
    total = 0
    for position, path in enumerate(paths, start=1):
        total += load_file(conn, "expenses", path)
        if position % 100 == 0 or position == len(paths):
            logger.info("Expenses: %d/%d files", position, len(paths))
    return total


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    load_dotenv()
    with get_connection() as conn:
        deputies = load_deputies(conn)
        history = load_history(conn)
        expenses = load_expenses(conn)
    logger.info("Done: deputies=%d history=%d expenses=%d", deputies, history, expenses)

if __name__ == "__main__":
    main()