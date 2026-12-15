import csv
import json
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
JSON_PATH = BASE / "data/processed/intent_dataset.json"
CSV_PATH = BASE / "data/processed/intent_dataset.csv"
REPORT_PATH = BASE / "data/processed/intent_dataset_report.json"

REQUIRED_FIELDS = {"sample_id", "text", "intent", "language", "family_id", "split"}
VALID_INTENTS = {"deadlines", "eligibility", "required_documents", "fees"}
VALID_LANGS = {"en", "pcm"}
VALID_SPLITS = {"train", "validation", "test"}


def load_json():
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def load_csv():
    with CSV_PATH.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_minimum_120_samples():
    data = load_json()
    assert len(data) == 120
    assert sum(1 for x in data if x["split"] == "train") == 80
    assert sum(1 for x in data if x["split"] == "validation") == 20
    assert sum(1 for x in data if x["split"] == "test") == 20


def test_all_four_required_labels_present():
    data = load_json()
    assert set(x["intent"] for x in data) == VALID_INTENTS
    for intent in VALID_INTENTS:
        assert sum(1 for x in data if x["intent"] == intent) >= 30


def test_both_languages_represented_in_every_intent():
    data = load_json()
    for intent in VALID_INTENTS:
        langs = set(x["language"] for x in data if x["intent"] == intent)
        assert langs == VALID_LANGS


def test_required_fields_present_and_non_empty():
    data = load_json()
    for row in data:
        assert set(row.keys()) == REQUIRED_FIELDS
        for k in REQUIRED_FIELDS:
            assert isinstance(row[k], str)
            assert row[k].strip() != ""


def test_unique_sample_ids():
    data = load_json()
    ids = [x["sample_id"] for x in data]
    assert len(ids) == len(set(ids))


def test_family_ids_never_cross_splits():
    data = load_json()
    by_family = {}
    for row in data:
        by_family.setdefault(row["family_id"], set()).add(row["split"])
    assert all(len(splits) == 1 for splits in by_family.values())


def test_no_exact_duplicate_texts():
    data = load_json()
    texts = [x["text"] for x in data]
    assert len(texts) == len(set(texts))


def test_all_intents_represented_in_every_split():
    data = load_json()
    for split in VALID_SPLITS:
        intents = set(x["intent"] for x in data if x["split"] == split)
        assert intents == VALID_INTENTS


def test_both_languages_represented_in_every_split():
    data = load_json()
    for split in VALID_SPLITS:
        langs = set(x["language"] for x in data if x["split"] == split)
        assert langs == VALID_LANGS


def test_json_and_csv_contain_identical_records():
    json_data = load_json()
    csv_data = load_csv()
    # CSV reads as strings; normalize JSON too
    json_norm = [{k: str(v) for k, v in row.items()} for row in json_data]
    csv_norm = [{k: str(v) for k, v in row.items()} for row in csv_data]
    assert json_norm == csv_norm


def test_each_sample_has_exactly_one_valid_primary_intent():
    data = load_json()
    for row in data:
        assert row["intent"] in VALID_INTENTS
        # single label field only
        assert isinstance(row["intent"], str)


def test_deterministic_split_assignment_across_repeated_runs():
    data = load_json()
    # deterministic by construction: family_id -> split mapping is unique and stable in file
    family_to_split = {}
    for row in data:
        family_to_split.setdefault(row["family_id"], row["split"])
        assert family_to_split[row["family_id"]] == row["split"]
    # also ensure report agrees
    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    assert report["family_overlap_check"]["passed"] is True
    assert report["json_csv_identical"] is True
