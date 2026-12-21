"""Faithful-replay contract for the BM25 retrieval path gates actually ship (P2.1).

Per docs/retrieval/RAG_PATH_FINDINGS.md, the published benchmark measured the offline *hybrid*
path while gates ship *BM25* via retrieve_for_failure(gate_name, codes) — and the
old harness even synthesized a query string, which the gate never passes. These
tests lock the shipping path's contract so any future "benchmark" measures what
gates really do:

  * retrieve_for_failure keeps (gate_name, issue_codes) as its first arguments —
    NO query/query_text param (a synthesized-query regression would break this);
    operational kwargs such as limit, kb_path, and holdout exclusion may follow;
  * it is deterministic (a benchmark over it is reproducible);
  * it returns concerns on the real KB using the exact gate call shape.

Track A measures fixed-pool P@5 and exposes missing judgments separately.
"""
from __future__ import annotations

import inspect
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts.rag.retrieval.bm25 import retrieve_for_failure  # noqa: E402

# A representative gate failure (the example called out in retrieve_for_failure's
# own docstring), expressed exactly as the gate expresses it.
GATE = "clinical_metrics_gate"
CODES = ["clinical_floor_ppv_not_met"]


def test_shipping_retrieval_takes_no_synthesized_query():
    params = list(inspect.signature(retrieve_for_failure).parameters)
    assert params[:2] == ["gate_name", "issue_codes"]
    # The gate passes ONLY gate_name + codes; a query/query_text param would
    # signal an unfaithful (synthesized-query) retrieval path.
    assert not any("query" in p for p in params)


def test_retrieve_for_failure_is_deterministic():
    a = retrieve_for_failure(GATE, CODES, limit=5)
    b = retrieve_for_failure(GATE, CODES, limit=5)
    assert [r.get("id") for r in a] == [r.get("id") for r in b]


def test_retrieve_for_failure_returns_concerns_on_real_kb():
    results = retrieve_for_failure(GATE, CODES, limit=5)
    assert isinstance(results, list)
    assert len(results) >= 1
    assert all(isinstance(r, dict) for r in results)


def test_limit_is_respected():
    assert len(retrieve_for_failure(GATE, CODES, limit=3)) <= 3


def test_fixed_pool_distinguishes_missing_and_negative_judgments(monkeypatch):
    from scripts.rag.evals import gate_path_eval as ev

    def retrieve(gate, failures, warnings, *, top_k):
        assert (gate, failures, warnings, top_k) == ("g", ["x"], [], 5)
        return [{"concern_id": i} for i in ["yes", "no", "unknown"]]

    monkeypatch.setattr(ev, "gate_path_retrieve", retrieve)
    case = ev.evaluate_case({
        "gate": "g", "failure_codes": ["x"], "p_at_5": 0.4,
        "top5_at_label_time": [
            {"concern_id": "yes", "relevant": True},
            {"concern_id": "no", "relevant": False},
        ],
    })
    assert case["unjudged_ids"] == ["unknown"]
    metrics = ev.aggregate([case])
    assert metrics["mean_gate_path_p_at_5"] == 0.2
    assert metrics["optimistic_gate_path_p_at_5"] == 0.4
    assert metrics["judged_fraction"] == 0.667


def test_gate_path_frozen_replay_and_no_issue_guard():
    from scripts.rag.evals import gate_path_eval as ev
    import pytest

    with pytest.raises(ValueError, match="k=5"):
        ev.run(ev.DEFAULT_LABELED, top_k=3)
    row = ev.evaluate_case({"gate": "g", "failure_codes": [], "top5_at_label_time": []})
    assert row["n_returned"] == row["n_unjudged"] == 0
    assert ev.aggregate([row])["judged_fraction"] is None

    unexpected = dict(row, id="unexpected", n_returned=1)
    assert ev.aggregate([unexpected])["off_scope_p_at_5_violations"] == ["unexpected"]
