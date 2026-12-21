<p align="right">
  English | <a href="./README.md">中文</a>
</p>

<p align="center">
  <br>
  <img src="https://img.shields.io/badge/MLGG-v1.0-FF6B35?style=for-the-badge&labelColor=1a1a2e" alt="MLGG v1.0">
  <br><br>
  <strong style="font-size: 2.5em;">ML Governance Guard</strong>
  <br>
  <em>A fail-closed governance and verification framework for medical prediction models</em>
  <br><br>
  <a href="https://github.com/Furinaaa-Cancan/medical-ml-governance-guard"><img src="https://img.shields.io/badge/GitHub-Furinaaa--Cancan%2Fmedical--ml--governance--guard-181717?logo=github" alt="GitHub Repo"></a>
  <br>
  <a href="https://polyformproject.org/licenses/noncommercial/1.0.0/"><img src="https://img.shields.io/badge/License-PolyForm%20NC%201.0.0-blue.svg" alt="License"></a>
  <img src="https://img.shields.io/badge/tests-6649%20passed-brightgreen" alt="Tests">
  <img src="https://img.shields.io/badge/gates-33%20fail--closed-critical" alt="Gates">
  <img src="https://img.shields.io/badge/datasets-16%20medical-purple" alt="Datasets">
  <img src="https://img.shields.io/badge/code-147K%20lines-informational" alt="Code">
  <img src="https://img.shields.io/badge/lint%20rules-30%20(R001--R030)-orange" alt="Lint Rules">
  <a href="https://doi.org/10.1136/bmj-2023-078378"><img src="https://img.shields.io/badge/TRIPOD%2BAI-2024-blue" alt="TRIPOD+AI"></a>
  <a href="https://doi.org/10.1136/bmj-2024-082505"><img src="https://img.shields.io/badge/PROBAST%2BAI-2025-blue" alt="PROBAST+AI"></a>
</p>

---

<p align="center">
<strong>33 Fail-Closed Gates</strong> &middot; <strong>9-Phase Workflow</strong> &middot; <strong>12-Dimension Scoring</strong> &middot; <strong>3-Level Compliance</strong>
<br>
<strong>23 Model Families</strong> &middot; <strong>16 Real Medical Datasets (630K+ rows)</strong> &middot; <strong>335 NC+CM Peer Review PDFs · 154 Curated with Concerns</strong> &middot; <strong>30 Static Analysis Rules</strong>
<br><br>
<em>Audit recommendations cite real journal peer-review opinions as evidence. Pass/fail is decided by deterministic, CI-replayable Python gates; the LLM only orchestrates and does not participate in the final verdict.</em>
</p>

---

## Table of Contents

- [Why MLGG](#why-mlgg)
- [Harness Engineering](#harness-engineering)
- [Peer-Review RAG (Reviewer-Concern Semantic Search)](#peer-review-rag-reviewer-concern-semantic-search)
- [System Overview](#system-overview)
- [Quick Start](#quick-start)
- [9-Phase Workflow](#9-phase-workflow) (all 9 phases in the in-section TL;DR table; per-phase detail is collapsed by default)
- [33 Safety Gates (Gate DAG)](#33-safety-gates-gate-dag)
- [12-Dimension Scoring](#12-dimension-scoring)
- [33 Methodology Rules](#33-methodology-rules)
- [23 Model Families](#23-model-families)
- [16 Medical Datasets](#16-medical-datasets)
- [30 Static Analysis Rules (R001-R030)](#30-static-analysis-rules-r001-r030)
- [21 Analysis Tools](#21-analysis-tools)
- [Codebook RAG (NHANES + UKB)](#codebook-rag-nhanes--ukb)
- [Security Hardening Layer](#security-hardening-layer)
- [Benchmark Results](#benchmark-results)
- [Project Structure](#project-structure)
- [Installation Guide](#installation-guide)
- [Command Reference](#command-reference)
- [Literature Foundation](#literature-foundation)
- [Claude Code Integration](#claude-code-integration)
- [CI/CD](#cicd)
- [License & Citation](#license--citation)

---

## Why MLGG

The prevalence of data leakage and methodological flaws in medical ML papers far exceeds expectations. The proportion of high risk-of-bias in published prediction models is alarmingly high (Wynants et al. 2020, BMJ; Navarro et al. 2023, BMJ).

| Common Mistake | Consequence | How MLGG Prevents It |
|:---------------|:------------|:---------------------|
| Normalize on full data before splitting | Inflated performance, invisible to reviewers | Gate P01: Pipeline isolation audit |
| Include deceased patients in readmission prediction | Structurally impossible outcome, AUROC contaminated | Gate C01: Cohort definition review |
| Use OrdinalEncoder for nominal variables | LR coefficients lose clinical meaning (measured AUROC +0.02) | Gate P05: Enforce OneHot |
| Report only AUROC without MCC and LR+/LR- | AUROC 0.65 looks acceptable, but MCC 0.12 means near-random | Gate E02: Complete 14-metric panel |
| Use train-test gap for model selection | No literature support, may select suboptimal model | Gate M04: Validation PR-AUC + one-SE |
| Feature selection on full data | Information leaks from test to training set | Gate F03: Training-set-only constraint |
| HbA1c both defines diabetes and serves as predictor | Perfect leakage, model learns the definition itself | Gate C02: Definition column forced exclusion (scope is **spec-driven** — place glucose under the diabetes target's `defining_variables` block to flag it for diabetes only; under `global_forbidden_variables` it is flagged for every target. The gate does not auto-scope by disease) |
| Bootstrap CI with normal approximation | Unreliable for small samples/asymmetric distributions | Gate E01: Forced percentile bootstrap |
| `time_in_hospital` / `num_medications` / `discharge_*` used as features | Textbook post-index leakage (diabetes_130 / MIMIC canonical pattern) | Gate L01: feature-name regex catches 5 post-index pattern groups + `forbidden_features` blacklist |
| Doctor-provided `surv2m` / `prg6m` as features | Clinician estimate of the target — near-perfect target leak | Gate C02 + Gate F03: 3 regex families (`surv\d` / `prognos` / `prg\d`) + feature-lineage tracing |
| `received_drug_x` / `prescribed_statin` as features | Immortal time bias: patients who received treatment necessarily survived to the treatment window (Suissa 2008; Hernán 2016) | Gate L01 `IMMORTAL_TIME_RE`: 9 treatment-verb prefixes with exemptions for `history_*` / `prior_*` / `ever_*` / `_before_enrollment` legitimate baselines |
| Cohort filter cascade undocumented — reviewers cannot audit selection bias | Top-3 cause of NC peer-review rejections | Gate C01 `--cohort-spec`: declare inclusion/exclusion cascade → monotonicity + final row-count consistency check; publication-grade tier fails without it |
| Feature names `gene_BRCA1` / `rs12345` / `ENSG00000...` | Out-of-scope: using MLGG for omics data is a modality mismatch | `mlgg-lint` R028: ≥3 omics-pattern name matches → rejected with pointers to Scanpy / TCGAbiolinks / PLINK |

> MLGG is a fail-closed verification harness: 33 fail-closed gates, with a knowledge base of 154 NC+CM curated reviews (real reviewer concerns from Nature Communications and Communications Medicine papers; 817 structured concerns; 181 additional PDFs cataloged and pending extraction). Every recommendation can cite reviewer quotes as evidence.

---

## Harness Engineering

This section describes MLGG's verification architecture. Design goal: under the threat model that *the agent producing the evidence has read/write access to files*, governance verdicts remain non-forgeable, reproducible, and anchored to deterministic computation rather than agent output. The layers, top-down:

### A1 · Threat model & design axioms

- **Threat model (ii): defend against the agent itself.** The agent that produces evidence and the certifier that consumes it share a process family, and the agent has read/write access to files. Therefore any design that *trusts the JSON `status` an agent wrote* is unsound — trust must be anchored to a **key the agent does not hold** and to **deterministic computation**, not to model output.
- **Axiom: no default-allow in the safe direction.** Exceptions, missing evidence, and malformed input all fail closed (`exit 2`); no safety-relevant path defaults to "error means pass".

### A2 · Three-layer verdict architecture (data flow)

```
code     ─[static]──> 30 AST lint rules (R001–R030)        structural anti-patterns, zero runtime deps
evidence ─[determin.]> 33 fail-closed gates (9-layer DAG) ─> each emits a sealed report envelope
                                              │
synthesis─[advisory]─> LLM review layer (read-only, opt-in) ─raise concerns─┤
                                              ▼
                                    publication_gate (certifier)
                                              ▼
                                     final = min(gate, llm)
```

- **Layer 1 · static (lint):** AST pattern-matching on source, zero runtime deps; catches `fit()` before the split and similar structural anti-patterns.
- **Layer 2 · deterministic (gates):** reproducible verification over produced evidence, issuing the binding pass/fail; the system's final verdict is determined by the deterministic layer.
- **Layer 3 · advisory (LLM):** hands all gate evidence + RAG reviewer quotes to an LLM to synthesize methodology concerns. **Read-only** — constraint in A3.

### A3 · The asymmetry invariant

> **`final_verdict = min(gate_verdict, llm_verdict)`**, ordering **FAIL < CONCERN < PASS**.

The LLM review report can only append to `failures[]` / `warnings[]` and force tier booleans down; no code path lets LLM input set a tier `True` or reduce `failure_count`. This one-directionality is enforced by data flow, not by prompt. A `blocking` concern caps the compliance tier at `none`; an `advisory` one is recorded and only fails under strict. The layer defaults to a deterministic test double (no network, reproducible); only `--live` makes a real Claude call.

### A4 · Fail-closed contract & "skip ≠ crash"

- All 33 gates obey `should_fail = bool(failures) or (strict and bool(warnings))`, `return 2 if should_fail` — `test_gate_failclosed_contract` pins this formula across all 33 gates, so any future edit dropping the strict clause fails CI.
- **A crashed detector and a legitimately-skipped gate are byte-identical at the certifier's input** (both: flag absent, no report). So the orchestrator **declares** the components it intentionally skipped (`--skipped-gates`): an **undeclared** absence = crash = fail closed; a **declared** skip is tolerated. This closes the "a leakage detector crashed yet the certifier PASSed" fail-open.

### A5 · Tamper-evident trust boundary (C1 / C2)

- **Run-scoped HMAC seal:** every evidence envelope is signed with a key that is **per-run and not held by the agent** (`MLGG_RUN_KEY`, alive only in the orchestrator process env, never on disk); publication_gate **verifies the seal** before trusting any `status`. A hand-edited `status` cannot be re-sealed → verification fails → fail-closed (closes **C2**: certifier trusting unsigned JSON).
- **Verified-signature attestation:** the contract requires `signature_verification.verified` true, the signer on a trusted allowlist, and `allow_unsigned_mode` off — the certifier rejects any agent-writable unsigned attestation (closes **C1**).
- **Run binding:** every report is stamped with the orchestrator's one-time `run_id` (`MLGG_RUN_ID`); publication_gate rejects a mixed-run evidence set (`mixed_run_evidence`), preventing a "looks-passing" set stitched across runs.

### A6 · Compliance-tier semantics (missing evidence fails closed)

| Tier | Meaning | Composition | When required evidence is absent |
|:--|:--|:--|:--|
| **L1** | Core leakage audit (minimum for internal use) | 12 gates | any required gate **entirely absent** → that tier fails closed (no longer treated as "satisfied") |
| **L2** | Statistically valid (preprint / conference) | 25 gates | same |
| **L3** | Publication-grade (top journal) | `L3_GATES` set = 30 component reports + verified attestation | same; an unreviewed disease-KB or any `blocking` reviewer concern caps L3 at `none` |

> **On "33 vs 30":** the system has **33 gates** and all of them run; but a compliance tier is verified over the **component-evidence set** — the L1/L2/L3 tier-pass sets are **12 / 25 / 30** component reports. The 3 not counted are `publication_gate` (the certifier itself), `self_critique_gate`, and `security_audit_gate` — they run at/after the certifier and audit **its output**, so by construction they are not self-verified tier members.

### A7 · Reproducible evidence envelope

Every sealed report seals the verdict together with the **coordinates to reproduce it**: `run_id` + the runtime environment (Python and numpy / pandas / scikit-learn / scipy versions, captured by a cached `capture_environment` and written into the envelope **before** the seal is computed, so it is signed too). A reviewer can thus reconstruct *what produced these metrics* — sklearn 1.8 vs another version can change results.

### A8 · RAG two-path architecture (deterministic vs semantic)

- **Gate path (shipping):** on a gate failure, `retrieve_for_failure(gate_name, codes)` runs **BM25** retrieval (pure stdlib, no torch) — deterministic, lightweight, fail-closed — and embeds the reviewer quotes into the report's `peer_review_context`.
- **Offline path:** the dense / hybrid retriever in `scripts/rag/query.py` (BGE-small, 384d) serves offline exploration and paper-audit only; it does **not** run on the gate-failure path, which would otherwise add ~500MB of torch and cold-start to every short-lived gate process.
- **Precision boundary:** the gate path is category-precise; mechanism-level discrimination (distinguishing "definition-variable leakage" from "proxy-variable leakage") requires the dense / LLM layer — a design trade-off.

### A9 · Engineering discipline

Security-relevant changes to the harness itself go through real-producer round-trip tests and an independent adversarial review. Cross-layer correctness is validated by an integration benchmark — running the deterministic layer, RAG, and LLM together on a real NC paper and comparing to that paper's actual reviewer concerns; the LLM layer's coverage is checked by a blind adjudicator (independent, blind-to-labels matching) rather than self-attestation.

---

## Reviewer-Grade Review Mechanism

This section describes MLGG's code-review mechanism: checking code for methodology problems against peer-review standards.

```
Your code ──→ /mlgg review ──→ Find issues ──→ Cite reviewer quotes ──→ Provide fix code ──→ Re-verify
```

**Three-Layer Review Architecture:**

| Layer | Mechanism | What It Catches |
|:------|:----------|:----------------|
| **Layer 1: 30 AST Static Analysis Rules** | Code pattern matching (R001-R030) | `scaler.fit(X)` before split, SMOTE on test, threshold selected on test |
| **Layer 2: 33 Fail-Closed Gates** | Runtime validation, JSON report output | Patient cross-split, calibration ECE > 0.1, EPV < 10, CI width > 0.20; **post-index feature-name detection** (time_in_hospital / num_medications / discharge / ventilation / vasopressor); **spec-scoped definition-variable matching** (glucose flagged for diabetes only when placed under that target's block — the gate does not auto-scope by disease) |
| **Layer 3: Clinical Semantic Review + Peer Review Evidence** | AI agent understands code semantics + 154-paper curated peer-review KB (817 concerns) + **issue-code-aware retrieval** | Post-discharge variables predicting post-discharge outcomes, HbA1c definition leakage, missing subgroup calibration. RAG re-ranks by keyword overlap with the actual failure codes — not just severity |

> **Asymmetric LLM advisory layer (optional, opt-in):** `mlgg llm-review [--rag] [--live]` hands the gate evidence above (plus retrieved peer-review precedent when `--rag` is set) to an LLM that synthesizes methodology concerns into `evidence/llm_review_report.json`, which publication_gate folds into the verdict by convention. **This layer can only raise concerns — it can never turn a gate failure into a pass** (`final = min(gate, llm)`): a blocking concern caps the certification tier to `none`, an advisory one is only recorded. It defaults to a deterministic, no-network double (reproducible); only `--live` makes a real Claude call (needs `ANTHROPIC_API_KEY`). It is not on the default `mlgg workflow` path — invoke it explicitly.

**Peer Review Knowledge Base:**

Structurally extracted 817 review opinions from 154 NC + CM medical ML papers (181 additional PDFs cataloged but pending extraction). **Retrieval precision refactored 2026-04**: the previous `retrieve_by_gate(gate_name)` filtered by `mlgg_gates` then sorted by severity alone (~20% precision on clinical_metrics_gate's ppv-specific failures). The replacement `retrieve_for_failure(gate_name, issue_codes)` tokenizes the failure code list, filters stopwords, and re-ranks by `3 × tag_overlap + text_overlap`; falls back to severity-only when no keywords match so coverage never regresses to empty.

| Category | Proportion | Example Reviewer Quote |
|:---------|:-----------|:-----------------------|
| Evaluation Metrics | 31.7% | *"AUC should not be the only metric. Provide PPV, NPV, calibration."* |
| Study Design | 21.6% | *"Using future data which would not be available for clinical decision."* |
| Reporting Standards | 13.9% | *"Should report calibration and net benefit analysis."* |
| External Validation | 5.6% | *"External validation on independent cohort is essential."* |

**KB index completeness**: all 817 concerns now have at least one `mlgg_gates` mapping (before the 2026-04 backfill, 73.6% were empty arrays and `peer_review_lookup.py --gate` silently missed ~75% of the KB). Warning-only gates (failed via `--strict` warning-upgrade) now also retrieve context — previously they left `peer_review_context: []` because the retrieval was guarded on `failures` only.

**Honest coverage caveat**: the KB is peer-review opinions on already-published NC papers. The pre-publication filter removes egregious leakage, so leakage-category concerns are rare by design (≈4%). The KB is strong on evaluation / reporting / external validation; for leakage failures rely on `leakage_gate` + `mlgg-lint` R001-R030 rather than the KB.

> Beyond naming the violated rule (e.g. E02), the report attaches a KB statistic: *"NC+CM reviewers requested improved evaluation metrics 196 times (24%) across 154 papers"* — evaluation metrics is the most frequently raised concern category.

---

## Peer-Review RAG (Reviewer-Concern Semantic Search)

MLGG builds a local dense-vector RAG (`scripts/rag/`) over the 817 reviewer_concerns KB (817 concerns indexed), covering the colloquial / long-tail / cross-tag queries that pure BM25 misses.

```bash
# 30-second quickstart
python3 scripts/rag/query.py "no calibration in evaluation"
# concern_id          paper_id    severity  score    concern_text
# ------------------  ----------  --------  -------  ------------------------------------------------
# PR-018-EVL          PR-018      HIGH      0.812    AUC should not be the only metric. Provide PPV…
# PR-042-RPT          PR-042      MEDIUM    0.751    Should report calibration and net benefit ana…
# ... (top-5)
```

**Architecture (offline hybrid path, `scripts/rag/query.py`):**

```
query → embed (BGE-small, 384d) → cosine top-50 → 4-signal fusion → top-K
        fusion weights: 0.45·BM25 + 0.30·tag-overlap + 0.15·severity + 0.10·dense
```

> The four fusion weights are hard-coded in `scripts/rag/config.py` and always sum to 1.0 (guarded by `test_weights_sum_to_one`). The dense weight is deliberately held at 0.10 — BM25 and tag-overlap are the primary signals; dense only supplements colloquial / long-tail / cross-tag queries. The ablation behind the weighting and its history live in [CHANGELOG.md](CHANGELOG.md) and [ADR 0001](docs/adr/0001_mmr_breakdown_consumer.md).

**Three usage modes:**

| Scenario | Command | Expected behavior |
|:---------|:--------|:------------------|
| **Free-text** | `python3 scripts/rag/query.py "no calibration in evaluation"` | Returns evaluation_metrics category + MLGG-E02 related concerns |
| **Gate-anchored** | `python3 scripts/rag/query.py "training data leak" --gate leakage_gate --codes future_information_leakage` | Returns CRITICAL leakage concerns under that gate only |
| **Domain-specific** | `python3 scripts/rag/query.py "sepsis prediction in ICU"` | Returns reviewer concerns from sepsis / ICU papers |

**Caching:** first call ~30 s (downloads BGE-small + builds `.cache/rag/concerns_embeddings.npz`); subsequent calls < 1 s (npz reused while KB sha256 is unchanged).

**Gate integration (the real path):** when a gate fails, `build_report_envelope` (`scripts/core/_gate_framework.py`) calls `scripts.rag.retrieval.bm25.retrieve_for_failure(gate_name, failure_codes)` directly — a **BM25 keyword retriever** (pure stdlib, no torch) — to embed the reviewer-quote context into `report.json` under `peer_review_context`. The dense / hybrid retrieval described above serves only the offline `scripts/rag/query.py` and paper-audit tools; it does **not** run on the gate-failure path. Gate runtime depends only on numpy + scikit-learn and is kept light, deterministic and fail-closed (wiring hybrid in would add a ~500MB torch dependency and ~12s cold start to every short-lived gate process).

**Offline evaluation self-exclusion (NCPR / PDF runner):** paper-audit and NCPR benchmarks must use leave-one-paper-out whenever they evaluate papers already represented in the KB: the current paper's `paper_id` / `id` / `paper_doi` / `doi` are passed to RAG through `excluded_paper_ids`, and the dense index builder, BM25 retrieval path, and post-union hybrid candidate pool all filter those identifiers. The PDF-backed runner also accepts extra `paper_identifiers` (for DOI / aliases) and threads them into every Methods chunk query, so a paper cannot retrieve its own reviewer concerns as the answer key. Empty or unknown identifiers are ignored and do not affect ordinary offline queries.

**Limitation:** the current vector model is `BAAI/bge-small-en-v1.5` (384-dim, English-tuned). Chinese-language free-text queries will have reduced precision &mdash; the KB itself is English reviewer text, so English queries hit hardest; for Chinese descriptions of a failure, pass `--codes MLGG-XXX` so the BM25 + tag-overlap path can compensate.

### Known Limitations

The following 5 are honest limitations users should know about. None are ship-blocking, but all are material to expectation-setting.

**1. BM25 is gate-anchored**

When you call `rag_query(q)` without a `gate=` argument (the CLI default), the hybrid ranker silently skips BM25 and free-text scoring becomes dense + tag + severity only. Active weights are then auto-renormalized so final scores still reach 1.0, but users should know BM25 is a gate-anchored signal.

> For production gate hooks, always pass `(gate, failure_codes)` to get the full 4-signal ranking. CLI users querying for exploration should expect dense-dominated results.

**2. Four MLGG dimensions have weak retrieval**

Mean P@5 over 12 representative queries is 0.80. Four dimensions scored below 0.4:

| Dimension | P@5 | Why |
|:----------|:----|:----|
| Complete-case missing data | 0.2 | KB lexically thin; severity boost masks the gap |
| AUROC without CI | 0.2 | Embedding anchors on the "AUROC" token; can't model "without" |
| Temporal hold-out | 0.3 | KB sparse on time-series concerns |
| Tuning-on-test | 0.4 | Canonical-pattern boost promotes adjacent topics |

> When retrieving for these dimensions, manually inspect the top-5 for relevance.

**3. Four infra gates have honest empty RAG by design**

The following gates have no peer-review precedent in the KB by design (infrastructure / meta layers):

- `manifest_lock` &mdash; file integrity
- `request_contract_gate` &mdash; request validation
- `security_audit_gate` &mdash; security check
- `self_critique_gate` &mdash; reflection layer

The gate report does not show a placeholder for these — it avoids a "no concerns retrieved" placeholder being misread as a retrieval failure.

**4. Cold first-query latency**

The first call after process start incurs ~228 ms vs steady-state ~12 ms (model load + first BGE forward pass). Consider adding a `prewarm()` call in long-running services. Cold index build (no cache) is ~15 s on CPU.

**5. Memory footprint**

Steady-state RSS ~460 MB per process (BGE-small + tokenizer + 817 &times; 384 float32 matrix). Plan accordingly for multi-worker gate runners.

Detailed triage guide: [`docs/RAG_TROUBLESHOOTING.md`](docs/RAG_TROUBLESHOOTING.md) (9 sections covering symptoms → diagnosis → fixes).

---

## System Overview

```
Raw Data ──→ 9-Phase Workflow ──→ 33-Gate Audit ──→ Compliance Certificate ──→ Publication-Ready Report
```

| Module | Description | Scale |
|:-------|:------------|:------|
| **33 Safety Gates** | Fail-closed DAG architecture covering leakage/interpretability/fairness/calibration/robustness/TRIPOD+AI/PROBAST+AI | 9-layer parallel execution |
| **12-Dimension Scoring** | Data integrity/leakage protection/pipeline isolation/model selection/statistical validity/generalization evidence/clinical completeness/reporting standards/reproducibility/security/fairness/sample size | 0-100 score |
| **3-Level Compliance** | L1 (12 gates, leakage audit) / L2 (25 gates, statistically valid) / L3 (all deterministic gates, publication-grade) | Progressive certification |
| **23 Model Families** | LR / SVM / RF / ExtraTrees / XGBoost / CatBoost / LightGBM / HistGB / KNN / MLP / AdaBoost / imbalanced ensembles / TabPFN + Stacking / Voting, etc. ([full 23-family table](#23-model-families)) | Auto hyperparameter search |
| **16 Real Datasets** | UCI / CDC / NCI / Vanderbilt official data | 630K+ total rows |
| **Multi-Model SHAP Engine** | Multi-family L1-normalized ensemble + Kendall tau consistency (FDR-BH correction) + cross-model Spearman rank correlation + 5 publication-grade CSVs | RF/XGB/CatBoost/LGBM/LR |
| **Academic Compliance Engine** | TRIPOD+AI 2024 (27 items) / PROBAST+AI 2025 (4 domains) / STARD-AI | Item-by-item verification |
| **Peer Review Evidence Base** | 154 NC+CM papers &times; 817 structured review opinions, retrieved by gate/tag/severity (181 additional PDFs cataloged but pending) | Each recommendation cites original text |
| **30 Lint Rules** | Static analysis detecting code-level leakage anti-patterns (R001-R030) | .py + .ipynb |
| **Security Hardening Layer** | HMAC-SHA256 / AES-256-GCM / chained audit log / path traversal defense / restricted deserialization | fail-closed |
| **21 Analysis Tools** | Riley sample size / calibration triple / NRI-IDI / learning curve / VIF / MNAR sensitivity / PDP marginal effects / FDR-BH correction / temporal drift / ... | 100% Nature ML Checklist coverage |

---

## Quick Start

### 30 Seconds: Check Your Data for Leakage

```bash
git clone https://github.com/Furinaaa-Cancan/medical-ml-governance-guard.git
cd medical-ml-governance-guard
pip install -r requirements.txt

# Built-in heart disease dataset: split → detect leakage (2 commands)
python3 scripts/training/split_data.py \
  --input examples/heart_disease.csv --output-dir /tmp/mlgg_demo \
  --target-col y --patient-id-col patient_id --time-col event_time \
  --strategy grouped_temporal --seed 42

python3 scripts/gates/leakage_gate.py \
  --train /tmp/mlgg_demo/train.csv --valid /tmp/mlgg_demo/valid.csv \
  --test /tmp/mlgg_demo/test.csv \
  --target-col y --id-cols patient_id --time-col event_time \
  --report /tmp/mlgg_demo/leakage_report.json
```

Output `Status: PASS` = correct split, no patient overlap, no temporal leakage. Replace `heart_disease.csv` with your own CSV and column names.

> Full 5-minute tutorial: [Beginner-Quickstart.md](references/docs/Beginner-Quickstart.md)

### AI Reviewer Full Guidance (Recommended)

```bash
claude          # Open Claude Code
/mlgg           # AI reviewer guides 9-phase workflow
```

Auto-completes: observe data → split → train 23 model families → 33-gate audit → TRIPOD+AI compliance report. Cites real peer review opinions at each step.

### More Entry Points

```bash
python3 scripts/orchestration/mlgg.py doctor         # Verify installation
python3 scripts/orchestration/mlgg.py play           # Pixel-art terminal UI

# Guided modeling (no Claude Code needed)
python3 scripts/orchestration/mlgg.py onboarding \
  --project-root /tmp/mlgg_demo --mode guided --yes

# Audit any ML project (zero configuration)
python3 scripts/reporting/generate_audit_report.py --project-dir /path/to/project

# Static code scan (30 AST leakage rules)
cd plugin && pip install -e . && cd ..
python3 -m mlgg_lint check /path/to/your_script.py
```

---

## 9-Phase Workflow

MLGG enforces sequential execution across 9 phases, each with explicit checkpoints &mdash; no proceeding without passing.

```
  Phase 1          Phase 2          Phase 3          Phase 4
  Cohort     ────>  Data       ────>  Prepro-    ────>  Feature
  Definition        Splitting         cessing          Selection
  ┌─────────┐       ┌─────────┐       ┌─────────┐       ┌─────────┐
  │ EPV      │       │ Patient │       │ Fit on  │       │ ElasticN│
  │ Riley    │       │ disjoint│       │ train   │       │ Stability│
  │ Missing  │       │ Temporal│       │ only    │       │ Ridge   │
  │ Types    │       │ order   │       │ OneHot  │       │ control │
  └────┬─────┘       └────┬────┘       └────┬────┘       └────┬────┘
       │                  │                  │                  │
       v                  v                  v                  v
  Phase 5          Phase 6          Phase 7          Phase 8
  Model      ────>  Evaluation ────>  Interpret- ────>  Fairness
  Training          & Calibr.        ability          & Equity
  ┌─────────┐       ┌─────────┐       ┌─────────┐       ┌─────────┐
  │ >=3 fam │       │ 14 metr │       │ Multi   │       │ EqOdds  │
  │ One-SE  │       │ Boot CI │       │ model   │       │ Disparate│
  │ Optimism│       │ DCA+NRI │       │ SHAP    │       │ Subgroup│
  │ LrnCurve│       │ Calibr  │       │ Kendall │       │ DCA     │
  └────┬─────┘       └────┬────┘       └────┬────┘       └────┬────┘
       │                  │                  │                  │
       └──────────────────┴────────┬─────────┴──────────────────┘
                                   v
                            Phase 9: Reporting & Compliance
                            ┌─────────────────┐
                            │ TRIPOD+AI 2024  │
                            │ PROBAST+AI 2025 │
                            │ L1 / L2 / L3    │
                            │ 12-Dim Score    │
                            └─────────────────┘
```

---

<details>
<summary><strong>Expand full per-phase detail (Cohort Definition → Reporting & Compliance)</strong></summary>

### Phase 1: Cohort Definition & Sample Size

> **Script**: `cohort_definition_gate.py` &nbsp;|&nbsp; **Layer**: 0 &nbsp;|&nbsp; **Rules**: C01, F05, Z01

#### 1.1 Cohort Definition (MLGG-C01)

Exclude records where the outcome is structurally impossible. For example, in readmission prediction, deceased/hospice patients cannot be readmitted &mdash; including them inflates AUROC (measured +0.004). Exclusion rules must be determined before any analysis, with exclusion counts and reasons documented (TRIPOD+AI Item 4a).

#### 1.2 Sample Size &mdash; Riley Triple Criteria (Riley 2019, Stat Med)

The traditional EPV >= 10 rule has been shown to be "overly simplistic and lacking evidence" (Riley 2019 original text). MLGG implements three criteria:

| Criterion | Formula (simplified) | Meaning | Threshold |
|:----------|:---------------------|:--------|:----------|
| C1 Shrinkage factor | n >= p / ((1-S) x phi), S >= 0.9 | Prediction coefficients shrink no more than 10% | S >= 0.90 |
| C2 Optimism | n >= p / 0.05 | R^2 apparent vs adjusted difference <= 0.05 | delta <= 0.05 |
| C3 Precision | n >= phi(1-phi) / (0.05/1.96)^2 | Overall risk estimate 95% CI half-width <= 0.05 | SE <= 0.05 |

Take the maximum of all three as the minimum sample size. p = candidate parameters, phi = event rate.

| EPV Range | Verdict |
|:----------|:--------|
| EPV < 5 | **FAIL** &mdash; Severely insufficient sample size |
| EPV 5-10 | **WARNING** &mdash; Additional evidence required |
| EPV 10-20 | **INFO** &mdash; Acceptable, recommend >= 20 |
| EPV >= 20 | **PASS** |

#### 1.3 Automatic Data Type Detection

Each column is classified by cardinality and type:

| Type | Detection Condition | Processing |
|:-----|:--------------------|:-----------|
| `numeric` | High-cardinality continuous values | Keep original |
| `binary` | Exactly 2 unique values | Map to 0/1 |
| `categorical` | 3-20 unique values | OneHot encoding |
| `constant` | 0-1 unique values | Auto-drop |
| `id_or_text` | High-cardinality non-numeric | Flag as non-feature |

Output: `feature_profile.csv` with missing rate, unique count, and descriptive statistics per column.

#### 1.4 Missing Value Profile

Missing rates computed per feature. >50% missing auto-flagged. Correlation between missingness and outcome detected (|r| > 0.1 flagged as MNAR signal). Longitudinal/cross-sectional detection: duplicate patient IDs -> longitudinal data.

#### 1.5 Suspicious Correlation Detection

| Condition | Verdict | Meaning |
|:----------|:--------|:--------|
| \|r\| > 0.95 | **FAIL** | Almost certainly leakage |
| \|r\| > 0.80 | **WARNING** | High risk, manual review needed |
| \|r\| > 0.50 | **INFO** | Normal predictive power |

---

### Phase 2: Data Splitting

> **Script**: `split_data.py` &nbsp;|&nbsp; **Gates**: `split_protocol_gate` + `leakage_gate` &nbsp;|&nbsp; **Rules**: S01, S02

#### 2.1 Patient-Level Disjoint Splitting (MLGG-S01)

All records of the same patient (e.g., multiple hospitalizations) must belong to the same split. Violating this allows the model to "memorize" patient characteristics, inflating test performance. Implementation: group by `patient_id`, groups as the minimum indivisible unit.

#### 2.2 Three Splitting Strategies

| Strategy | Suitable Data | Time Column | Rationale |
|:---------|:-------------|:------------|:----------|
| `grouped_temporal` | Longitudinal EHR / cohort | Required | Sort by patient's first event time, first 60% train / middle 20% valid / last 20% test. Guarantees train time < valid < test (MLGG-S02) |
| `grouped_random` | Cross-sectional surveys (NHANES, BRFSS) | Not needed | Patients randomly shuffled then proportionally assigned. `--cross-sectional` skips temporal checks |
| `stratified_grouped` | Cross-sectional + need consistent positive class ratio | Not needed | Stratify by outcome label, random assignment within strata, positive rate difference < 3% across splits |

#### 2.3 Safety Constraints

| Constraint | Threshold | Violation Consequence |
|:-----------|:----------|:----------------------|
| Min rows per split | 20 | FAIL |
| Min positive cases per split | 10 | FAIL |
| Min negative cases per split | 10 | FAIL |
| Min independent patients per split | 5 | FAIL |
| Positive rate drift across splits | > 10% | WARNING |
| Patient ID overlap across splits | Any | **FAIL (zero tolerance)** |

#### 2.4 Leakage Detection (7 Regex Categories)

The leakage gate detects 7 categories of suspicious feature name patterns:

| Category | Match Patterns | Examples |
|:---------|:---------------|:---------|
| Explicit labels | `future`, `leak` | `future_value`, `data_leak` |
| Target aliases | `target`, `label`, `outcome` | `target_col`, `outcome_flag` |
| Post-diagnosis variables | `pred_`, `confirmed_`, `staging` | `pred_risk`, `confirmed_diagnosis` |
| Pathology results | `pathology`, `biopsy_result`, `histology` | `biopsy_result_code` |
| Temporal leakage | `next_`, `future_`, `post_`, `after_` | `next_visit_date`, `post_surgery` |
| Outcome dates | `diagnosis_date`, `death_date`, `event_date` | `discharge_date` |
| Derived metrics | `readmit`, `mortality_flag`, `los_days` | `readmit_30d`, `survival_status` |

#### 2.5 Output Artifacts

- `train.csv`, `valid.csv`, `test.csv`
- `split_protocol.json` (auto-generated, gate-verifiable)
- `split_report.json` (SHA-256 checksums)

---

### Phase 3: Preprocessing

> **Script**: `train_select_evaluate.py` Pipeline &nbsp;|&nbsp; **Rules**: P01-P06

#### 3.1 Iron Rule: All fit() Only on Training Set (P01/P03/P04)

Preprocessing pipeline structure: `Imputer -> Scaler -> Classifier`. Statistics at every step (median, mean, std, category mappings) are computed only from the training set; validation and test sets only call `.transform()`. This prevents the most common data leakage &mdash; preprocessing leakage (Kaufman 2012, ACM TKDD).

#### 3.2 Categorical Variable Encoding (MLGG-P05)

| Feature Type | Detection | Encoding Method | OOD Safety |
|:-------------|:----------|:----------------|:-----------|
| Binary (2 values) | `nunique == 2` | Map to 0/1 per train, `.fillna(0.0)` | Unseen category -> 0.0 |
| Categorical (3-15 values) | `3 <= nunique <= 15` | OneHot, train categories determine dummy columns | Unseen category -> all-zero row |
| Numeric (>15, continuous) | `nunique > 15` and numeric | Keep original | N/A |
| High-cardinality (>15 non-numeric) | `nunique > 15` and string | Keep original (user handles) | N/A |

**Why not OrdinalEncoder for nominal variables**: Nominal variables (e.g., race=1,2,3,4,5) with OrdinalEncoder make the model assume race=5 is 5x race=1 &mdash; LR coefficients lose clinical meaning (measured: switching to OneHot improved LR AUROC by +0.02).

#### 3.3 Tiered Missing Data Strategy (MLGG-P06, Madley-Dowd 2019)

Instead of fixed thresholds (e.g., "drop >60% missing"), stratify by missing mechanism:

| Tier | Missing Rate | Recommended Strategy | Rationale |
|:-----|:-------------|:---------------------|:----------|
| Tier 4 | > 80% | Drop values, keep missing indicator | Extremely sparse; "whether missing" may itself be predictive |
| Tier 3 | 40-80% | Impute + missing indicator | Imputation may be inaccurate; indicator compensates |
| Tier 2 | 5-40% | Impute + missing indicator | Standard MAR handling |
| Tier 1 | < 5% | Simple imputation (median/mode) | Too little missing to warrant complex handling |

> **Implementation note**: Current code uses `SimpleImputer(median, add_indicator=True)` uniformly. The tiered approach above is the recommended analytical framework. Tree models (RF/XGB/LGBM) do not add indicator columns (native missing handling).

> **Mechanism testing enforced**: When any feature has >5% missing, `missingness_policy_gate` requires `mechanism_assessment` in the policy (method + conclusion: MCAR/MAR/MNAR/mixed); >40% additionally requires `mnar_sensitivity` analysis results. Per Madley-Dowd 2019, Cro 2020.

#### 3.4 SMOTE Position

van den Goorbergh 2022 (JAMIA) demonstrated that SMOTE severely harms probability calibration in risk prediction models. MLGG defaults to no SMOTE, using `class_weight="balanced"` + post-hoc Platt scaling calibration instead.

---

### Phase 4: Feature Selection

> **Script**: `train_select_evaluate.py` &nbsp;|&nbsp; **Rules**: F01-F06

#### 4.1 Design Philosophy

Harrell 2015 and Steyerberg 2019 recommend "clinical prior pre-specification + penalized shrinkage" over data-driven selection. But when candidate features far exceed clinical knowledge, MLGG provides controlled selection paths.

#### 4.2 Elastic Net CV (Zou & Hastie 2005)

Joint regularization parameter tuning:
- alpha in {0.1, 0.3, 0.5, 0.7, 1.0}: 0.1 approaches Ridge (retain all features), 1.0 equals LASSO (sparse)
- C in {0.001, 0.01, 0.1, 1.0, 10.0}
- 5-fold StratifiedKFold internal CV, select optimal combination by PR-AUC
- **Group selection** (Yuan & Lin 2006, Group LASSO): OneHot-generated dummy columns belong to the same original variable and must enter/exit together

#### 4.3 Stability Selection (Meinshausen & Buhlmann 2010)

- 100 subsampling iterations (each draws 80% of training set)
- Fit Elastic Net (C=0.3, L1) each time, record non-zero features
- Feature selection probability = times selected / 100
- Retain features with selection probability > 0.6
- **Correction**: Use global train median for imputation (not bootstrap local median) to avoid information leakage

#### 4.4 Ridge Control (Harrell 2015)

Always compare with a "no selection, Ridge shrinkage only" full model. If Elastic Net selection causes PR-AUC loss > 0.005, fall back to full Ridge.

#### 4.5 Deprecated: Univariate Screening

Heinze 2018 (Biometrical Journal) explicitly opposes univariate p-value screening: causes multiple comparison problems, discards weak but jointly effective features, introduces selection bias. MLGG only uses univariate analysis (Mann-Whitney U) as a diagnostic tool, not for feature selection decisions.

---

### Phase 5: Model Training & Selection

> **Script**: `train_select_evaluate.py` &nbsp;|&nbsp; **Gate**: `model_selection_audit_gate` &nbsp;|&nbsp; **Rules**: M01-M04, R01

#### 5.1 Training Pipeline Structure

Each candidate model is constructed as an sklearn `Pipeline`, ensuring preprocessing and model training are strictly bound:

```
Pipeline([
    ("imputer",    SimpleImputer(strategy="median", add_indicator=True)),
    ("scaler",     StandardScaler()),
    ("classifier", model)      # e.g., LogisticRegression / RandomForest / XGBoost ...
])
```

- **Imputer**: Median imputation + missing indicators (tree models skip indicators, native missing handling)
- **Scaler**: StandardScaler fit only on training set, validation/test only transform
- **Classifier**: Determined by model family, with predefined hyperparameter grids

#### 5.2 Candidate Model Families (MLGG-M03: >= 3)

MLGG supports 23 model families (see [23 Model Families](#23-model-families)), recommending comparison of at least 3:

| Recommended Family | Advantages | Typical Hyperparameter Grid |
|:-------------------|:-----------|:---------------------------|
| **Logistic Regression** (L1/L2/ElasticNet) | Linear baseline, coefficients directly clinically interpretable | C in {0.01, 0.1, 1, 10}, penalty in {l1, l2, elasticnet} |
| **Random Forest** | Non-linear + feature interactions, natively handles missing | n_estimators in {300, 500}, max_depth in {4, 5, 6} |
| **XGBoost / LightGBM** | Gradient boosting, typically best performance | n_estimators in {200, 400}, max_depth in {3, 5, 7}, learning_rate in {0.01, 0.05, 0.1} |
| **CatBoost** (optional) | Native categorical encoding | depth in {4, 6, 8}, learning_rate in {0.03, 0.1} |
| **SVM** (optional) | High-dimensional spaces, advantages with small samples | C in {0.1, 1, 10}, kernel in {linear, rbf} |

Tuning: Optuna TPE sampler or Grid Search, tuned on **validation set**, never touching test set. Default 5-fold StratifiedKFold internal CV.

#### 5.3 Model Complexity Ranking

The one-SE rule requires "select simplest model", so each candidate has a complexity score:

```
Family base complexity (lower = simpler):
  Gaussian NB (1) < LR-L1 (2) < LR-L2 (3) < LR-EN (4) < KNN (5)
  < Decision Tree (6) < SVM-linear (7) < SVM-rbf (8) < AdaBoost (9)
  < RF (10) < ExtraTrees (11) < HistGB (12) < MLP (13)
  < XGBoost (14) < CatBoost (15) < LightGBM (16) < TabPFN (17)

Within-family ranking: complexity points added by hyperparameters
  - LR: larger C = more complex (weaker regularization)
  - RF: deeper max_depth + more n_estimators = more complex
  - XGBoost: depth x tree count x learning rate combination

Ensemble models: complexity = 15000+ (always ranked last)
```

#### 5.4 Class Imbalance Handling

Medical data is typically severely imbalanced (5-15% positive class). MLGG supports 7 strategies, **all resampling performed only on training set**:

| Strategy | Implementation | Use Case |
|:---------|:---------------|:---------|
| `auto` | Auto-select based on imbalance ratio | Default recommended |
| `none` | No handling | Balanced data |
| `class_weight` | `class_weight="balanced"` | **Recommended** &mdash; no synthetic samples, pair with Platt scaling |
| `random_oversample` | Random duplication of minority class | Simple, no noise introduced |
| `random_undersample` | Random removal of majority class | When data is abundant |
| `smote` | Synthetic minority oversampling | **Use with caution** &mdash; van den Goorbergh 2022 proved calibration harm |
| `adasyn` | Adaptive synthetic sampling | **Use with caution** &mdash; same issues as SMOTE |

> **Iron rule**: Resampling only affects training set (`apply_imbalance_strategy_to_train()`); validation and test sets maintain original distribution.

#### 5.5 Cross-Validation Details

| Parameter | Default | Description |
|:----------|:--------|:------------|
| CV folds | 5 | StratifiedKFold, consistent positive class ratio per fold |
| Min folds | 3 | Below 3 folds forces error |
| Selection data source | `cv_inner` | Model selection based on internal CV out-of-fold predictions |
| Alternative source | `valid` | Use independent validation set (suitable for large datasets) |
| Nested CV | `nested_cv` | Outer selects model + inner tunes params (strictest but slowest) |

When using `cv_inner`, the model performs K-fold CV on training set, collects out-of-fold predictions, and computes PR-AUC on OOF for model selection. **The test set never participates in any selection process.**

#### 5.6 Model Selection Criteria (MLGG-M04, Yang KDD 2023)

**Do not use train-test gap for model selection.** Yang et al. 2023 proved validation set performance is a more reliable model selection criterion:

```
  Wrong approach:  Select model with smallest |AUC_train - AUC_test|
  MLGG:            Select model with highest validation PR-AUC (one-SE rule breaks ties)
```

**One-SE Rule**: Within 1 standard error of optimal performance, select the model with lowest complexity (prefer LR > RF > XGBoost):

```python
best_se = best_std / sqrt(n_folds)        # Standard error of best model
threshold = best_mean - best_se            # Minimum acceptable performance
eligible = [m for m in candidates if m.mean >= threshold]  # Filter eligible
selected = min(eligible, key=complexity_rank)               # Select simplest
```

#### 5.7 Overfitting Callback Mechanism

When the selected model's train-test gap exceeds thresholds, an overfitting callback automatically triggers:

```
1. Compute overfitting risk:
   - PR-AUC gap > 0.15  →  risk = "high"
   - PR-AUC gap > 0.10  →  risk = "medium"
   - Otherwise           →  risk = "low"

2. If risk >= "medium":
   - Search candidate pool for alternative with smaller gap
   - Alternative must still satisfy one-SE rule
   - If found, switch to alternative and log fallback_trace
   - If not found, keep original model but emit WARNING

3. Output:
   - callback_activated: true/false
   - original_model_id: original selection
   - fallback_trace: alternative search process
```

> Gap is still **not used for model selection** &mdash; callback only triggers as a safety net after selection is complete.

#### 5.8 Threshold Selection (MLGG-M02)

Optimal classification threshold determined on **validation set** via F-beta maximization + clinical constraints. Threshold is never selected on test set (MLGG-M01 zero tolerance).

**Selection process**:

```
1. Generate 299 quantile thresholds + 0.5 (300 candidates total)
2. For each threshold, compute metrics on selection set (valid/cv_inner OOF)
3. Filter "feasible thresholds" satisfying all clinical constraints
4. Select highest F-beta among feasible thresholds
5. If guard split exists (internal cross-validation), secondary validation on guard split
6. If guard split has no feasible thresholds, select threshold with minimum constraint violation
```

Default clinical constraints (overridable via `--sensitivity-floor` etc.):

| Clinical Metric | Default Floor | Meaning |
|:----------------|:-------------|:--------|
| Sensitivity | >= 0.70 | Max 30% missed diagnosis rate |
| NPV | >= 0.70 | Negative predictive value floor |
| Specificity | >= 0.60 | Max 40% false positive rate |
| PPV | >= 0.50 | Positive predictive value floor |

> **Why not Youden's J**: Youden's J (Sensitivity + Specificity - 1) ignores clinical constraints. F-beta + clinical floors guarantee the model operates within clinically acceptable ranges. For example, Youden's J might select a threshold with Sensitivity=0.50 (missing half the patients), while MLGG's constraints prevent this.

#### 5.9 Probability Calibration

`class_weight="balanced"` distorts predicted probabilities (ECE can reach 0.3-0.4). MLGG automatically performs probability calibration after training:

| Calibration Method | Implementation | Use Case |
|:-------------------|:---------------|:---------|
| Platt scaling | `CalibratedClassifierCV(method="sigmoid")` | **Default** &mdash; suitable for most models |
| Isotonic regression | `CalibratedClassifierCV(method="isotonic")` | Non-monotonic relationships |
| No calibration | &mdash; | Model natively calibrated (e.g., LR) |

Calibrator fit on **validation set**, applied to test set. Post-calibration ECE should be < 0.06.

#### 5.10 Bootstrap Optimism Correction (Steyerberg 2019 Ch.17)

Internal validation method estimating the "optimistic bias" of model performance:

```
For B bootstrap resamples (B >= 100):
    1. Fit model on bootstrap sample
    2. Score on bootstrap sample → apparent_i
    3. Score on original training set → test_i
    4. optimism_i = apparent_i - test_i

Corrected performance = original apparent performance - mean(optimism_i)
```

Output: `bootstrap_optimism_correction` block with apparent / optimism / corrected values for pr_auc / roc_auc / brier.

#### 5.11 Learning Curve (Figueroa 2012)

Assess whether the model has "converged" &mdash; whether adding more training data still improves performance:

- Train at {10%, 20%, 30%, 50%, 70%, 85%, 100%} of training set
- Stratified subsampling at each proportion to maintain positive class ratio
- Convergence criterion: relative std of last 3 points < 2%
- Output: `learning_curve` block with train_score / valid_score + converged flag per point
- If not converged, suggest increasing data or simplifying model

#### 5.12 Definition Column Forced Exclusion

`--definition-cols HbA1c,fasting_glucose` &mdash; outcome definition columns are **forcibly excluded**, not merely suggested. Prevents the most common medical ML leakage: variables used to define the outcome mixed into prediction features.

#### 5.13 Output Artifacts

All artifacts generated after training, signed with HMAC-SHA256:

| Artifact | File | Content |
|:---------|:-----|:--------|
| Best model | `model.pkl` | Serialized Pipeline (Imputer + Scaler + Classifier + Calibrator + Threshold) |
| Model pool | `model_pool.pkl` | Best candidate per family (for SHAP analysis) |
| Selection report | `model_selection_report.json` | Candidate pool, CV scores, one-SE trace, selected model |
| Evaluation report | `evaluation_report.json` | Test metrics, CI, overfitting analysis, calibration, DCA, NRI/IDI |
| Prediction trace | `prediction_trace.csv.gz` | Per-row y_true / y_score / y_pred (for replay verification) |
| Feature engineering report | `feature_engineering_report.json` | Feature selection process, stability, VIF, nonlinearity tests |
| Distribution report | `distribution_report.json` | Feature distribution drift (JSD) across train/valid/test |
| CI matrix report | `ci_matrix_report.json` | Bootstrap 95% CI for all metrics |
| Robustness report | `robustness_report.json` | Temporal slice and subgroup performance |
| Seed sensitivity report | `seed_sensitivity_report.json` | Multi-seed stability analysis |
| Permutation null | `permutation_null.txt` | PR-AUC permutation test null distribution |

---

### Phase 6: Evaluation & Calibration

> **Script**: `train_select_evaluate.py` + 13 statistical gates &nbsp;|&nbsp; **Rules**: E01-E06

#### 6.1 Complete 14-Metric Panel (MLGG-E02)

Test set used once, reporting 5-domain 14-item metrics (benchmarked against Riley et al. Lancet Digital Health 2025; doi:10.1016/S2589-7500(25)00021-4):

| Domain | Metrics | Target/Interpretation |
|:-------|:--------|:----------------------|
| **Discrimination** | AUROC, PR-AUC | Model's ability to distinguish positive/negative. PR-AUC more sensitive to imbalanced data |
| **Calibration** | Calibration intercept(->0), slope(->1), O:E ratio(->1), ECE | Consistency between predicted probabilities and actual risk (Van Calster 2019) |
| **Overall Performance** | Brier score | BSS = 1 - Brier_model / Brier_prevalence, >0 beats baseline |
| **Classification** | Sensitivity, Specificity, PPV, NPV, F1, **MCC**, Accuracy | MCC is the only reliable single classification metric for imbalanced data (Chicco 2020) |
| **Clinical Utility** | **LR+, LR-**, DCA net benefit, NRI, IDI | LR+ > 5 has clinical value, LR- < 0.2 can rule out (Deeks 2004) |

> **Why MCC and LR+/LR- must be reported**: AUROC 0.65 might look "okay", but MCC 0.12 (near-random) and LR+ 1.6 (no decision value) reveal the model's true capability. Reporting only AUROC/F1 is selective reporting.

#### 6.2 Calibration Triple (Van Calster 2019, BMC Medicine)

Via logistic recalibration fitting `logit(y) ~ a + b x logit(y_hat)`:

| Metric | Ideal Value | Deviation Meaning | Gate Threshold |
|:-------|:------------|:------------------|:---------------|
| Calibration intercept a | 0 | a < 0 systematic overestimation; a > 0 systematic underestimation | \|a\| <= 1.00 |
| Calibration slope b | 1 | b < 1 overfitting; b > 1 underfitting | 0.80 <= b <= 2.00 |
| O:E ratio | 1 | Observed vs expected events | 0.70-1.43 (fail), 0.80-1.25 (warn) |
| ECE | 0 | Predicted probability binned error | <= 0.06 |
| CITL | 0 | Calibration-in-the-large | \|CITL\| <= 0.10 (fail), <= 0.05 (warn) |

#### 6.3 Decision Curve Analysis (Vickers 2006)

DCA evaluates clinical net benefit at different decision thresholds:

| Parameter | Default | Meaning |
|:----------|:--------|:--------|
| Threshold grid | 0.05-0.50, step 0.05 | Clinical decision threshold range |
| Superiority coverage | >= 50% | Proportion of thresholds where model outperforms "treat all" |
| Average benefit | >= 0.0 | Average net benefit improvement |

#### 6.4 NRI / IDI (Pencina 2008)

| Metric | Meaning |
|:-------|:--------|
| Categorical NRI | Net proportion correctly reclassified at threshold |
| Continuous NRI | Reclassification improvement independent of threshold |
| IDI | Improvement in predicted probability difference between event and non-event groups |

#### 6.5 Bootstrap 95% CI (MLGG-E01)

All primary metrics use percentile bootstrap for 95% CI:

| Parameter | Default | Constraint |
|:----------|:--------|:-----------|
| Test CI resamples | 500 | >= 200 (evaluation_quality_gate) |
| CI matrix resamples | 2000 | Covers all splits and cohorts |
| Permutation resamples | 300 | Permutation test null distribution |
| CI width max | 0.20 | Exceeding triggers FAIL |
| Min baseline delta | 0.01 | Must outperform prevalence baseline |

#### 6.6 Generalization Gap Thresholds

| Comparison | Metric | WARNING | FAIL |
|:-----------|:-------|:--------|:-----|
| train -> valid | PR-AUC | > 0.05 | > 0.08 |
| valid -> test | PR-AUC | > 0.04 | > 0.06 |
| train -> test | F2-beta | > 0.07 | > 0.10 |
| valid -> test | Brier | > 0.02 | > 0.03 |

Gap is only used for diagnostic reporting, not for model selection (MLGG-E04).

#### 6.7 Multi-Seed Stability (MLGG-R02)

| Metric | Std Max | Range Max |
|:-------|:--------|:----------|
| PR-AUC | 0.03 | 0.08 |
| F2-beta | 0.05 | 0.12 |
| Brier | 0.02 | 0.05 |

Strict mode requires >= 5 seeds, non-strict >= 3 seeds.

#### 6.8 Post-Hoc Calibration (MLGG-E05)

`class_weight="balanced"` distorts predicted probabilities (ECE can reach 0.3-0.4). Must use Platt scaling or isotonic regression fit on **validation set**, then apply to test set. Post-calibration ECE should be < 0.06.

---

### Phase 7: Multi-Model SHAP Interpretability

> **Gate**: `shap_interpretability_gate` &nbsp;|&nbsp; **Layer**: 5

#### 7.1 Why Multi-Model Instead of Single-Model

Different model families have different inductive biases: RF prefers interaction features, XGBoost prefers non-linear segments, LR only sees linear effects. Single-model SHAP rankings reflect that model's "worldview", not the data's truth (Rashomon effect, Breiman 2001). Multi-model averaging is more robust.

#### 7.2 Computation Process

```
For each model family m in {RF, XGB, CatBoost, LGBM, LR, ...}:
    1. Extract clf from Pipeline, transform data with preceding steps
    2. Select Explainer:
       - TreeExplainer  (exact, O(TLD)):  RF / XGB / CatBoost / LGBM
       - LinearExplainer (exact, O(MxD)):  LR
       - KernelExplainer (approx, O(2^M)): SVM / KNN / MLP
    3. Background data: train subset (default 200 rows)
    4. Explanation data: test subset (default 500 rows)
    5. Compute SHAP values -> (n_explain x n_features) matrix
```

#### 7.3 Proportional Normalization Ensemble (PMC11513550)

```
For each model m:
    abs_importance_m = mean(|SHAP_m|, axis=samples)    -> (n_features,)
    proportion_m     = abs_importance_m / sum(...)      -> sum = 1

Cross-model ensemble:
    ensemble_proportion = mean(proportion_m, for all m) -> equal-weight average
```

L1 normalization eliminates cross-model scale differences (RF SHAP values in [0, 0.02], XGBoost in [0, 0.15]), ensuring each model family has equal voting power.

#### 7.4 Cross-Model Consistency Tests

| Test | Meaning | FAIL | WARN |
|:-----|:--------|:-----|:-----|
| Kendall tau (FDR-BH corrected) | Feature importance rank correlation between two models | tau < 0.3 | tau < 0.5 |
| Top-N Jaccard | Top-10 feature set overlap | &mdash; | Jaccard < 0.3 |
| Direction consistency | All models signed SHAP same direction? | &mdash; | `mixed` direction |
| Extreme concentration | Single feature > 50% total importance | &mdash; | WARNING |

> When model families >= 3, multiple Kendall tau p-values automatically apply Benjamini-Hochberg FDR correction to avoid multiple comparison false positives.

#### 7.5 PDP Marginal Effects (Partial Dependence, complementary to SHAP)

SHAP may be misleading for correlated features (coalition game theory assumption). PDP provides a complementary perspective &mdash; showing the marginal effect curve of individual features on predictions:

- Automatically compute PDP for SHAP Top-K features (default 5) (`sklearn.inspection.partial_dependence`)
- Computed separately across all model families to observe different models' responses to the same feature
- Zero-variance features automatically skipped with `PDP_FEATURE_CONSTANT` warning

#### 7.6 Five Publication-Grade CSV Tables

| Table | Filename | Purpose | Columns |
|:------|:---------|:--------|:--------|
| **A** | `shap_table_a_ensemble_importance.csv` | Paper main table | Rank, feature, ensemble proportion, direction, per-model proportions |
| **B** | `shap_table_b_per_model_detail.csv` | Reviewer supplementary table | Feature, per-model MeanAbsSHAP / proportion / signed SHAP / rank |
| **C** | `shap_table_c_rank_agreement.csv` | Methodological evidence | ModelA, ModelB, Kendall_tau, P-value (FDR corrected), Top10 overlap, Jaccard |
| **D** | `shap_table_d_case_explanations.csv` | Clinical narrative | Case index, risk category, true label, predicted score, Top-3 driving features |
| **E** | `pdp_table_e_marginal_effects.csv` | Marginal effects | Model family, feature, feature value, PD value |

Each CSV has a methodology annotation in the first row (`# Method: ...`), skippable with `pd.read_csv(comment="#")`.

---

### Phase 8: Fairness & Equity

> **Gate**: `fairness_equity_gate` &nbsp;|&nbsp; **Rules**: Q01, Q02

#### 8.1 Subgroup Analysis (MLGG-Q01, TRIPOD+AI Item 16b)

Stratify by protected attributes (race, gender, age), independently computing per group: AUROC, PR-AUC, Sensitivity, Specificity, PPV, FPR, prevalence.

#### 8.2 Fairness Thresholds (7 Metrics)

| Metric | WARNING | FAIL | Definition |
|:-------|:--------|:-----|:-----------|
| Equalized odds gap (sensitivity) | > 0.10 | > 0.15 | Maximum sensitivity gap across subgroups |
| Disparate impact ratio (80% rule) | < 0.85 | < 0.80 | Minority/majority positive prediction rate ratio |
| Subgroup PR-AUC minimum | < 0.50 | < 0.40 | Minimum performance of any subgroup |
| FPR parity gap (HEAL) | > 0.10 | > 0.15 | Maximum FPR gap across subgroups |
| FNR parity gap (HEAL) | > 0.10 | > 0.15 | Maximum FNR gap across subgroups |
| PPV parity gap (predictive value fairness) | > 0.10 | > 0.15 | Maximum PPV gap across subgroups |
| Calibration slope deviation (calibration fairness) | > 0.20 | > 0.30 | Maximum calibration slope deviation from 1.0 across subgroups |

> **Multiple comparison warning**: When N features x 7 metrics > 10 comparisons, automatically emits multiplicity warning and reports Bonferroni-adjusted alpha to avoid false positives.

#### 8.3 Small Subgroup Handling (MLGG-Q02)

| Subgroup Size | Handling |
|:-------------|:---------|
| n < 20 | Do not compute fairness metrics |
| n 20-50 | Compute but flag as "unstable" |
| n 50-200 | Compute, emit WARNING |
| n >= 200 | Fully reliable |

#### 8.4 Impossibility Theorem Disclaimer

When reporting >= 3 fairness metrics, automatically prompts the impossibility theorem (Chouldechova A. Big Data 2017;5(2):153-163; Kleinberg J et al. ITCS 2017): except when base rates are equal or prediction is perfect, it is impossible to simultaneously satisfy all fairness criteria.

---

### Phase 9: Reporting & Compliance

> **Gates**: `publication_gate` + `self_critique_gate` + `security_audit_gate` &nbsp;|&nbsp; **Rule**: T01

#### 9.1 TRIPOD+AI 2024 Checklist (Collins 2024, BMJ)

27 items checked item-by-item, machine-verifying each has corresponding evidence files. 17 items mandatory (including 6 AI-specific additions):

| New AI Item | Requirement |
|:------------|:------------|
| Item 12 | Fairness assessment reported |
| Item 13 | Interpretability analysis reported |
| Item 18 | Model uncertainty reported |
| Item 20 | Fairness results reported |
| Item 24 | AI-specific limitations discussed |
| Item 27 | Model/code availability declared |

#### 9.2 PROBAST+AI 2025 Risk of Bias (Moons 2025, BMJ)

4-domain assessment, 16 signaling questions:

| Domain | Assessment Content |
|:-------|:-------------------|
| D1 Participants | Data source, inclusion/exclusion criteria, representativeness |
| D2 Predictors | Feature definitions, temporal availability, blinding |
| D3 Outcome | Outcome definition, adjudication method, time window |
| D4 Analysis | Sample size, missing data handling, model selection, validation |

Each domain judged low / high / unclear. Overall ROB must be `low` to claim publication-grade.

#### 9.3 Three-Level Compliance (L1/L2/L3)

| Level | Name | Gates | Use Case | TRIPOD+AI | PROBAST ROB |
|:------|:-----|:------|:---------|:----------|:-----------|
| **L1** | Leakage Audit | 12 | Conference papers, preliminary reports | &mdash; | &mdash; |
| **L2** | Statistically Valid | 25 | Professional journals (JAMIA, npj DM) | >= 17/27 | low/unclear |
| **L3** | Publication-Grade | **All deterministic gates** (tier set: 30 reports) | Nature Medicine, Lancet, JAMA, BMJ | >= 23/27 | **low** |

> **External validation policy**: Without external validation data, `external_validation_gate` returns `status="skipped"`, total audit score hard-capped at 85 (impossible to reach >=90 top-journal level), L3 compliance auto-blocked, and Limitations must declare this. Supports three external validation types: `cross_period` (temporal validation) / `cross_institution` (geographic validation) / `independent_cohort` (independent cohort).

**L1 Gates (12)**: request_contract, manifest, execution_attestation, leakage, split_protocol, covariate_shift, definition_guard, feature_lineage, imbalance, missingness, tuning, reporting_bias

**L2 adds (13)**: model_selection_audit, feature_engineering_audit, clinical_metrics, prediction_replay, generalization_gap, seed_stability, calibration_dca, ci_matrix, metric_consistency, evaluation_quality, permutation, sample_size, robustness

**L3 adds (8)**: distribution_generalization, external_validation, fairness_equity, cohort_definition, shap_interpretability, publication, self_critique, security_audit

#### 9.4 Structured Limitations Discussion

Must cover: data source limitations, temporal validity, coding system changes (ICD-9 -> ICD-10), external validity, fairness limitations, DCA clinical utility conclusions. If DCA shows no net benefit, must honestly report &mdash; never hide negative results.

</details>

---

## 33 Safety Gates (Gate DAG)

MLGG ships 33 fail-closed gates across the 9-phase pipeline. Each gate emits structured JSON (`failures`, `warnings`, `severity`), exits 0/2, and is CI-replayable.

**Top-level groupings**:
- Cohort / data integrity (C01-C04)
- Split & preprocessing (S01, P01-P05)
- Feature & leakage (F01-F03, L01-L02)
- Model & evaluation (M01-M04, E01-E03)
- Calibration & fairness (CAL01, FAIR01-FAIR02)
- Reporting & publication (RPT01-RPT04)
- Aggregation gates (publication_gate, audit_gate)

**Full reference**: see [`docs/reference/GATES.md`](docs/reference/GATES.md) for the complete table with CLI contracts, failure codes, severity tiers, and DAG dependencies.

---

## 12-Dimension Scoring

Each dimension scored independently, weighted sum yields total score (0-100):

| # | Dimension | Weight | Assessment Content |
|:--|:----------|:------:|:-------------------|
| 1 | Data Integrity | 12 | Split isolation, patient non-overlap, temporal correctness, no duplicate rows |
| 2 | Leakage Prevention | 15 | Target leakage, definition variables, post-index features, feature name patterns |
| 3 | Pipeline Isolation | 12 | Training-set-only preprocessing, imputer/scaler/resampling scope enforcement |
| 4 | Model Selection Rigor | 10 | Candidate pool diversity, one-SE rule, test set isolation, baseline comparison |
| 5 | Statistical Validity | 12 | Bootstrap CI, permutation test, calibration triple, DCA, metric consistency |
| 6 | Generalization Evidence | 10 | Train-test gap, external cohorts, transfer CI, seed stability |
| 7 | Clinical Completeness | 7 | Complete 14-metric panel (MCC, LR+/LR-), confusion matrix, threshold feasibility |
| 8 | Reporting Standards | 7 | TRIPOD+AI 2024, PROBAST+AI 2025, exclusion criteria, limitations |
| 9 | Reproducibility | 6 | Seed locking, version tracking, execution attestation, fingerprint locking |
| 10 | Security & Provenance | 3 | HMAC-SHA256 signatures, AES-256-GCM, audit chain, restricted deserialization |
| 11 | Fairness | 3 | Subgroup analysis, equalized odds, disparate impact ratio, HEAL FPR/FNR |
| 12 | Sample Size | 3 | EPV criteria, Riley triple criteria, shrinkage factor, effective sample size |

**Score Interpretation**:

| Score Range | Grade | Meaning |
|:------------|:------|:--------|
| >=90 | L3 | Top-journal level (Nature Medicine, Lancet, JAMA, BMJ) |
| 75-89 | L2 | Needs supplementation (professional journals) |
| 60-74 | L1 | Major deficiencies (conference papers only) |
| < 60 | &mdash; | Not publishable |

---

## 33 Methodology Rules

The MLGG canonical rule set (MLGG-S01, P01, F01, F02, M01, E01, E02 are unchallengeable; see `CLAUDE.md`). Each rule corresponds to one or more gates that enforce it deterministically.

**Reference**: see [`docs/reference/GATES.md`](docs/reference/GATES.md) (rules + gates cross-table).

---

## 23 Model Families

MLGG validates the 9-phase pipeline across 23 model families covering linear, tree-based, neural, calibrated, and survival-adjacent classifiers (LR / RF / XGBoost / LightGBM / CatBoost / SVM / MLP / TabNet / FT-Transformer / etc.).

**Full reference**: see [`docs/reference/MODEL_FAMILIES.md`](docs/reference/MODEL_FAMILIES.md) for the family-by-family table (algorithm, calibration support, leakage failure modes).

---

## 16 Medical Datasets

16 real-world medical datasets (630K+ rows total) drive the gate test suite: MIMIC-III, eICU, diabetes_130, NHANES, UK Biobank, SUPPORT2, BREAST, HEART, KIDNEY, COVID-19-NHS, etc.

**Full reference**: see [`docs/reference/DATASETS.md`](docs/reference/DATASETS.md) for per-dataset row counts, target definitions, known leakage traps, and the gate-coverage matrix.

---

## 30 Static Analysis Rules (R001-R030)

`mlgg-lint` ships 30 AST-based static analysis rules detecting code-level methodology violations (R001: `scaler.fit(X)` before split; R028: omics naming patterns; etc.). All rules are deterministic Python AST matchers, no LLM in the loop.

**Categories**:
- Pre-split contamination (R001-R005)
- Cross-validation misuse (R006-R010)
- Feature leakage patterns (R011-R016)
- Evaluation misuse (R017-R022)
- Reporting drift (R023-R027)
- Modality scope (R028)

```bash
# Run static analysis on any Python project
python3 -m mlgg_lint /path/to/code/
```

**Full reference**: see [`docs/reference/LINT_RULES.md`](docs/reference/LINT_RULES.md) for rule descriptions, examples of what each catches, and false-positive notes.

---

## 21 Analysis Tools

21 analysis routines complement the 33 gates (Riley sample size, calibration triple, calibration-bin CI, NRI/IDI, learning curve, VIF, non-linearity test, coefficient export, etc.). They are library functions in `scripts/core/_gate_utils.py` surfaced through the gates and the publication workflow — not standalone scripts under `scripts/analysis/`.

100% coverage of [Nature Portfolio ML Checklist V1.1](https://www.nature.com/documents/machine-learning-checklist.pdf) (30 items).

**Full reference**: see [`docs/reference/ANALYSIS_TOOLS.md`](docs/reference/ANALYSIS_TOOLS.md) for the per-tool table (input, output, gate integration).

---

## Codebook RAG (NHANES + UKB)

Variable definitions, skip patterns, instance/array structure and encoding rules in public datasets (NHANES, BRFSS) and large cohorts (UK Biobank) are routinely misread, causing silent data leakage. MLGG ships a dedicated codebook retriever + gate integration for each data family.

### NHANES / cross-sectional (`nhanes_codebook_lookup.py`)

| Layer | Mechanism | Coverage |
|---|------|------|
| Layer 1 | **Manual Codebook Registry** — hand-annotated variable metadata (type, gated missingness, measurement protocol, reverse causality) | 21 NHANES variables |
| Layer 2 | **RAG auto-retrieval** — BM25 + trigram hybrid over the Harvard CCB-HMS codebook (upstream catalog ~58K variables; this repo ships a TSV of ~16K distinct variables) + skip-chain graph | 3,964 variables/cycle |
| Layer 3 | **Disease-KB × Codebook** — extracts exclusion terms from the disease-definition KB and maps them to NHANES codes | auto-flags definition variables |

### UK Biobank (`ukb_codebook_lookup.py`)

UKB's field-instance-array structure (the same field collected at baseline / imaging / repeat visits) is a leakage source NHANES doesn't have. MLGG ships an 8-layer-verified UKB codebook with a dedicated retriever:

- **Scale**: 11,821 fields + 533,286 encoding values + 216 golden seeds + 106 aliases; 8-layer verification (source sha256/byte/line → structural invariants → 1.87M cell-by-cell faithfulness → golden-seed ground truth).
- **Retrieval**: FTS5 BM25 full-text search + alias-tier / title-exact promotion (fixes medical acronyms like `hba1c` that plain BM25 ranks wrong); column-name parsing handles RAP (`p21001_i0_a0`), Showcase (`21001-0.0`), and bare field-ID conventions.
- **Gate integration**: `cohort_definition_gate` calls `validate_columns_for_gate()` to block leakage by `risk_category` — `outcome_derived` / `death_registry` are CRITICAL, `hospital_derived` is WARNING — plus three UKB-specific checks:
  - **Temporal leakage**: feature instance > target instance (e.g. using imaging-visit HbA1c `p30750_i2` to predict a baseline `i0` outcome);
  - **Instance-participation MNAR**: post-baseline visits have low attendance (instance 1 ≈ 4%, instance 2 ≈ 20%); participation < 50% is auto-flagged MNAR;
  - **Categorical encoding**: categorical fields with > 2 categories warn when numerically encoded (false ordinal relationship).
- **Field-list generation**: `--generate [disease]` joins outcome fields from the disease-KB and emits a RAP field list; `--exclude-risk outcome_derived,death_registry,hospital_derived` drops leakage-risk categories.

**Onboarding auto-trigger**: `mlgg onboarding --input-csv nhanes_diabetes.csv` auto-detects dataset/disease/cross-sectional and runs codebook RAG + definition_variable_guard + leakage_gate before training.

**External-validation alignment**: `external_validation_gate` auto-detects degenerate prediction (all-negative / all-positive), prevalence shift, and constant features to prevent meaningless external validation. Missing features are imputed with the training-set median.

See `references/codebooks/dataset-codebook-registry.json`, `scripts/codebooks/nhanes_codebook_lookup.py`, and `scripts/codebooks/ukb_codebook_lookup.py`.

---

## Security Hardening Layer

| Component | Implementation | Status |
|:----------|:---------------|:-------|
| Model Signature | HMAC-SHA256 timing-safe `hmac.compare_digest()` | fail-closed |
| Evidence Encryption | AES-256-GCM (no downgrade &mdash; requires cryptography package) | fail-closed |
| Audit Chain | Append-only JSONL + chained HMAC hashes, fsync per entry | Tamper-proof |
| Deserialization | RestrictedUnpickler module whitelist + callable blacklist | Sandboxed |
| Path Traversal | safe_path() symlink resolution + prefix prohibition + sandbox enforcement | Defended |
| Execution Attestation | OpenSSL detached signatures **+ `trusted_signers.json` fingerprint allowlist (external trust anchor) + freshness window (default 7 days) + bundle path sandbox** + witness arbitration (min 2) + key rotation (180 days) | Fail-closed against self-authentication, replay, and path escape |
| Sensitive Data | 18-pattern scan (API keys, PEM blocks, PHI fields, SSN, credit cards) | Auto-detect |
| Key Protection | .mlgg_model_key chmod 0o600, .gitignore protection, upward search + downgrade warning | Hardened |

---

## Benchmark Results

End-to-end benchmarks on 5 medical datasets (all stored under `experiments/`):

| Dataset | Rows | Features | Prevalence | ROC-AUC | PR-AUC | Calibration (slope) | Key finding |
|--------|------|------|-----------|---------|--------|-------------|---------|
| CKD (chronic kidney disease) | 399 | 24 | 63% | 0.999 | 1.000 | 3.08 | Tiny sample, diagnostic features extremely separable |
| RHC ICU mortality | 5,735 | 54 | 65% | 0.750 | 0.834 | **0.977** | Best calibration, high-prevalence cohort |
| SUPPORT2 critical care | 9,105 | 43 | 26% | 0.789 | 0.610 | 0.955 | Found and excluded 11 leakage / post-index variables |
| NHANES diabetes | 15,549 | 12 | 18% | 0.810 | 0.443 | — | Cross-sectional data, no temporal order |
| Sepsis | 129,392 | 3 | 9% | 0.689 | 0.159 | 0.804 | Only 3 features, limited performance (correctly reflected) |

> Each benchmark ships a full evidence report (33 gate results + session_log). The SUPPORT2 run surfaced and fixed 6 pipeline bugs (feature-leakage detection, categorical-variable retention, scoma encoding, etc.).

---

## Project Structure

**Full directory tree** (scripts / references / tests / …) — LOC snapshot drifts per commit; run `wc -l` for exact:

```
medical-ml-governance-guard/
│
├── scripts/                              # ─── Core Code (106 files, ~83K lines) ───
│   │                                     # File / LOC snapshot 2026-06-13; counts drift per commit.
│   ├── core/              (8)            # Framework foundation
│   │   ├── _gate_framework.py            #   GateIssue/Severity, report envelope v2.0, CLI contract
│   │   ├── _gate_registry.py             #   33-gate DAG (8-layer topological sort, parallel markers)
│   │   ├── _gate_utils.py                #   60+ stat/IO/security functions (calibration, VIF, NRI...)
│   │   ├── _audit_shared.py              #   12-dimension scoring + 12 code anti-pattern regex scan
│   │   ├── _security.py                  #   HMAC signing, AES-256-GCM, RBAC, RestrictedUnpickler
│   │   └── gate_rag_bridge.py            #   offline-only hybrid helper (UNWIRED; gates use bm25.retrieve_for_failure)
│   │   # Note: peer-review KB retrieval (_peer_review_retrieval.py, 793 LOC) moved to
│   │   # scripts/rag/retrieval/bm25.py — the BM25 half of the RAG hybrid ranker.
│   │   # gate_rag_bridge.py is the consumer (gate → RAG); dep direction stays one-way:
│   │   # gates know about RAG, RAG doesn't know about gates.
│   │
│   ├── gates/             (34)           # 33 fail-closed gates (standalone CLI, exit 0/2)
│   │   ├── cohort_definition_gate.py     #   Layer 0: Cohort definition + codebook RAG validation
│   │   ├── request_contract_gate.py      #   Layer 0: Request contract validation
│   │   ├── manifest_lock.py              #   Layer 1: Evidence file integrity locking
│   │   ├── execution_attestation_gate.py #   Layer 2: Execution proof signing
│   │   ├── leakage_gate.py               #   Layer 3: Data leakage detection
│   │   ├── split_protocol_gate.py        #   Layer 3: Split protocol validation
│   │   ├── definition_variable_guard.py  #   Layer 4: Definition variable leakage guard
│   │   ├── feature_lineage_gate.py       #   Layer 4: Feature lineage tracking
│   │   ├── model_selection_audit_gate.py #   Layer 5: Model selection audit
│   │   ├── calibration_dca_gate.py       #   Layer 6: Calibration + Decision Curve Analysis
│   │   ├── fairness_equity_gate.py       #   Layer 6: Fairness + subgroup analysis
│   │   ├── publication_gate.py           #   Layer 7: TRIPOD+AI / PROBAST+AI compliance
│   │   ├── self_critique_gate.py         #   Layer 8: AI self-critique
│   │   ├── security_audit_gate.py        #   Layer 8: Security audit
│   │   └── ... (19 more gates)           #   Covers covariate shift, robustness, seed stability, etc.
│   │
│   ├── orchestration/     (11)           # Workflow orchestration
│   │   ├── mlgg.py                       #   Unified CLI entry (31 subcommands, state machine)
│   │   ├── mlgg_onboarding.py            #   Project init + auto-detect data source/disease/codebook
│   │   ├── mlgg_interactive.py           #   Interactive wizard (play mode)
│   │   ├── mlgg_pixel.py                 #   Pixel-art terminal UI + i18n
│   │   ├── run_dag_pipeline.py           #   Parallel DAG executor (checkpoint resume, layer-parallel)
│   │   ├── run_productized_workflow.py   #   Production pipeline (doctor → preflight → strict → summary)
│   │   ├── run_endurance_test.py         #   Endurance benchmark runner
│   │   └── triage.py / semantic_audit.py / failure_diagnosis.py
│   │
│   ├── training/          (8)            # Model training & data preparation
│   │   ├── train_select_evaluate.py      #   Training engine (5+ model families, one-SE selection)
│   │   ├── split_data.py                 #   Patient-level safe splitting (grouped_temporal / stratified)
│   │   ├── init_project.py               #   Project scaffolding (configs/ + data/ + evidence/)
│   │   └── schema_preflight.py           #   CSV column/type/semantic validation
│   │
│   ├── reporting/         (16)           # Reports, audits & exports
│   │   ├── audit_metrics.py              #   Zero-dep publication-readiness checker
│   │   ├── audit_external_project.py     #   10-dimension project audit (100-point scale)
│   │   ├── generate_audit_report.py      #   TRIPOD+AI/PROBAST+AI audit report
│   │   ├── export_latex.py               #   Publication-ready LaTeX tables
│   │   ├── record_session.py             #   Interactive session recorder (audit replay)
│   │   └── ...                           #   render_user_summary, compliance_certificate, etc.
│   │
│   ├── codebooks/         (13)           # Data dictionary tools (7.0K LOC)
│   │   ├── nhanes_codebook_lookup.py     #   NHANES ~16K distinct variable FTS5 full-text search
│   │   ├── ukb_codebook_lookup.py        #   UKB 12K field + disease-KB join + --exclude-risk
│   │   ├── build_ukb_codebook_db.py      #   UKB Showcase → SQLite (11,821 fields + 533K encoding values)
│   │   ├── verify_ukb_codebook.py        #   UKB 8-layer verify: L1 sha / L2 49 HARD invariants / L2c cell-by-cell / L3 golden seeds / L3b disease-KB / content-facet hash / (L4 live)
│   │   ├── verify_ukb_against_live.py    #   L4 live cross-check vs biobank.ndph.ox.ac.uk
│   │   └── ...                           #   fetch/build/verify for NHANES + codebook_factory
│   │
│   ├── review/            (11)           # Paper analysis & peer review (incl. llm_paper_audit, llm_review)
│   │   ├── peer_review_lookup.py         #   154 NC+CM papers × 817 review opinions
│   │   ├── backfill_peer_review_gates.py #   Backfill reviews into gate × tag index
│   │   ├── add_robustness_permutation_gates.py  # Extend review index with robustness/permutation
│   │   ├── correct_subgroup_overmatch.py #   Fix subgroup over-match in review index
│   │   └── ...                           #   batch_journal_review, extract/score metadata
│   │
│   ├── rag/               (5)            # Dense-vector RAG over the peer-review KB (__init__ + 4 modules incl. _enrich + index/ + retrieval/ + evals/ subpkgs)
│   │   ├── config.py                     #   Constants / paths / weights (BGE-small, .cache/rag/, dense/BM25/tag)
│   │   ├── embeddings.py                 #   sentence-transformers wrapper (singleton model loader + normalize)
│   │   ├── query.py                      #   [entry point] High-level API + CLI (--gate / --codes / --top-k / --format)
│   │   ├── index/                        #   Index subpackage: builder.py (KB → npz) + cache.py (atomic writes / sha256)
│   │   ├── retrieval/                    #   Retrieval signal subpackage: dense.py (cosine) + bm25.py (keyword re-rank) + hybrid.py (fusion)
│   │   └── evals/                        #   Evals subpackage: harness.py (peer-review retrieval precision benchmark)
│   │   # Note: gate → RAG bridge (gate_rag_bridge.py, 51 LOC) lives in scripts/core/ as RAG's consumer,
│   │   # not inside scripts/rag/ — keeps the dep direction one-way (gates → RAG).
│   │
│   └── diagnostics/       (34)           # Environment, docs-consistency & KB hygiene
│       ├── env_doctor.py                 #   Dependency health check
│       ├── mlgg_web.py                   #   Flask Web UI
│       ├── check_docs_consistency.py     #   SKILL.md ↔ README ↔ reviewer.yaml drift detector (pre-commit)
│       ├── check_readme_stats.py         #   README CN/EN stat parity + live-KB freshness
│       ├── disease_kb_review_check.py    #   Disease-KB clinical review checklist generator
│       ├── kb_hygiene_check.py           #   KB provenance / citation / freshness check
│       └── ...                           #   gate visualization, threshold analysis, policy generator
│
├── tests/                  (216)         # ─── Tests (~35K lines) ───
│   ├── conftest.py                       #   Shared fixtures (tmp_path, path injection, test data)
│   ├── test_*_gate.py      (33)          #   One test file per gate
│   ├── test_*_e2e.py       (8)           #   End-to-end flow tests (onboarding, workflow, train, split, rag)
│   ├── test_stress_*.py    (5)           #   Stress tests (audit chain, pipeline, numeric, security)
│   ├── test_security*.py   (4)           #   Security + red team tests
│   └── SKILL_RED_TEAM.md                 #   Red team attack scenario documentation
│
├── references/                           # ─── Knowledge Bases (8 domain subdirectories) ───
│   ├── standards/          (6)           # Reporting standards
│   │   ├── tripod-ai-official-checklist.json     # TRIPOD+AI 2024 (27 machine-verifiable items)
│   │   ├── probast-ai-signalling-questions.json  # PROBAST+AI 2025 (4-domain bias assessment)
│   │   ├── stard-ai-checklist.json               # STARD+AI diagnostic accuracy
│   │   └── journal-rigor-standards.json          # 5 top-tier journal review standards
│   │
│   ├── methodology/        (6)           # Methodology knowledge
│   │   ├── disease-definition-knowledge-base.json  # 11 diseases (ICD, labs, meds, UKB fields)
│   │   ├── leakage-taxonomy.md                     # Kapoor 8-type leakage classification
│   │   └── literature-knowledge-base.json          # 58 IF>10 literature citations
│   │
│   ├── codebooks/                        # Data dictionaries
│   │   ├── nhanes/         (8+SQLite)    #   ~16K distinct vars (Harvard upstream catalog ~58K) + codebook entries + BM25 index
│   │   ├── ukb/            (12+SQLite)   #   UKB Showcase 11,821 fields + 533,286 encoding values + 216 golden seeds + 106 aliases + 8-layer verification (source_manifest.json + ukb_golden_fields.yaml + KNOWN_GAPS.md)
│   │   └── dataset-codebook-registry.json  # Generic registry (BRFSS/NHIS/MIMIC)
│   │
│   ├── case-studies/                     # Peer review KB ("others review others" → structured KB)
│   │   ├── peer-review-kb.json           #   817 structured review opinions (indexed by gate/dim/tag)
│   │   ├── nature_communications/        #   NC peer-review PDF corpus (catalog/extraction counts: see peer-review-kb.json)
│   │   └── <journal>/<disease>/          #   5 journals × 10 disease domains
│   │
│   ├── templates/          (27)          # JSON templates (request, split, evaluation, attestation...)
│   ├── operations/         (13)          # Runtime KBs (107 error diagnoses, scoring, gate matrix)
│   ├── protocols/          (16)          # Phase 1-9 rules + audit/blind-audit/sampling protocols
│   ├── attestation/        (3)           # HMAC signing onboarding + trusted-signers template
│   ├── retrieval_eval/     (2)           # Peer-review retrieval benchmarks (baseline + scenarios)
│   └── docs/               (8)           # Architecture, API-Reference, Quickstart, Troubleshooting
│
├── plugin/                               # ─── Static Analysis Lint (independent sub-package) ───
│   ├── mlgg_lint/          (9+30 files)  # AST-level 30 leakage detection rules (R001-R030)
│   │   └── rules/                        #   fit_before_split, smote_on_test, target_encoding_leak...
│   ├── tests/              (5+60 samples)# good/bad samples + CLI/engine tests
│   ├── vscode/             (4)           # VS Code extension
│   └── pyproject.toml                    # Independent package config (pip install -e plugin/)
│
├── agents/                 (3)           # ─── Multi-Agent Configs ───
│   ├── extractor.yaml                    #   Paper → metadata.json (Sonnet/Gemini/GPT-4o)
│   ├── reviewer.yaml                     #   metadata → 12-dim review (Sonnet/Gemini/GPT-4o)
│   └── README.md                         #   Agent role separation docs
│
├── examples/               (22)          # ─── Example Data + Project Templates ───
│   ├── *.csv               (16)          #   16 medical datasets (630K+ rows, UCI/CDC/NHANES/NCI)
│   ├── download_*.py       (4)           #   Data downloaders (real_data, cdc, nhanes, nci_gdc)
│   ├── demo_diabetes130/                 #   Complete 9-phase reference implementation
│   └── template/                         #   Reusable project scaffold (cp -r, then add your data)
│
├── papers/                               # ─── Paper Audit Library ("we review others") ───
│   ├── README.md                         #   Metadata review methodology + 12-dim scoring standard
│   ├── templates/                        #   paper_metadata_template.json
│   └── <journal>/<disease>/<author>/     #   PDF + metadata.json + audit_output/
│
├── experiments/                          # ─── E2E Benchmark Suite ───
│   └── authority-e2e/                    #   4 UCI dataset adversarial validation + benchmark matrix
│
├── .claude/                              # ─── Claude Code Configuration ───
│   ├── commands/mlgg.md                  #   /mlgg skill definition (9-phase state machine)
│   └── QUEUE_PROMPTS.md                  #   Prompt template library (66KB, gate review/dev tasks)
│
├── .github/workflows/      (5)          # ─── CI/CD ───
│   ├── ci-unit.yml                       #   Fast unit tests (2-5 min)
│   ├── ci-extended.yml                   #   Extended tests (30-45 min)
│   ├── ci-full.yml                       #   Full tests + benchmarks (60+ min)
│   ├── ci-overnight.yml                  #   Authority benchmarks + stress tests (overnight)
│   └── ci-security.yml                   #   Security audit + red team + RBAC
│
└── ROOT FILES
    ├── CLAUDE.md                         #   Agent operating protocol (reviewer role + safety bounds)
    ├── SKILL.md                          #   /mlgg skill definition (9-phase methodology guide)
    ├── pyproject.toml                    #   Package metadata + dependency declarations
    ├── README.md / README_EN.md          #   Project documentation (Chinese / English)
    ├── CONTRIBUTING.md                   #   Development standards
    ├── CHANGELOG.md                      #   Version history
    └── LICENSE                           #   PolyForm Noncommercial 1.0.0
```

### Data Flow

```
User CSV ──→ /mlgg (orchestration)
              │
              ├─ Phase 1: cohort_definition_gate ←── codebooks/ (variable semantic validation)
              ├─ Phase 2: split_data.py + split_protocol_gate
              ├─ Phase 3-4: leakage/feature gates ←── methodology/ (leakage taxonomy)
              ├─ Phase 5: train_select_evaluate.py + model gates
              ├─ Phase 6: calibration/evaluation gates ←── standards/ (TRIPOD+AI)
              ├─ Phase 7-8: SHAP/fairness gates
              └─ Phase 9: publication_gate + self_critique_gate
                            │
                            ├─ evidence/ (JSON reports + HMAC audit chain)
                            └─ case-studies/peer-review-kb.json (citing review opinions)
```

### Four Audit Paths

| Path | Executor | Input | Output |
|------|----------|-------|--------|
| **A. Paper metadata review** | API agents (`agents/extractor.yaml` → `reviewer.yaml`) | Paper PDF (paper text treated as untrusted data, prompt-injection defended) | 12-dim score + Major/Minor/Questions |
| **B. 33-gate full pipeline** | Claude Code (`/mlgg`) | User data + code (optional `--cohort-spec` for inclusion/exclusion cascade) | evidence/ reports + Table 1 (TRIPOD+AI 13a) + compliance cert |
| **C. Static Lint scan** | Claude Code (`mlgg lint`) | Python source (.py/.ipynb) | R001-R030 leakage detection report |
| **D. Quick metrics audit** | `mlgg audit-metrics --metrics '{}'` | Paper Table 2 numbers (no data files needed) | TRIPOD+AI compliance gap report |

Packaging: two pip packages (`mlgg-lint` standalone, `ml-governance-guard` bundles the 30-subcommand CLI). `audit-metrics` is a subcommand under `mlgg`, not a separate package. Full subcommand inventory: see `SKILL.md` §"Quick Dispatch".

---

## Installation Guide

```bash
git clone https://github.com/Furinaaa-Cancan/medical-ml-governance-guard.git
cd medical-ml-governance-guard
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt

# Optional: model backends + class-imbalance helpers + visualization
python3 -m pip install -r requirements-optional.txt

# Verify
python3 scripts/orchestration/mlgg.py doctor
```

**Requirements**: Python 3.10+, numpy, pandas, scikit-learn, scipy, joblib.

**Optional**: xgboost, catboost, lightgbm, tabpfn, optuna, shap, flask, cryptography, imbalanced-learn.

### Developers: local pre-commit hooks (recommended)

Same rule set as CI, ~3 second local feedback before push:

```bash
python3 -m pip install --user pre-commit
pre-commit install
```

Configured in `.pre-commit-config.yaml`:
- `ruff` — identical to `ci-unit.yml` (E/F/W, excluding ML-code-common E501/E741/etc)
- `mlgg-lint-selfcheck` — lints `mlgg-lint`'s own source with the 30 AST rules (dog-fooding)
- `docs-consistency` — when SKILL.md / README(_EN).md / agents/reviewer.yaml change, verifies the 12-dimension scoring weights stay in sync

A separate git-native **pre-push** hook (README stats drift + ruff + RAG smoke) is one command to enable: `make install-hooks`. See [CONTRIBUTING.md](./CONTRIBUTING.md#pre-push-hook-recommended) for details.

---

## Command Reference

| Goal | Command |
|:-----|:--------|
| Audit external project | `python3 scripts/reporting/generate_audit_report.py --project-dir /path` |
| Interactive exploration | `python3 scripts/orchestration/mlgg.py play` |
| Guided first run | `python3 scripts/orchestration/mlgg.py onboarding --project-root /tmp/demo --mode guided --yes` |
| Publication-grade verdict | `python3 scripts/orchestration/mlgg.py workflow --request <project>/configs/request.json --strict` |
| Environment check | `python3 scripts/orchestration/mlgg.py doctor` |
| Initialize project | `python3 scripts/orchestration/mlgg.py init --project-root /tmp/project` |
| Safe data splitting | `python3 scripts/orchestration/mlgg.py split -- --input data.csv --patient-id-col id --target-col y` |
| Train model | `python3 scripts/orchestration/mlgg.py train --interactive` |
| Static Lint | `python3 -m mlgg_lint /path/to/code/` |
| Download datasets | `python3 examples/download_real_data.py heart` |
| DAG visualization | `python3 scripts/orchestration/run_dag_pipeline.py --show-dag` |
| Export review prompt | `python3 scripts/reporting/export_review_prompt.py` |
| Batch journal review | `python3 scripts/orchestration/mlgg.py batch-review --manifest manifest.json` |

---

## Literature Foundation

<details>
<summary><strong>Complete Literature Table by Phase (click to expand)</strong></summary>

### Phase 1: Sample Size & Cohort

| Methodological Decision | Literature Source | MLGG Implementation |
|:------------------------|:-----------------|:--------------------|
| Riley triple criteria | Riley RD et al. *Stat Med.* 2019;38(7):1276-1296 | `riley_sample_size()` |
| Sample size tutorial | Riley RD et al. *BMJ.* 2020;368:m441 | Bound criteria report |
| EPV >= 10 (legacy) | Peduzzi P et al. *J Clin Epidemiol.* 1996;49(12):1373-1379 | Fallback check |

### Phase 2: Data Splitting

| Methodological Decision | Literature Source | MLGG Implementation |
|:------------------------|:-----------------|:--------------------|
| Patient-level split | Steyerberg EW. *Clinical Prediction Models.* 2019 Ch.5 | MLGG-S01 |
| Temporal split | Futoma J et al. *Lancet Digit Health.* 2020;2(9):e489 | MLGG-S02 |

### Phase 3: Preprocessing

| Methodological Decision | Literature Source | MLGG Implementation |
|:------------------------|:-----------------|:--------------------|
| Fit on train only | Kaufman S et al. *ACM TKDD.* 2012;6(4):1-21 | MLGG-P01/P03/P04 |
| Tiered missingness | Madley-Dowd P et al. *J Clin Epidemiol.* 2019;110:63-73 | MLGG-P06 |
| SMOTE harms calibration | van den Goorbergh RWM et al. *JAMIA.* 2022;29(9):1525-1534 | MLGG-P02 |

### Phase 4: Feature Selection

| Methodological Decision | Literature Source | MLGG Implementation |
|:------------------------|:-----------------|:--------------------|
| Elastic Net | Zou H, Hastie T. *JRSS-B.* 2005;67(2):301-320 | alpha/C joint CV |
| Stability selection | Meinshausen N, Buhlmann P. *JRSS-B.* 2010;72(4):417-473 | 100 subsamples, threshold 0.6 |
| Group LASSO | Yuan M, Lin Y. *JRSS-B.* 2006;68(1):49-67 | OneHot grouping |
| No univariate screening | Heinze G et al. *Biometrical J.* 2018;60(3):431-449 | MLGG-F04 |

### Phase 5: Model Training

| Methodological Decision | Literature Source | MLGG Implementation |
|:------------------------|:-----------------|:--------------------|
| Valid performance > gap | Yang Z et al. *KDD 2023* | MLGG-M04 |
| Optimism correction | Steyerberg EW. *Clinical Prediction Models.* 2019 Ch.17 | `bootstrap_optimism_correction()` |

### Phase 6: Evaluation

| Methodological Decision | Literature Source | MLGG Implementation |
|:------------------------|:-----------------|:--------------------|
| Calibration triple | Van Calster B et al. *BMC Med.* 2019;17:230 | `calibration_metrics()` |
| MCC over F1 | Chicco D, Jurman G. *BMC Genomics.* 2020;21:6 | MLGG-E02 |
| LR+/LR- for clinical decisions | Deeks JJ, Altman DG. *BMJ.* 2004;329:168-169 | MLGG-E02 |
| DCA | Vickers AJ, Elkin EB. *Med Decis Making.* 2006;26(6):565-574 | `calibration_dca_gate` |
| NRI / IDI | Pencina MJ et al. *Stat Med.* 2008;27(2):157-172 | `compute_nri_idi()` |
| 5-domain evaluation | Van Calster B et al. *BMC Med.* 2019;17:230 + Steyerberg EW. *Clinical Prediction Models.* 2019 | Framework coverage |

### Phase 7: Interpretability

| Methodological Decision | Literature Source | MLGG Implementation |
|:------------------------|:-----------------|:--------------------|
| SHAP theory | Lundberg SM, Lee SI. *NeurIPS 2017* | `shap_interpretability_gate` |
| TreeSHAP | Lundberg SM et al. *Nature MI.* 2020;2:56-67 | TreeExplainer |
| Proportional normalization | Ponce-Bobadilla AV et al. *CTS.* 2024;17(11):e70056 | L1 normalization |
| Rashomon effect | Breiman L. *Stat Sci.* 2001;16(3):199-231 | Multi-model ensemble |

### Phase 8: Fairness & Equity

| Methodological Decision | Literature Source | MLGG Implementation |
|:------------------------|:-----------------|:--------------------|
| Fairness assessment recommendation | Collins GS et al. *BMJ.* 2024;385:e078378 (TRIPOD+AI) | `fairness_equity_gate` |
| Racial bias in health algorithms | Obermeyer Z et al. *Science.* 2019;366:447-453 | `fairness_equity_gate` |
| Subpopulation applicability | Moons KGM et al. *BMJ.* 2025;388:e082505 (PROBAST+AI) | subgroup calibration + DCA |

### Phase 9: Reporting & Compliance

| Methodological Decision | Literature Source | MLGG Implementation |
|:------------------------|:-----------------|:--------------------|
| TRIPOD+AI 2024 | Collins GS et al. *BMJ.* 2024;385:e078378 | 27-item checklist |
| PROBAST+AI 2025 | Moons KGM et al. *BMJ.* 2025;388:e082505 | 4-domain ROB |
| Leakage taxonomy | Kapoor S, Narayanan A. *Patterns.* 2023;4(9):100804 | All 33 gates covered |

### Foundational Reviews

| Literature | Core Argument |
|:-----------|:-------------|
| Chekroud AM et al. *Science.* 2024;383:164-167 | "Illusory generalizability" &mdash; ML models accurate within training trial, random outside |
| Wynants L et al. *BMJ.* 2020;369:m1328 | COVID prediction models: 94% high ROB by PROBAST; systematic evidence of widespread bias |
| Collins GS, Dhiman P, Ma J, et al. *BMJ.* 2024;384:e074819 | Calibration-in-the-large, calibration slope, bootstrap internal validation; split-sample NOT recommended |

</details>

---

## Claude Code Integration

MLGG provides a Claude Code slash command `/mlgg`. When activated, Claude switches to Nature Methods / JAMA-level reviewer mode, guiding users through the 9-phase workflow with real-time methodology checking.

```bash
# In Claude Code terminal:
/mlgg
```

The AI will automatically:
- Proactively guide through all 9 phases
- Cite 154 NC+CM peer-review papers (817 structured review opinions) as evidence
- Automatically detect common leakage patterns in code
- Generate structured audit reports and fix recommendations

---

## CI/CD

| Pipeline | Trigger | Scope | Timeout |
|:---------|:--------|:------|:--------|
| **ci-unit** | Push / PR | Unit tests, Python 3.10-3.12 | 20 min |
| **ci-security** | Push / PR | Security tests, gate validation, knowledge base integrity, TRIPOD/PROBAST checks | 30 min |
| **ci-full** | Nightly (3am) | Full onboarding demo, publication benchmarks | 360 min |
| **ci-extended** | Weekly (Sunday 4am) | Extended observational benchmarks | 480 min |

---

## Documentation Map

| File | Content | Audience |
|---|---|---|
| `README.md` (Chinese) | Full Chinese reference + portal | Chinese readers |
| `README_EN.md` (this file) | English portal + quickstart + links | International readers |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Component map, hybrid ranker, cache, eval infra | Maintainers |
| [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md) | Hook setup, pre-commit, pre-push | Contributors |
| [`docs/RAG_TROUBLESHOOTING.md`](docs/RAG_TROUBLESHOOTING.md) | Common errors + cold-start + 4 weak dimensions | RAG users |
| [`docs/KB_TAG_STYLE_GUIDE.md`](docs/KB_TAG_STYLE_GUIDE.md) | KB tag vocabulary conventions | KB editors |
| [`docs/retrieval/RAG_WAVE_1_TO_8_RETRO.md`](docs/retrieval/RAG_WAVE_1_TO_8_RETRO.md) | 8-wave RAG optimization retrospective + 5 anti-patterns | Historians |
| [`docs/retrieval/RAG_WAVE_9_TO_12_RETRO.md`](docs/retrieval/RAG_WAVE_9_TO_12_RETRO.md) | RAG Wave 9-12 retrospective (dilutor discovery + fix path) | Historians |
| [`docs/PROCESS_DEBT.md`](docs/PROCESS_DEBT.md) | Project-level process debt (PD-01..PD-04: stash debt / sibling fix-forward / virtual-wave / ghost regression) | Orchestrator / Maintainers |
| [`docs/BENCHMARK_OVERVIEW.md`](docs/BENCHMARK_OVERVIEW.md) | Two-benchmark map: MLGG-Bench (RAG component, 305 scenarios) vs NCPR-Bench (end-to-end system, 30 papers) | Tuners / Evaluators |
| [`docs/PRODUCTS.md`](docs/PRODUCTS.md) | Two product lines (governance Mode A vs review Mode B/C): boundary, CLI groups, benchmark / GT / drift contrasts (W28-S0) | Decision-makers / New contributors |
| [`docs/adr/`](docs/adr/) | Architecture Decision Records (ADR 0001: `_mmr_breakdown` SHIP decision) | Designers |
| [Retrieval findings](docs/retrieval/RAG_PATH_FINDINGS.md) · [Investigation plan](docs/retrieval/RAG_PATH_INVESTIGATION_GOAL.md) | Gate BM25 and offline evaluation | Maintainers |
| [Feature availability](docs/reference/temporal-features.md) | Opt-in row-level timestamp checks | Data auditors |
| [`docs/reference/GATES.md`](docs/reference/GATES.md) | 33-gate complete reference | International reference |
| [`docs/reference/LINT_RULES.md`](docs/reference/LINT_RULES.md) | R001-R030 lint reference | International reference |
| [`docs/reference/DATASETS.md`](docs/reference/DATASETS.md) | 16 medical datasets | International reference |
| [`docs/reference/MODEL_FAMILIES.md`](docs/reference/MODEL_FAMILIES.md) | 23 model families | International reference |
| [`docs/reference/ANALYSIS_TOOLS.md`](docs/reference/ANALYSIS_TOOLS.md) | 21 analysis tools | International reference |
| [`docs/SECURITY_TRIAGE.md`](docs/SECURITY_TRIAGE.md) | CodeQL alert triage rationale (first scan 2026-05-17: 344 → 1 real fix + 4 hardened + filters) | Security reviewers |

---

## License & Citation

**PolyForm Noncommercial License 1.0.0** &mdash; See [LICENSE](./LICENSE).

### Academic Citation (Required)

```bibtex
@software{mlgg2026,
  title   = {ML Governance Guard (MLGG): Publication-Grade Integrity Standard
             for Medical Prediction Models},
  author  = {Weng, Can},
  year    = {2026},
  version = {1.0},
  url     = {https://github.com/Furinaaa-Cancan/medical-ml-governance-guard},
  note    = {33 fail-closed audit gates, 9-phase workflow,
             TRIPOD+AI 2024 / PROBAST+AI 2025 compliant}
}
```

### Usage Permissions

| Use Case | Permitted | Conditions |
|:---------|:---------:|:-----------|
| Personal learning & research | Allowed | No authorization needed |
| **All other uses below** | **Authorization required** | **Contact author first** |
| Using MLGG methodology in academic papers | Authorization required | Obtain written permission + must cite |
| Teaching/classroom/training | Authorization required | Contact author |
| Derivative projects (open or closed source) | Authorization required | Contact author |
| Enterprise/institutional internal use | Authorization required | Contact author |
| Commercial use | **Prohibited** | Requires separate commercial license |
| Unauthorized methodology reproduction | **Prohibited** | Constitutes academic misconduct |

**Except for personal learning and research, any form of use requires prior written authorization from the author.** Unauthorized use (including but not limited to academic publication, teaching citations, derivative development, institutional deployment) violates this license. Uncited methodology reproduction constitutes academic misconduct and will be reported to relevant journal editors.

Contact: via [GitHub Issues](https://github.com/Furinaaa-Cancan/medical-ml-governance-guard/issues) or the author's homepage.
