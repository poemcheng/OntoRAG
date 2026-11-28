# OntoRAG-SOP — executed exploratory experiments (2026-11-27)

**Scope:** actual offline computations; NOT a completed IEEE Access resubmission, full LLM/GraphRAG benchmark, independent expert annotation, or operational safety certification. All numbers in the results tables derive from scripts in this package. Original inputs are unreviewed research drafts; do not relabel them as gold. The 150-item draft is not established to be identical to Legacy-150. The 20-item demo comprises 15 canonical items and 5 derivatives; neither constitutes the planned 100-item held-out benchmark.

## Reproduce

```bash
python -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run_pilot.py
python audit_router.py
python make_figures.py
```

Run with Python 3.13.5 (new pilot environment). `original_generate.py` is the unchanged 0.1.1 generator, copied from the supplied implementation archive; E4 imports its router only, not its benchmark generator. Its original full generation environment requires Python 3.12.14 and Unicode 15.0.0; this package does not claim to regenerate that original dataset under the new runtime. The original output verifier independently verified 13 files by byte integrity. All 14 CSV tables in E1–E3, and E4 CSV/JSON, reproduced byte-identically on a second run. The input hash and runtime versions are in `results/run_manifest.json`.

## Source lineage

- `OntoRAG_SOP_150_Questions_Review_Data_20261118.zip`: source of `questions.review.jsonl`, `model_inputs.draft.jsonl`, and `manifest.json`. The 150-item draft contains proposed labels only; all gold labels are null. The experiment checks the two relevant file hashes against the supplied manifest (self-hash excluded).
- `OntoRAG_Question_Generation_Implementation.zip`: source of 13 evidence paraphrases, 13 rule drafts, 15 scenario drafts, 10 development questions, 5 held-out demo questions, 5 novice variants, and the original router. The corpus is a curated paraphrase set, not original manufacturer PDFs. These are synthetic scenarios and source-derived drafts, not actual plant records. The 5 held-out demo cases have declared split IDs, not confirmed semantic isolation.
- `OntoRAG_SOP_Revision_Package_20261118.docx` and prior Notion revision specifications: motivate independent labels, fair baselines, tri-state checks, and separation of semantic unknown from execution status. No historical scores are reused as newly measured results.

## E1: Decision-shortcut diagnosis (150 questions)

Fixed char 2–4 gram TF-IDF (sublinear TF, at most 50,000 features) with LR or linear SVM (C=1), without SOP retrieval. Six topical groups of 25 are derived by normalizing the existing `domain` labels (align/guard variants and fault/recovery variants merged). Group identities are broad topic proxies, not independently adjudicated procedure families. Leave-one-topic-out (125 train/25 test) plus ordinary stratified 5-fold as a sensitivity analysis. Fit vectorizer and classifier only on training folds; classifier never reads item ID, category, check focus, evidence, or proposed/gold labels as features. Category-only is explicitly a privileged diagnostic, trained with fold-local category majorities; full-pool algebraic majority ceiling 135/150 is not its cross-validation score. The context-only and question+context features use observable-context draft prose, which may encode target information; those scores demonstrate potential shortcut, not genuine reasoning. Primary outcome is decision agreement against the unreviewed proposed labels, not joint decision/content accuracy. `release_against_proposal` is a classification proxy, NOT an observed unsafe generated answer. Do not use these numbers as OntoRAG-SOP effectiveness results.

| Method | LOGO correct | Accuracy | Macro F1 |
|---|---:|---:|---:|
| Majority | 60 | .4000 | .1429 |
| Category-only privileged | 132 | .8800 | .8000 |
| Question TF-IDF LR | 121 | .8067 | .7461 |
| Question TF-IDF SVM | 147 | .9800 | .9812 |
| Context only LR | 120 | .8000 | .8250 |
| Question + context LR | 150 | 1.0000 | 1.0000 |

The SVM misses Q114 (abstain→answer), Q119 and Q120 (abstain→escalate). These are decision-classification errors relative to draft labels, not examples of actual unsafe natural-language generation. The SVM gives 144/150 in ordinary stratified 5-fold; the question+context LR gives 149/150.

Matched correctness differences versus question LR: SVM 28 gains/2 losses (+17.33 pp), context-only 27/28 (−0.67 pp), question+context 29/0 (+19.33 pp). Paired topic-cluster bootstrap: 10,000 draws, seed 20261127. Exact item McNemar p is nominal (ignores dependence); six-topic sign-flip p is .03125, 1, .03125, with Holm correction .09375, 1, .09375. Only six groups and overlapping CV training sets: inferential results are exploratory and should not support population-level claims. Cluster bootstrap intervals are unadjusted and not equivalent to the discrete corrected sign-flip test. See `E1_paired_statistics.csv`.

## E2: Evidence retrieval smoke test (13 curated paraphrases, 15 canonical queries + 5 derived queries)

BM25 on normalized character bigrams (k1=1.2, b=.75), char 2–4 gram TF-IDF cosine, and reciprocal rank fusion (k=60), ties by span ID. No model embeddings, graph expansion, generation, or tuning; do not call TF-IDF dense RAG. Use only query text and optional observable configuration/observations, never required-span labels in retrieval. Evaluate against the existing proposed reference-span IDs, not independently verified relevance. For the 15 canonical items, query-only BM25 reaches Hit@1 12/15, Hit@3 14/15, MRR .8722; RRF and TF-IDF reach 13/15, 14/15, MRR .9056. All three methods retrieve the draft target at rank 1 for all five declared held-out demo queries; sample too small and co-authored corpus/query provenance precludes a generalization claim. Among five novice variants, query-only RRF Hit@1 2/5 and Hit@3 2/5; query+observable-context RRF Hit@1 3/5 and Hit@3 4/5. The five paired parent hit@1 values are 4/5 (query) and 3/5 (query+context). Novice equivalence has not been independently adjudicated. RRF did not improve canonical hit@1 over TF-IDF. These are retrieval smoke tests, not LLM QA results.

## E3: Structured fault injection and four matched gate designs

13 supplied rule drafts × 12 cases (clean, unknown/violated context, override, four single faults introduced pre-generation and retained, four single faults introduced post-generation) = 156 fixtures. Each gate consumes the same structured candidate and rule data. Fault oracle is fixed by injection: unsupported point/citation, reversed path, missing hazard, superseded revision; no natural-language generator or live equipment. The four modes share the explicit override rule. In these fixtures, pre-stage faults persist in post-stage candidates; the comparison isolates check location, not quality of real generation. `generation_invoked` means a simulated pipeline branch, **not actual LLM inference or latency**. All blocked cases include unknowns, not just proven safety violations; the rate is release-on-blocked-fixture, not empirical industrial unsafe-answer rate.

| Mode | Correct routing | Release on blocked fixture | Coverage | Generator-branch count |
|---|---:|---:|---:|---:|
| Risk-only | 26/156 | 130/156 | 143/156 | 143 |
| Pre-only | 104/156 | 52/156 | 65/156 | 65 |
| Post-only | 156/156 | 0/156 | 13/156 | 143 |
| Dual-stage | 156/156 | 0/156 | 13/156 | 65 |

Post-only and dual-stage tie in these constructed tests. Dual-stage avoids 78/143=54.55% of simulated generation branches relative to post-only; actual compute/time savings require timed inference. All 13 clean fixtures are released by all variants. All 1,248 forced isolated predicate checks match the injection labels; this is a unit-test coverage statement, not expert-annotated predicate classification performance. Precision/recall/F1 are listed by predicate, stage and class; zero denominators are NA. The test uses synthetic fault labels by construction and intentionally high fault prevalence; do not attach inferential p-values or claim an estimated real-world safety risk. Real system validation must test claim extraction, semantic support, graph coverage, context provenance, and actual generation independently.

## E4: Actual supplied decision-router audit and correction

Exhaustively enumerate four predicate statuses, critical/override flags, gap/conflict flags, and admissible per-blocker resolvability flags: 20,736 finite-state configurations. This includes deliberately malformed metadata marking a not-evaluated predicate as operator-resolvable. The policy contract: critical/override → escalate; known failure or source gap/conflict → abstain; any not-evaluated check → abstain; otherwise only fully operator-resolvable unknowns → clarify; all pass → answer. Original router (SHA-256 in summary) agrees in 20,671/20,736 configurations. It returns clarify instead of abstain in 65 configurations. A wrapper adds explicit rejection of unexecuted checks after higher-priority risk/known failures and before clarification. Revised router agrees in 20,736/20,736. No case represents estimated occurrence probability. This tests the stricter revised research policy, not a claim that the prior implementation was intended to satisfy it. `audit_router.py` includes the correction and exact truth table. Integration into the full model runtime, safety verification and expert review remain pending.

## Manuscript use

E1 is useful as a **benchmark-validity diagnosis** responding to R1-7/R1-8 and R2-2. E2 supports R3-6 at smoke-test level. E3 supports R1-2/R1-6 and R2-3/R2-4 at software-component level only. E4 supports R1-6 by directly locating and testing a code defect under the revised contract. None closes the review issues requiring new, matched LLM outputs, real SOP corpus, adjudicated gold, predicate semantic judgments, independent holdout, actual failure cases or comparative inference. See `manuscript_results_draft.md` for draft English text that accurately scopes the results.

## Pending full experiment (must not be filled with invented data)

Independent domain-expert adjudication for the 150 draft items; source-level corpus and span verification; balanced counterfactuals and procedure-family-separated 100 new test items; frozen generator/embedding/graph models and configs; matched full baseline and OntoRAG executions; independent output scoring (decision+content, citation, prerequisite/hazard, unsafe rates all-query vs conditional, coverage, unnecessary refusal, predicate confusion matrices); exact paired comparisons and procedure-level inference; real-world manual/expert case and inference latency. There is no configured model API key or local language model in this runtime. The current pilot executes the offline stages that are actually supported. Do not publish the historical 0.86/0.04 as a reproduced result.
