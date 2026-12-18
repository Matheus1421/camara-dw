"""Extract raw data from the Chamber of Deputies open data API."""
import json
import logging
import time
import sys
from pathlib import Path

import requests

BASE_URL = "https://dadosabertos.camara.leg.br/api/v2"
RAW_DIR = Path("data/raw")
START_DATE = "2024-01-01"
END_DATE = "2025-12-31"
YEARS = [2024, 2025]
TIMEOUT = 30
SLEEP_SECONDS = 0.3
MAX_RETRIES = 3

logger = logging.getLogger(__name__)


def get_json(url: str, params: dict | None = None) -> dict:
    """GET a URL with timeout and retries; return the parsed JSON."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(url, params=params, timeout=TIMEOUT)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as error:
            status = getattr(error.response, "status_code", None)
            client_error = status is not None and 400 <= status < 500 and status != 429
            if client_error or attempt == MAX_RETRIES:
                raise
            logger.warning(
                "Attempt %d/%d failed for %s: %s", attempt, MAX_RETRIES, url, error
            )
            time.sleep(2 ** attempt)


def get_all_pages(url: str, params: dict | None = None) -> list[dict]:
    items = []
    response = get_json(url, params)
    items += response["dados"]
    next_url = get_next_url(response)

    while next_url is not None:
        time.sleep(SLEEP_SECONDS)
        response = get_json(next_url)
        items += response["dados"]
        next_url = get_next_url(response)

    return items

def get_next_url(response: dict) -> str | None:
    for link in response.get("links", []):
        if link.get("rel") == "next":
            return link.get("href")
    return None


def extract_deputies() -> list[int]:
    deputies = get_all_pages(
        f"{BASE_URL}/deputados",
        {"dataInicio": START_DATE, "dataFim": END_DATE},
    )

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    path = RAW_DIR / "deputados_2024_2025.json"
    with open(path, "w", encoding="utf-8") as file:
        json.dump(deputies, file, ensure_ascii=False, indent=2)
    logger.info("Saved %d deputy rows to %s", len(deputies), path)

    return sorted({deputy["id"] for deputy in deputies})

def extract_history(deputy_id: int) -> None:
    path = RAW_DIR / "historico" / f"{deputy_id}.json"
    if path.exists():
        logger.info("History of deputy %d already downloaded, skipping", deputy_id)
        return

    history = get_all_pages(f"{BASE_URL}/deputados/{deputy_id}/historico")

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(history, file, ensure_ascii=False, indent=2)
    logger.info("Saved %d history rows of deputy %d to %s", len(history), deputy_id, path)


def extract_expenses(deputy_id: int, year: int) -> None:
    path = RAW_DIR / "despesas" / str(year) / f"{deputy_id}.json"
    if path.exists():
        logger.info("Expenses of deputy %d in %d already downloaded, skipping", deputy_id, year)
        return

    expenses = get_all_pages(
        f"{BASE_URL}/deputados/{deputy_id}/despesas",
        {"ano": year, "itens": 100},
    )
    for item in expenses:
        item["dep_id"] = deputy_id

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(expenses, file, ensure_ascii=False, indent=2)
    logger.info("Saved %d expense rows of deputy %d (%d) to %s", len(expenses), deputy_id, year, path)

def main(limit: int | None = None) -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    deputy_ids = extract_deputies()
    if limit is not None:
        deputy_ids = deputy_ids[:limit]
    total = len(deputy_ids)
    logger.info("Extracting history and expenses of %d deputies", total)

    for position, deputy_id in enumerate(deputy_ids, start=1):
        extract_history(deputy_id)
        for year in YEARS:
            extract_expenses(deputy_id, year)
        if position % 25 == 0 or position == total:
            logger.info("Progress: %d/%d deputies", position, total)

    logger.info("Done")


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    main(limit)