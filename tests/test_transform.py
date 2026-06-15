from datetime import date

from scripts.generate_sample_data import generate
from src.etl.extract import extract_sources
from src.etl.transform import DataQualityError, transform_sources


def test_generated_sources_transform_into_warehouse_frames(tmp_path):
    generate(tmp_path, seed=42, customer_count=25)
    sources = extract_sources(tmp_path)

    frames = transform_sources(sources, as_of=date.today())

    assert len(frames.customers) == 25
    assert len(frames.products) == 15
    assert len(frames.transactions) > 25
    assert frames.transactions["revenue"].ge(0).all()
    assert frames.transactions["profit"].notna().all()
    assert set(frames.channels["channel_group"]) <= {"Digital", "Physical", "Assisted"}
    assert frames.dates["date_key"].is_unique


def test_duplicate_transaction_is_rejected(tmp_path):
    generate(tmp_path, seed=7, customer_count=10)
    sources = extract_sources(tmp_path)
    sources["sales"].loc[1, "transaction_id"] = sources["sales"].loc[0, "transaction_id"]

    try:
        transform_sources(sources)
    except DataQualityError as exc:
        assert "duplicate" in str(exc).lower()
    else:
        raise AssertionError("Expected duplicate transaction validation to fail")

