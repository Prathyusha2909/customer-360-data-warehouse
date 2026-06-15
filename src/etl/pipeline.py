from __future__ import annotations

import json
import logging
from pathlib import Path

from sqlalchemy import create_engine

from src.config import get_settings
from src.etl.extract import extract_sources
from src.etl.load import execute_sql_file, load_warehouse
from src.etl.transform import transform_sources

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def run_pipeline() -> dict[str, int]:
    settings = get_settings()
    logger.info("Extracting source files from %s", settings.raw_data_dir)
    sources = extract_sources(settings.raw_data_dir)
    logger.info("Validating and transforming source data")
    frames = transform_sources(sources)

    engine = create_engine(settings.database_url, pool_pre_ping=True)
    sql_dir = Path(__file__).resolve().parents[2] / "sql"
    logger.info("Creating warehouse schema")
    execute_sql_file(engine, sql_dir / "01_schema.sql")
    logger.info("Loading dimensions and facts")
    load_warehouse(engine, frames)
    execute_sql_file(engine, sql_dir / "02_views.sql")
    execute_sql_file(engine, sql_dir / "03_powerbi_views.sql")
    engine.dispose()

    logger.info("ETL completed: %s", json.dumps(frames.quality_summary, sort_keys=True))
    return frames.quality_summary


if __name__ == "__main__":
    run_pipeline()

