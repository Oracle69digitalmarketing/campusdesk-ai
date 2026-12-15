import json
from pathlib import Path

from app.classification.baseline import (
    LABELS,
    RANDOM_SEED,
    build_pipeline,
    evaluate_rows,
    load_dataset,
    load_model,
    predict_intent,
    split_dataset,
    train_and_select,
    _xy,
)

BASE = Path(__file__).resolve().parents[1]
DATASET = BASE / "data/processed/intent_dataset.json"
MODEL_DIR = BASE / "models/classifiers/tfidf_logistic_regression"
EVAL_DIR = BASE / "data/evaluation"


def test_dataset_loading_and_split_integrity():
    data = load_dataset(DATASET)
    splits = split_dataset(data)
    assert len(splits["train"]) == 80
    assert len(splits["validation"]) == 20
    assert len(splits["test"]) == 20
    train_ids = {r["sample_id"] for r in splits["train"]}
    val_ids = {r["sample_id"] for r in splits["validation"]}
    test_ids = {r["sample_id"] for r in splits["test"]}
    assert train_ids.isdisjoint(val_ids)
    assert train_ids.isdisjoint(test_ids)
    assert val_ids.isdisjoint(test_ids)
    # family integrity
    fam_split = {}
    for r in data:
        fam_split.setdefault(r["family_id"], r["split"])
        assert fam_split[r["family_id"]] == r["split"]


def test_training_uses_only_training_split():
    data = load_dataset(DATASET)
    splits = split_dataset(data)
    train_rows = splits["train"]
    X_train, y_train = _xy(train_rows)
    model = build_pipeline({"use_char": True, "word_ngram_range": (1,2), "char_ngram_range": (3,5), "C":1.0, "min_df":1, "max_iter":1000, "random_seed":RANDOM_SEED})
    model.fit(X_train, y_train)
    # The model is fit only on train rows; verify by evaluating on train texts equals known count and no leakage by construction.
    # Also ensure train rows do not include val/test sample ids.
    train_ids = {r["sample_id"] for r in train_rows}
    other_ids = {r["sample_id"] for r in splits["validation"] + splits["test"]}
    assert train_ids.isdisjoint(other_ids)
    # predictions work on held-out rows without refit
    val_eval = evaluate_rows(model, splits["validation"])
    assert val_eval["sample_count"] == 20


def test_model_predicts_only_valid_intent_labels():
    model = load_model(MODEL_DIR)
    data = load_dataset(DATASET)
    texts = [r["text"] for r in data]
    preds = model.predict(texts)
    assert set(preds).issubset(set(LABELS))


def test_inference_works_after_reload_and_returns_probabilities():
    model = load_model(MODEL_DIR)
    res = predict_intent("When is the bursary deadline?", model=model)
    assert res["ok"] is True
    assert res["predicted_intent"] in LABELS
    assert isinstance(res["confidence"], float)
    assert set(res["probabilities"].keys()) == set(LABELS)
    assert abs(sum(res["probabilities"].values()) - 1.0) < 1e-6


def test_english_and_pidgin_inputs_accepted():
    model = load_model(MODEL_DIR)
    en = predict_intent("What documents do I need for bursary application?", model=model)
    pcm = predict_intent("Which documents I need for bursary application?", model=model)
    assert en["ok"] is True and en["predicted_intent"] in LABELS
    assert pcm["ok"] is True and pcm["predicted_intent"] in LABELS


def test_empty_input_handled():
    model = load_model(MODEL_DIR)
    for bad in ["", "   ", None]:
        res = predict_intent(bad, model=model)
        assert res["ok"] is False
        assert res["predicted_intent"] is None
        assert res["confidence"] is None
        assert set(res["probabilities"].keys()) == set(LABELS)


def test_evaluation_metrics_and_confusion_matrix():
    model = load_model(MODEL_DIR)
    data = load_dataset(DATASET)
    test_rows = [r for r in data if r["split"] == "test"]
    ev = evaluate_rows(model, test_rows)
    assert ev["sample_count"] == 20
    assert 0.0 <= ev["accuracy"] <= 1.0
    assert 0.0 <= ev["macro_f1"] <= 1.0
    cm = ev["confusion_matrix"]
    assert cm["labels"] == LABELS
    assert len(cm["matrix"]) == 4
    assert all(len(row) == 4 for row in cm["matrix"])
    assert sum(sum(row) for row in cm["matrix"]) == 20
    # per intent supports sum to 20
    assert sum(v["support"] for v in ev["per_intent"].values()) == 20


def test_saved_metrics_files_exist_and_consistent():
    metrics = json.loads((EVAL_DIR / "baseline_metrics.json").read_text(encoding="utf-8"))
    cm = json.loads((EVAL_DIR / "baseline_confusion_matrix.json").read_text(encoding="utf-8"))
    preds = json.loads((EVAL_DIR / "baseline_predictions.json").read_text(encoding="utf-8"))
    assert metrics["test"]["sample_count"] == 20
    assert metrics["validation"]["sample_count"] == 20
    assert cm["test"]["labels"] == LABELS
    assert len(preds["test"]) == 20
    assert len(preds["validation"]) == 20


def test_reproducibility_under_documented_seed(tmp_path):
    # train twice to temp dirs and compare predictions
    import shutil
    m1 = tmp_path / "m1"
    e1 = tmp_path / "e1"
    m2 = tmp_path / "m2"
    e2 = tmp_path / "e2"
    train_and_select(DATASET, m1, e1, random_seed=42)
    train_and_select(DATASET, m2, e2, random_seed=42)
    p1 = json.loads((e1 / "baseline_predictions.json").read_text())["test"]
    p2 = json.loads((e2 / "baseline_predictions.json").read_text())["test"]
    assert [x["predicted_intent"] for x in p1] == [x["predicted_intent"] for x in p2]
    assert [x["sample_id"] for x in p1] == [x["sample_id"] for x in p2]
