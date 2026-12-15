"""TF-IDF + Logistic Regression intent baseline for CampusDesk AI."""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
)
from sklearn.pipeline import FeatureUnion, Pipeline

LABELS = ["deadlines", "eligibility", "required_documents", "fees"]
RANDOM_SEED = 42


def load_dataset(dataset_path: Path) -> List[Dict[str, Any]]:
    data = json.loads(Path(dataset_path).read_text(encoding="utf-8"))
    return data


def split_dataset(data: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    splits = {"train": [], "validation": [], "test": []}
    for row in data:
        split = row["split"]
        if split not in splits:
            raise ValueError(f"Unknown split: {split}")
        splits[split].append(row)
    return splits


def _xy(rows: List[Dict[str, Any]]) -> tuple[list[str], list[str]]:
    return [r["text"] for r in rows], [r["intent"] for r in rows]


def build_pipeline(config: Dict[str, Any]) -> Pipeline:
    word = TfidfVectorizer(
        analyzer="word",
        ngram_range=tuple(config.get("word_ngram_range", (1, 2))),
        min_df=config.get("min_df", 1),
        lowercase=True,
    )
    char = TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=tuple(config.get("char_ngram_range", (3, 5))),
        min_df=config.get("min_df", 1),
        lowercase=True,
    )
    if config.get("use_char", True):
        features = FeatureUnion([("word", word), ("char", char)])
    else:
        features = FeatureUnion([("word", word)])
    # sklearn >=1.10 deprecates C in favor of alpha; support both.
    alpha = config.get("alpha")
    if alpha is None:
        alpha = 1.0 / float(config.get("C", 1.0))
    clf = LogisticRegression(
        alpha=alpha,
        max_iter=config.get("max_iter", 2000),
        solver="lbfgs",
        random_state=config.get("random_seed", RANDOM_SEED),
        class_weight=config.get("class_weight", None),
    )
    return Pipeline([("features", features), ("clf", clf)])


def evaluate_rows(model: Pipeline, rows: List[Dict[str, Any]], labels: List[str] = LABELS) -> Dict[str, Any]:
    texts, y_true = _xy(rows)
    y_pred = model.predict(texts).tolist()
    acc = accuracy_score(y_true, y_pred)
    macro_f1 = f1_score(y_true, y_pred, labels=labels, average="macro", zero_division=0)
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average=None, zero_division=0
    )
    per_intent = {}
    for i, label in enumerate(labels):
        per_intent[label] = {
            "precision": float(precision[i]),
            "recall": float(recall[i]),
            "f1": float(f1[i]),
            "support": int(support[i]),
        }
    cm = confusion_matrix(y_true, y_pred, labels=labels).tolist()

    # language breakdown (descriptive)
    by_lang = {}
    for lang in ["en", "pcm"]:
        lang_rows = [(t, yt, yp) for (t, yt, yp, row) in zip(texts, y_true, y_pred, rows) if row["language"] == lang]
        if not lang_rows:
            continue
        lt, ly, lp = zip(*lang_rows)
        by_lang[lang] = {
            "count": len(lt),
            "accuracy": float(accuracy_score(ly, lp)),
            "macro_f1": float(f1_score(ly, lp, labels=labels, average="macro", zero_division=0)),
            "note": "Descriptive only; small sample size.",
        }

    predictions = []
    probs = model.predict_proba(texts)
    classes = model.classes_.tolist()
    for row, pred, prob_vec in zip(rows, y_pred, probs):
        prob_map = {str(cls): float(p) for cls, p in zip(classes, prob_vec)}
        predictions.append({
            "sample_id": row["sample_id"],
            "text": row["text"],
            "intent": row["intent"],
            "language": row["language"],
            "split": row["split"],
            "predicted_intent": pred,
            "correct": pred == row["intent"],
            "confidence": float(max(prob_vec)),
            "probabilities": prob_map,
        })

    return {
        "sample_count": len(rows),
        "accuracy": float(acc),
        "macro_f1": float(macro_f1),
        "per_intent": per_intent,
        "confusion_matrix": {"labels": labels, "matrix": cm},
        "by_language": by_lang,
        "predictions": predictions,
    }


def _config_name(cfg: Dict[str, Any]) -> str:
    return f"word={cfg.get('word_ngram_range')}_char={cfg.get('char_ngram_range') if cfg.get('use_char') else 'off'}_C={cfg.get('C')}"


def train_and_select(
    dataset_path: Path,
    model_dir: Path,
    eval_dir: Path,
    random_seed: int = RANDOM_SEED,
) -> Dict[str, Any]:
    data = load_dataset(dataset_path)
    splits = split_dataset(data)
    train_rows, val_rows, test_rows = splits["train"], splits["validation"], splits["test"]
    # integrity checks
    train_ids = {r["sample_id"] for r in train_rows}
    val_ids = {r["sample_id"] for r in val_rows}
    test_ids = {r["sample_id"] for r in test_rows}
    assert train_ids.isdisjoint(val_ids)
    assert train_ids.isdisjoint(test_ids)
    assert val_ids.isdisjoint(test_ids)

    X_train, y_train = _xy(train_rows)

    candidate_configs = [
        {"use_char": True, "word_ngram_range": (1, 2), "char_ngram_range": (3, 5), "C": 1.0, "min_df": 1, "max_iter": 1000, "random_seed": random_seed},
        {"use_char": True, "word_ngram_range": (1, 2), "char_ngram_range": (3, 5), "C": 2.0, "min_df": 1, "max_iter": 1000, "random_seed": random_seed},
        {"use_char": False, "word_ngram_range": (1, 2), "char_ngram_range": (3, 5), "C": 1.0, "min_df": 1, "max_iter": 1000, "random_seed": random_seed},
        {"use_char": True, "word_ngram_range": (1, 1), "char_ngram_range": (3, 5), "C": 1.0, "min_df": 1, "max_iter": 1000, "random_seed": random_seed},
    ]

    comparisons = []
    best = None
    for cfg in candidate_configs:
        model = build_pipeline(cfg)
        model.fit(X_train, y_train)
        val_eval = evaluate_rows(model, val_rows)
        record = {
            "name": _config_name(cfg),
            "config": cfg,
            "validation_accuracy": val_eval["accuracy"],
            "validation_macro_f1": val_eval["macro_f1"],
            "validation_per_intent": val_eval["per_intent"],
        }
        comparisons.append(record)
        score = (val_eval["macro_f1"], val_eval["accuracy"])
        if best is None or score > best["score"]:
            best = {"score": score, "config": cfg, "record": record}

    assert best is not None
    final_config = best["config"]
    final_model = build_pipeline(final_config)
    final_model.fit(X_train, y_train)

    val_final = evaluate_rows(final_model, val_rows)
    test_final = evaluate_rows(final_model, test_rows)

    # save model artefacts
    model_dir = Path(model_dir)
    eval_dir = Path(eval_dir)
    model_dir.mkdir(parents=True, exist_ok=True)
    eval_dir.mkdir(parents=True, exist_ok=True)

    joblib.dump(final_model, model_dir / "model.joblib")
    (model_dir / "label_mapping.json").write_text(json.dumps({
        "labels": LABELS,
        "label_to_index": {l: i for i, l in enumerate(LABELS)},
        "index_to_label": {str(i): l for i, l in enumerate(LABELS)},
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (model_dir / "config.json").write_text(json.dumps({
        "model_type": "tfidf_logistic_regression",
        "library": "scikit-learn",
        "random_seed": random_seed,
        "labels": LABELS,
        "selected_config": final_config,
        "selection_metric": "validation_macro_f1_then_accuracy",
        "vectorizer": "FeatureUnion(word_tfidf + char_wb_tfidf)" if final_config.get("use_char") else "FeatureUnion(word_tfidf)",
        "classifier": "LogisticRegression(liblinear)",
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (model_dir / "metadata.json").write_text(json.dumps({
        "dataset_path": str(dataset_path),
        "train_count": len(train_rows),
        "validation_count": len(val_rows),
        "test_count": len(test_rows),
        "random_seed": random_seed,
        "selected_config_name": _config_name(final_config),
        "validation_metrics": {"accuracy": val_final["accuracy"], "macro_f1": val_final["macro_f1"]},
        "test_metrics": {"accuracy": test_final["accuracy"], "macro_f1": test_final["macro_f1"]},
        "notes": [
            "Model fitted on training split only.",
            "Validation split used for configuration selection.",
            "Test split used once for final evaluation.",
            "No transformer model downloaded or trained."
        ],
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # evaluation outputs
    def _summary(eval_result: Dict[str, Any]) -> Dict[str, Any]:
        return {k: v for k, v in eval_result.items() if k != "predictions"}

    metrics_payload = {
        "model": "tfidf_logistic_regression",
        "random_seed": random_seed,
        "selected_config": final_config,
        "selected_config_name": _config_name(final_config),
        "validation": _summary(val_final),
        "test": _summary(test_final),
        "config_comparisons": comparisons,
    }
    (eval_dir / "baseline_metrics.json").write_text(json.dumps(metrics_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (eval_dir / "baseline_confusion_matrix.json").write_text(json.dumps({
        "validation": val_final["confusion_matrix"],
        "test": test_final["confusion_matrix"],
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (eval_dir / "baseline_predictions.json").write_text(json.dumps({
        "validation": val_final["predictions"],
        "test": test_final["predictions"],
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return metrics_payload


def load_model(model_dir: Path) -> Pipeline:
    return joblib.load(Path(model_dir) / "model.joblib")


def predict_intent(text: Any, model: Optional[Pipeline] = None, model_dir: Optional[Path] = None) -> Dict[str, Any]:
    if model is None:
        if model_dir is None:
            model_dir = Path(__file__).resolve().parents[2] / "models" / "classifiers" / "tfidf_logistic_regression"
        model = load_model(model_dir)
    if text is None or not isinstance(text, str) or not text.strip():
        return {
            "ok": False,
            "error": "Input text must be a non-empty string.",
            "predicted_intent": None,
            "confidence": None,
            "probabilities": {label: 0.0 for label in LABELS},
        }
    probs = model.predict_proba([text])[0]
    classes = [str(c) for c in model.classes_.tolist()]
    prob_map = {cls: float(p) for cls, p in zip(classes, probs)}
    # ensure all labels present
    for label in LABELS:
        prob_map.setdefault(label, 0.0)
    pred = str(model.predict([text])[0])
    return {
        "ok": True,
        "error": None,
        "predicted_intent": pred,
        "confidence": float(max(probs)),
        "probabilities": prob_map,
    }
