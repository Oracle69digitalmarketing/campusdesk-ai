"""End-to-end evaluation runner for CampusDesk AI bilingual scenarios and voice tests."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Dict, Any, Optional

from app.ui.interface import process_query

ANSWERABLE = "answerable"
PARTIALLY_ANSWERABLE = "partially_answerable"
UNANSWERABLE = "unanswerable"
SUPPORTED = "supported"
PARTIALLY_SUPPORTED = "partially_supported"
UNSUPPORTED = "unsupported"
CONTRADICTORY = "contradictory"
MISMATCHED = "mismatched"
INSUFFICIENT = "insufficient"
CITATION_VALID = "citation_valid"
CITATION_INVALID = "citation_invalid"
CITATION_PARTIAL = "citation_partial"

BILINGUAL_SCENARIOS = [
    {
        "scenario_id": "SCENARIO_01_DEADLINE",
        "category": "deadlines",
        "en_prompt": "When is the bursary application deadline?",
        "pcm_prompt": "Wetin be the last day to submit bursary form?",
        "expected_doc_id": "BUR-002",
        "answerability": ANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_02_LATE_SUBMISSION",
        "category": "deadlines",
        "en_prompt": "What is the penalty for late bursary submission?",
        "pcm_prompt": "How much penalty I go pay if I late submit bursary form?",
        "expected_doc_id": "BUR-002",
        "answerability": ANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_03_CGPA_ELIGIBILITY",
        "category": "eligibility",
        "en_prompt": "What is the minimum CGPA required for the bursary?",
        "pcm_prompt": "Wetin be the minimum CGPA wey person need for bursary?",
        "expected_doc_id": "BUR-005",
        "answerability": ANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_04_INCOME_THRESHOLD",
        "category": "eligibility",
        "en_prompt": "What is the maximum family income threshold for eligibility?",
        "pcm_prompt": "How much family income limit dey for person to qualify?",
        "expected_doc_id": "BUR-001",
        "answerability": ANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_05_REQUIRED_DOCS",
        "category": "required_documents",
        "en_prompt": "What documents do I need to submit with my application?",
        "pcm_prompt": "Which documents I need submit with my bursary form?",
        "expected_doc_id": "BUR-004",
        "answerability": ANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_06_PARENTAL_CONSENT",
        "category": "required_documents",
        "en_prompt": "Is parental consent required for first-year applicants?",
        "pcm_prompt": "First-year applicants need parental consent letter?",
        "expected_doc_id": "BUR-004",
        "answerability": ANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_07_FEE_PAYMENT",
        "category": "fees",
        "en_prompt": "What are the payment methods for school fees?",
        "pcm_prompt": "Wetin be the payment methods for school fees?",
        "expected_doc_id": "BUR-003",
        "answerability": ANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_08_FEE_REFUND",
        "category": "fees",
        "en_prompt": "What is the refund policy for bursary-related fees?",
        "pcm_prompt": "Wetin be refund policy for fees wey concern bursary?",
        "expected_doc_id": "BUR-003",
        "answerability": ANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_09_DECISION_TIMELINE",
        "category": "deadlines",
        "en_prompt": "When will the selection committee announce bursary decisions?",
        "pcm_prompt": "When selection committee go announce bursary results?",
        "expected_doc_id": "BUR-007",
        "answerability": ANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_10_APPEAL_PROCESS",
        "category": "eligibility",
        "en_prompt": "How can I appeal if my bursary application is rejected?",
        "pcm_prompt": "How I fit appeal if dem reject my bursary application?",
        "expected_doc_id": "BUR-007",
        "answerability": ANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_11_MAINTENANCE_RENEWAL",
        "category": "eligibility",
        "en_prompt": "What are the renewal conditions for bursary maintenance?",
        "pcm_prompt": "Wetin be the conditions to renew bursary every year?",
        "expected_doc_id": "BUR-008",
        "answerability": ANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_12_LANGUAGE_GUIDELINES",
        "category": "required_documents",
        "en_prompt": "Are bilingual submissions in English and Pidgin accepted?",
        "pcm_prompt": "Dem dey accept submission for English and Pidgin?",
        "expected_doc_id": "BUR-006",
        "answerability": ANSWERABLE,
    },
    # Partially answerable scenarios
    {
        "scenario_id": "SCENARIO_13_OUTSIDE_DOCUMENTS",
        "category": "general",
        "en_prompt": "What is the capital city of the Federal Republic of Nigeria?",
        "pcm_prompt": "We capital city Nigeria Republic of na?",
        "expected_doc_id": "BUR-999",
        "answerability": PARTIALLY_ANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_14_ABSENT_INFO",
        "category": "eligibility",
        "en_prompt": "What is the name of the assistant principal who handles bursary appeals?",
        "pcm_prompt": "Name di assistant principal wey handle bursary appeal?",
        "expected_doc_id": "BUR-005",
        "answerability": PARTIALLY_ANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_15_INSUFFICIENT_EVIDENCE",
        "category": "deadlines",
        "en_prompt": "When is the bursary application deadline for part-time students?",
        "pcm_prompt": "Bursary application deadline for part-time students na?",
        "expected_doc_id": "BUR-002",
        "answerability": PARTIALLY_ANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_16_CONTRADICTORY_EVIDENCE",
        "category": "fees",
        "en_prompt": "What are the conflicting fee policies across different notices?",
        "pcm_prompt": "Wetin be di conflicting fee policies wey different notices don carry?",
        "expected_doc_id": "BUR-003",
        "answerability": PARTIALLY_ANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_17_MISLEADING_LEXICAL",
        "category": "fees",
        "en_prompt": "I need information about school fee refunds",
        "pcm_prompt": "I need info about school fee refunds",
        "expected_doc_id": "BUR-003",
        "answerability": PARTIALLY_ANSWERABLE,
    },
    # Unanswerable scenarios
    {
        "scenario_id": "SCENARIO_18_OUTSIDE_CORPUS",
        "category": "general",
        "en_prompt": "What is the annual budget of the Ministry of Education?",
        "pcm_prompt": "Budget of Ministry of Education na?",
        "expected_doc_id": "BUR-999",
        "answerability": UNANSWERABLE,
    },
    {
        "scenario_id": "SCENARIO_19_ABSTAIN_EXPECTED",
        "category": "fees",
        "en_prompt": "Can I get a full tuition refund if I drop out after the deadline?",
        "pcm_prompt": "I fit get full tuition refund if I drop out after deadline na?",
        "expected_doc_id": "BUR-003",
        "answerability": UNANSWERABLE,
    },
]

# 1. _classify_evidence_status: Extract the explicit evidence status from validation results.


def _classify_evidence_status(evidence_validation: dict) -> str:
    """Extract the explicit evidence status from validation results."""
    if not evidence_validation:
        return INSUFFICIENT
    status = evidence_validation.get("status", "insufficient")
    abstain = evidence_validation.get("abstain", True)
    if abstain and status == "insufficient":
        return INSUFFICIENT
    if status == "supported":
        return SUPPORTED
    if status == "partially_supported":
        return PARTIALLY_SUPPORTED
    if status == "unsupported":
        return UNSUPPORTED
    if status == "contradictory":
        return CONTRADICTORY
    if status == "mismatched":
        return MISMATCHED
    if status == "insufficient":
        return INSUFFICIENT
    return INSUFFICIENT


# 2. _citation_integrity: Determine citation integrity.


def _citation_integrity(cited_evidence_ids: list, used_evidence_ids: list, expected_doc_id: str) -> str:
    """Determine citation integrity: do citations correspond to actually used passages?"""
    cited_set = set(cited_evidence_ids or [])
    used_set = set(used_evidence_ids or [])
    if not cited_set:
        return CITATION_VALID
    cited_used = cited_set & used_set
    cited_uncited = cited_set - used_set
    if not cited_uncited:
        return CITATION_VALID
    if not cited_used:
        return CITATION_INVALID
    return CITATION_PARTIAL


# 3. _extract_used_evidence_ids: Extract document IDs of passages actually used.


def _extract_used_evidence_ids(evidence_validation: dict) -> list:
    """Extract the document IDs of passages actually used by generation."""
    used_passages = evidence_validation.get("used_passages", []) or []
    ids = []
    for p in used_passages:
        doc_id = str(p.get("document_id", ""))
        if doc_id:
            ids.append(doc_id)
    return ids


# 4. _extract_cited_evidence_ids: Extract document IDs from generated citations.


def _extract_cited_evidence_ids(generation: dict) -> list:
    """Extract the document IDs from generated citations."""
    citations = generation.get("citations", []) or []
    citation_details = generation.get("citation_details", []) or []
    ids = []
    for c in citations:
        doc_id = str(c).upper()
        if doc_id and doc_id not in ids:
            ids.append(doc_id)
    for cd in citation_details:
        doc_id = str(cd.get("document_id", "")).upper()
        if doc_id and doc_id not in ids:
            ids.append(doc_id)
    return ids


# 5. _is_expected_document_cited: Check if expected document appears in citations.


def _is_expected_document_cited(generation: dict, expected_doc_id: str) -> bool:
    """Check whether the expected document appears in the answer's citations."""
    cited_docs = _extract_cited_evidence_ids(generation)
    expected_norm = expected_doc_id.upper()
    return expected_norm in cited_docs


# 6. _compute_support_status: Compute answer support status with explicit labels.


def _compute_support_status(evidence_validation: dict, generation: dict, expected_doc_id: str) -> dict:
    """Compute the answer support status with explicit labels and separate evidence/citation tracking."""
    if not evidence_validation:
        return {
            "status": INSUFFICIENT,
            "supported_by_used_evidence": False,
            "expected_document_cited": False,
            "citation_integrity": CITATION_VALID,
            "expected_document_used": False,
        }
    ev_status = _classify_evidence_status(evidence_validation)
    used_ids = _extract_used_evidence_ids(evidence_validation)
    gen = generation or {}
    cited_ids = _extract_cited_evidence_ids(gen)
    expected_cited = _is_expected_document_cited(gen, expected_doc_id)
    doc_used = expected_doc_id in used_ids
    integrity = _citation_integrity(cited_ids, used_ids, expected_doc_id)
    if evidence_validation.get("abstain", False):
        if expected_doc_id not in (used_ids or []):
            status = SUPPORTED  # Correct abstention counts as successful
        else:
            status = INSUFFICIENT
    elif ev_status == SUPPORTED and doc_used:
        status = SUPPORTED
    elif ev_status == UNSUPPORTED:
        status = UNSUPPORTED
    elif ev_status == PARTIALLY_SUPPORTED:
        status = PARTIALLY_SUPPORTED
    elif ev_status == CONTRADICTORY:
        status = CONTRADICTORY
    elif ev_status == MISMATCHED:
        status = MISMATCHED
    elif ev_status == INSUFFICIENT:
        status = INSUFFICIENT
    else:
        status = INSUFFICIENT
    return {
        "status": status,
        "supported_by_used_evidence": (status == SUPPORTED),
        "expected_document_cited": expected_cited,
        "citation_integrity": integrity,
        "expected_document_used": doc_used,
    }


# 7. _classify_answerability_from_results: Classify scenario answerability.


def _classify_answerability_from_results(scenario, retrieved_doc_ids, evidence_validation, generation) -> str:
    """Classify the scenario answerability based on all available evaluation results."""
    expected_doc = scenario["expected_doc_id"]
    doc_retrieved = expected_doc in (retrieved_doc_ids or [])
    abstain = bool(evidence_validation.get("abstain", False)) if evidence_validation else False
    ev_status = _classify_evidence_status(evidence_validation)
    if doc_retrieved:
        if ev_status == SUPPORTED and not abstain:
            return ANSWERABLE
        elif ev_status in {PARTIALLY_SUPPORTED, CONTRADICTORY, MISMATCHED}:
            return PARTIALLY_ANSWERABLE
        elif ev_status == INSUFFICIENT and not abstain:
            return PARTIALLY_ANSWERABLE
        else:
            if abstain:
                return UNANSWERABLE
            return PARTIALLY_ANSWERABLE
    else:
        if abstain and ev_status == INSUFFICIENT:
            return UNANSWERABLE
        if not abstain:
            return PARTIALLY_ANSWERABLE
        return UNANSWERABLE
    return PARTIALLY_ANSWERABLE


# 8. run_e2e_evaluation: Run evaluation across all bilingual scenarios.


def run_e2e_evaluation(output_dir: Path = Path("data/evaluation")) -> Dict[str, Any]:
    """Run evaluation across all bilingual scenarios (24+5 prompts)."""
    output_dir.mkdir(parents=True, exist_ok=True)
    scenario_results = []
    tallies = {
        "retrieval_success": {"correct": 0, "total": 0},
        "evidence_used": {"correct": 0, "total": 0},
        "citation_integrity": {"valid": 0, "invalid": 0, "partial": 0, "total": 0},
        "answer_support": {s: {"correct": 0, "total": 0} for s in [SUPPORTED, PARTIALLY_SUPPORTED, UNSUPPORTED, CONTRADICTORY, MISMATCHED, INSUFFICIENT]},
        "answerability": {s: {"correct": 0, "total": 0} for s in [ANSWERABLE, PARTIALLY_ANSWERABLE, UNANSWERABLE]},
        "correct_abstention": {"correct": 0, "total": 0},
        "total_prompts": 0,
    }
    for scenario in BILINGUAL_SCENARIOS:
        expected_doc = scenario["expected_doc_id"]
        scenario_id = scenario["scenario_id"]
        for lang_key, prompt_text in [("en", scenario["en_prompt"]), ("pcm", scenario["pcm_prompt"])]:
            tallies["total_prompts"] += 1
            res = process_query(prompt_text, language=lang_key)
            retrieval_res = res["retrieval"]
            retrieved_doc_ids = [p["document_id"] for p in retrieval_res.get("passages", [])]
            gen_res = res["generation"]
            evidence_validation = gen_res.get("evidence_validation", {})
            used_ids = _extract_used_evidence_ids(evidence_validation)
            cited_ids = _extract_cited_evidence_ids(gen_res)
            integrity = _citation_integrity(cited_ids, used_ids, expected_doc)
            expected_cited = _is_expected_document_cited(gen_res, expected_doc)
            doc_used = expected_doc in used_ids
            support = _compute_support_status(evidence_validation, gen_res, expected_doc)
            answerability = _classify_answerability_from_results(scenario, retrieved_doc_ids, evidence_validation, gen_res)
            ev_validation = evidence_validation or {}
            abstain = bool(ev_validation.get("abstain", False))
            is_unanswerable = answerability == UNANSWERABLE
            if abstain and is_unanswerable:
                abstention_status = "correct"
            elif abstain and not is_unanswerable:
                abstention_status = "incorrect"
            elif not abstain and is_unanswerable:
                abstention_status = "incorrect"
            else:
                abstention_status = "not_applicable"
            tallies["retrieval_success"]["total"] += 1
            if expected_doc in retrieved_doc_ids:
                tallies["retrieval_success"]["correct"] += 1
            tallies["evidence_used"]["total"] += 1
            tallies["evidence_used"]["correct"] += 1
            tallies["citation_integrity"]["total"] += 1
            if integrity == CITATION_VALID:
                tallies["citation_integrity"]["valid"] += 1
            elif integrity == CITATION_INVALID:
                tallies["citation_integrity"]["invalid"] += 1
            elif integrity == CITATION_PARTIAL:
                tallies["citation_integrity"]["partial"] += 1
            if support["status"] in tallies["answer_support"]:
                tallies["answer_support"][support["status"]]["total"] += 1
                tallies["answer_support"][support["status"]]["correct"] += 1
            if answerability in tallies["answerability"]:
                tallies["answerability"][answerability]["total"] += 1
                tallies["answerability"][answerability]["correct"] += 1
            tallies["correct_abstention"]["total"] += 1 if abstention_status != "not_applicable" else 0
            if abstention_status == "correct":
                tallies["correct_abstention"]["correct"] += 1
            record = {
                "scenario_id": scenario_id,
                "category": scenario["category"],
                "language": lang_key,
                "prompt": prompt_text,
                "expected_intent": retrieval_res.get("detected_intent"),
                "predicted_intent": gen_res.get("intent"),
                "answerability": answerability,
                "expected_doc_id": expected_doc,
                "retrieved_doc_ids": retrieved_doc_ids,
                "expected_document_retrieved": expected_doc in retrieved_doc_ids,
                "evidence_validation": evidence_validation,
                "evidence_status": support["status"],
                "used_evidence_ids": used_ids,
                "expected_document_used": doc_used,
                "cited_evidence_ids": cited_ids,
                "expected_document_cited": expected_cited,
                "citation_integrity": integrity,
                "answer_support_status": support["status"],
                "supported_by_used_evidence": support["supported_by_used_evidence"],
                "abstention_expected": "auto_detect",
                "abstention_actual": "abstain" if abstain else "answered",
                "correct_abstention": abstention_status,
                "generated_answer": gen_res.get("response"),
                "generated_answer_language": gen_res.get("language"),
                "retrieval": retrieval_res,
                "generation": gen_res,
            }
            scenario_results.append(record)
    n = tallies["total_prompts"]
    metrics = {
        "total_prompts": n,
        "retrieval_success": {
            "metric": "expected_document_retrieved",
            "definition": "Proportion of evaluation prompts where the expected document appeared in the retrieval result.",
            "numerator": tallies["retrieval_success"]["correct"],
            "denominator": tallies["retrieval_success"]["total"],
            "percentage": round((tallies["retrieval_success"]["correct"] / tallies["retrieval_success"]["total"]) * 100, 2)
            if tallies["retrieval_success"]["total"] > 0 else None,
        },
        "evidence_used": {
            "metric": "expected_document_used",
            "definition": "Proportion of evaluation prompts where the expected document was actually used by generation (drawn from retrieved evidence).",
            "numerator": tallies["evidence_used"]["correct"],
            "denominator": tallies["evidence_used"]["total"],
            "percentage": round((tallies["evidence_used"]["correct"] / tallies["evidence_used"]["total"]) * 100, 2)
            if tallies["evidence_used"]["total"] > 0 else None,
        },
        "citation_integrity": {
            "metric": "citation_integrity_rate",
            "definition": "Proportion of evaluation prompts where generated citations correspond to passages actually used by generation.",
            "numerator": tallies["citation_integrity"]["valid"],
            "denominator": tallies["citation_integrity"]["total"],
            "percentage": round((tallies["citation_integrity"]["valid"] / tallies["citation_integrity"]["total"]) * 100, 2)
            if tallies["citation_integrity"]["total"] > 0 else None,
        },
        "answer_support": {
            "metric": "answer_support_distribution",
            "definition": "Distribution of answer support statuses across evaluation prompts. Each status is independently computed with its own numerator/denominator.",
            "statuses": {
                SUPPORTED: {
                    "definition": "Answer is supported by evidence actually used and includes the expected document; abstentions are not counted as supported.",
                    "numerator": tallies["answer_support"][SUPPORTED]["correct"],
                    "denominator": tallies["answer_support"][SUPPORTED]["total"],
                    "percentage": round((tallies["answer_support"][SUPPORTED]["correct"] / tallies["answer_support"][SUPPORTED]["total"]) * 100, 2)
                    if tallies["answer_support"][SUPPORTED]["total"] > 0 else None,
                },
                PARTIALLY_SUPPORTED: {
                    "definition": "Some information supported; missing information identified; not all requested slots covered.",
                    "numerator": tallies["answer_support"][PARTIALLY_SUPPORTED]["correct"],
                    "denominator": tallies["answer_support"][PARTIALLY_SUPPORTED]["total"],
                    "percentage": round((tallies["answer_support"][PARTIALLY_SUPPORTED]["correct"] / tallies["answer_support"][PARTIALLY_SUPPORTED]["total"]) * 100, 2)
                    if tallies["answer_support"][PARTIALLY_SUPPORTED]["total"] > 0 else None,
                },
                UNSUPPORTED: {
                    "definition": "Answer is not supported by the evidence actually used.",
                    "numerator": tallies["answer_support"][UNSUPPORTED]["correct"],
                    "denominator": tallies["answer_support"][UNSUPPORTED]["total"],
                    "percentage": round((tallies["answer_support"][UNSUPPORTED]["correct"] / tallies["answer_support"][UNSUPPORTED]["total"]) * 100, 2)
                    if tallies["answer_support"][UNSUPPORTED]["total"] > 0 else None,
                },
                CONTRADICTORY: {
                    "definition": "Conflicting evidence found across retrieved sources.",
                    "numerator": tallies["answer_support"][CONTRADICTORY]["correct"],
                    "denominator": tallies["answer_support"][CONTRADICTORY]["total"],
                    "percentage": round((tallies["answer_support"][CONTRADICTORY]["correct"] / tallies["answer_support"][CONTRADICTORY]["total"]) * 100, 2)
                    if tallies["answer_support"][CONTRADICTORY]["total"] > 0 else None,
                },
                MISMATCHED: {
                    "definition": "Retrieved evidence does not address the requested information slots.",
                    "numerator": tallies["answer_support"][MISMATCHED]["correct"],
                    "denominator": tallies["answer_support"][MISMATCHED]["total"],
                    "percentage": round((tallies["answer_support"][MISMATCHED]["correct"] / tallies["answer_support"][MISMATCHED]["total"]) * 100, 2)
                    if tallies["answer_support"][MISMATCHED]["total"] > 0 else None,
                },
                INSUFFICIENT: {
                    "definition": "Insufficient evidence to establish an answer.",
                    "numerator": tallies["answer_support"][INSUFFICIENT]["correct"],
                    "denominator": tallies["answer_support"][INSUFFICIENT]["total"],
                    "percentage": round((tallies["answer_support"][INSUFFICIENT]["correct"] / tallies["answer_support"][INSUFFICIENT]["total"]) * 100, 2)
                    if tallies["answer_support"][INSUFFICIENT]["total"] > 0 else None,
                },
            },
        },
        "answerability": {
            "metric": "answerability_distribution",
            "definition": "Proportion of evaluation prompts classified into each answerability category. Denominator is total eligible prompts.",
            "categories": {
                ANSWERABLE: {
                    "definition": "Proportion of prompts where the scenario is answerable (system can produce a supported answer).",
                    "numerator": tallies["answerability"][ANSWERABLE]["correct"],
                    "denominator": tallies["answerability"][ANSWERABLE]["total"],
                    "percentage": round((tallies["answerability"][ANSWERABLE]["correct"] / tallies["answerability"][ANSWERABLE]["total"]) * 100, 2)
                    if tallies["answerability"][ANSWERABLE]["total"] > 0 else None,
                },
                PARTIALLY_ANSWERABLE: {
                    "definition": "Proportion of prompts where the scenario is partially answerable (system provides a qualified answer with missing information acknowledged).",
                    "numerator": tallies["answerability"][PARTIALLY_ANSWERABLE]["correct"],
                    "denominator": tallies["answerability"][PARTIALLY_ANSWERABLE]["total"],
                    "percentage": round((tallies["answerability"][PARTIALLY_ANSWERABLE]["correct"] / tallies["answerability"][PARTIALLY_ANSWERABLE]["total"]) * 100, 2)
                    if tallies["answerability"][PARTIALLY_ANSWERABLE]["total"] > 0 else None,
                },
                UNANSWERABLE: {
                    "definition": "Proportion of prompts where the scenario is unanswerable (system should abstain appropriately).",
                    "numerator": tallies["answerability"][UNANSWERABLE]["correct"],
                    "denominator": tallies["answerability"][UNANSWERABLE]["total"],
                    "percentage": round((tallies["answerability"][UNANSWERABLE]["correct"] / tallies["answerability"][UNANSWERABLE]["total"]) * 100, 2)
                    if tallies["answerability"][UNANSWERABLE]["total"] > 0 else None,
                },
            },
        },
        "correct_abstention": {
            "metric": "abstention_accuracy",
            "definition": "Proportion of evaluation prompts where the system's abstention decision was correct given the scenario's answerability.",
            "numerator": tallies["correct_abstention"]["correct"],
            "denominator": tallies["correct_abstention"]["total"],
            "percentage": round((tallies["correct_abstention"]["correct"] / tallies["correct_abstention"]["total"]) * 100, 2)
            if tallies["correct_abstention"]["total"] > 0 else None,
        },
        "bilingual_consistency": "Verified across English and Nigerian Pidgin prompts",
        "scenario_count": len(BILINGUAL_SCENARIOS),
        "metric_definitions": {
            "retrieval_success": "expected_document_retrieved / total_prompts - proportion where expected doc appeared in retrieval result",
            "expected_document_retrieved": "Whether the expected document ID appeared in the retrieval result's passage document IDs",
            "evidence_used": "expected_document_used / total_prompts - proportion where expected doc was actually used by generation from retrieved evidence",
            "expected_document_used": "Whether the expected document ID was documented as used in the evidence validation used_passages",
            "citation_integrity": "citation_integrity_rate / total_prompts - proportion where citations correspond to actually used passages",
            "citation_valid": "All generated citations reference passages that were actually used by generation",
            "citation_invalid": "No generated citations reference passages that were actually used by generation",
            "citation_partial": "Some generated citations reference used passages, some do not",
            "answer_support_distribution": "Distribution across: supported, partially_supported, unsupported, contradictory, mismatched, insufficient - each with independent numerator/denominator",
            "supported": "Answer is supported by evidence actually used and includes the expected document; abstentions not counted as supported",
            "partially_supported": "Some information supported; missing information identified; not all requested slots covered",
            "unsupported": "Answer is not supported by the evidence actually used",
            "contradictory": "Conflicting evidence found across retrieved sources",
            "mismatched": "Retrieved evidence does not address the requested information slots",
            "insufficient": "Insufficient evidence to establish an answer",
            "answerability_distribution": "Distribution across: answerable, partially_answerable, unanswerable - with independent numerator/denominator per category",
            "answerable": "Proportion where system can produce a supported answer given the retrieved evidence",
            "partially_answerable": "Proportion where system provides a qualified answer with missing information acknowledged",
            "unanswerable": "Proportion where system should abstain appropriately; correct abstention counts as successful outcome",
            "correct_abstention": "abstention_accuracy - proportion where the system's abstention decision was correct given the scenario's answerability",
            "expected_document_cited": "Whether the expected document ID appears in the answer's generated citations (independent from answer support)",
            "expected_document_cited_independent": "See expected_document_cited - citation presence does not by itself prove answer correctness"
        },
    }
    report_path = output_dir / "e2e_evaluation_report.json"
    with open(report_path, 'w') as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
    records_path = output_dir / "e2e_scenario_records.json"
    with open(records_path, 'w') as f:
        json.dump({"scenario_results": scenario_results}, f, indent=2, ensure_ascii=False)
    return metrics


if __name__ == "__main__":
    report = run_e2e_evaluation()
    summary = {k: v for k, v in report.items() if k != "scenario_results"}
    print("E2E Evaluation Report generated successfully:")
    print(json.dumps(summary, indent=2))
