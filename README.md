# OntoRAG-SOP | 可稽核工業 SOP 問答研究

Predicate-gated ontology-aware retrieval-augmented generation for auditable industrial SOP question answering.

## Status / 研究狀態

The executed 2026-11-27 pilot (E1–E4) investigates dataset shortcuts, lexical evidence retrieval, staged predicate gates and a finite-state router contract. These are **exploratory and software-verification results**, not an end-to-end LLM/GraphRAG benchmark, expert-adjudicated gold labels, or operational safety certification. Do not equate the new 150-question draft with the historical benchmark or reuse historical 0.86/0.04 as newly verified performance.

| Experiment | Result | Evidence boundary |
|---|---|---|
| E1 | Question-only SVM 147/150 (98%); question+context LR 150/150 | Agreement with proposed decisions; benchmark shortcut, not QA accuracy |
| E2 | BM25 12/15 Hit@1; TF-IDF/RRF 13/15; 14/15 Hit@3 | 13 draft paraphrases; 15 canonical queries and 5 variants |
| E3 | Post-only and dual-stage each 156/156 correct routes; 143→65 simulated generation branches | Constructed structured fault injections, not actual generation latency |
| E4 | 65 router-policy mismatches corrected in 20,736 enumerated states | Exhaustive finite-state contract within tested space, not field probability |

See [pilot analysis and reproduction instructions](pilot/README.md), [results draft](pilot/manuscript_results_draft.md), [summary tables](pilot/results/), and [architecture figures](figures/).

## Reproduction scope

The public repository is being populated with available text artifacts, source and selected results. The complete original pilot archive (OntoRAG_Pilot_20261127.zip) contains all input snapshots, scripts, item-level results and figures. It is not yet fully transferred to GitHub; use the locally provided archive for exact reproduction, preserving the original checksums. See [TRANSFER_STATUS.md](TRANSFER_STATUS.md).

This public repository deliberately excludes editorial correspondence and unpublished reviewer-response documents. No equipment actuation or operational authorization is provided. No third-party manual PDFs are distributed. E5–E8 (independent expert gold, real held-out QA, matched end-to-end LLM baselines and external evaluation) remain pending.
