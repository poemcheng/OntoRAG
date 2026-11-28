# OntoRAG-SOP research release | 可稽核工業 SOP 問答研究

## Evidence boundary

The 2026-11-27 E1–E4 package contains actually executed offline exploratory experiments and finite-state software-contract checks. It is not a completed LLM/GraphRAG benchmark, independent expert gold annotation, or operational safety certification. The 150-item draft is not established to be identical to the historical benchmark. Do not reuse legacy 0.86/0.04 as reproduced results. Do not use this research prototype for equipment actuation or operational authorization.

## Folder map

- `pilot/`: complete original E1–E4 experiment archive, inputs, raw outputs, scripts, figures, manifests and analysis.
- `benchmark/generation_demo_20261116/`: original scoped Algorithm 2R demo, test suite, fixtures, outputs and diagrams. Draft only; no LLM or expert gold.
- `benchmark/questions_150_20261118/`: 150 original draft question records and model inputs; source links in two documentation files redacted in public derivatives.
- `figures/`: revised paper architecture and gate illustrations, PNG/SVG/PDF and source.
- `methods/`: earlier methods-design source, figures and public derivative text; not newly run model experiments.
- `protocol/`: algorithm audit, fixture outputs and schema templates; historical raw manuscript evidence and source-dependent private audit scripts excluded.
- `references/`: source metadata and literature synthesis; no manufacturer manual PDFs.

## Run the pilot

```bash
cd pilot
python -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run_pilot.py
python audit_router.py
python make_figures.py
```

Python 3.13.5 was used in the new pilot. Read `pilot/README.md` for precise experimental settings and caveats. The original generator has its separate runtime requirements in `benchmark/generation_demo_20261116/code/README.md`.

## Key outcomes

| Experiment | Result | Scope |
|---|---|---|
| E1 | SVM 147/150 proposed decisions (98%) | Dataset shortcut, not full QA accuracy |
| E2 | BM25 12/15 Hit@1; TF-IDF/RRF 13/15; Hit@3 14/15 | Lexical retrieval smoke test |
| E3 | Dual and post-only 156/156; 143 to 65 simulated branches | Fault-injection routing, no measured inference latency |
| E4 | 65 to 0 contract mismatches out of 20,736 | Finite-state software test |

E5–E8 independent gold, held-out and matched LLM QA, semantic predicate validation and external field testing remain pending.

## Public-release restrictions

No original editorial emails, reviewer-response documents, personal contact details, private manuscript files or restricted third-party PDFs are included. Public derivatives have private source URLs removed; original manifests containing hashes of the withheld or renamed files document source provenance only, not a verification claim for modified public derivatives. See `PUBLIC_RELEASE_MANIFEST.json`.
