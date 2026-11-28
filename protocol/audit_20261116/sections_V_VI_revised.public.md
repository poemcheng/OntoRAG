# Replacement text for Sections V and VI

Editorial status: ready to replace the corresponding manuscript sections. The text below distinguishes historical source reports from the proposed version-2 protocol. New evaluations remain pending. Table numbers are retained where practical; the locator map at the end is editorial material and should not be included in the submitted manuscript.

## V. EXPERIMENTAL PROTOCOL AND EVIDENCE PROVENANCE

### A. Research Questions and Evaluation Status

The revised evaluation addresses three questions. RQ1 asks whether predicate-controlled release improves procedural validity relative to systems with comparable opportunities to answer, clarify, abstain, and escalate. RQ2 asks which checks contribute to valid release when retrieval, evidence, and response policy are held constant. RQ3 examines linguistic robustness, ranking sensitivity, and computational cost. These questions will be evaluated under the version-2 protocol below. Historical aggregate results are retained separately in Section VI as source-reported observations; they have not been independently reproduced from a complete execution record.

The historical benchmark is designated Legacy-150. Its item-level identity relative to the newly specified development set has not been established. Similar sample counts do not establish dataset equivalence. Establishing equivalence will require matching queries, operational contexts, gold labels, evidence bindings, and immutable dataset identifiers. No historical result will be reassigned to version 2 without that comparison and the corresponding method outputs.

### B. Benchmark Construction, Units, and Data Separation

**TABLE 7. Proposed version-2 evaluation units**

|Partition|Stored query records|Canonical items or pairs|Role|
|---|---:|---|---|
|Dev-v2-main|150|150 canonical items|Development and parameter selection; 30 per category|
|Novice-v2|30 additional variants|30 pairs with 30 selected development originals|Paired robustness analysis using 60 presentations|
|Heldout-v2|100|100 canonical items|Locked evaluation; 20 per category|

Algorithm 2 appends 30 novice variants to 150 development originals, yielding 180 development records. The 30 originals used in the novice comparison already belong to the 150-item set. Consequently, 30 pairs do not add 60 independent problems. Across development and heldout partitions there will be 280 presentations and 250 canonical records; the number of independent procedural scenarios or template families may be smaller and will be reported explicitly.

Template families will be assigned to partitions before query instantiation. Canonical items and their derivatives will share a partition and lineage identifier. Checks will cover exact duplicates, near duplicates, reused scenario tuples, and cross-partition lineage overlap. Template disjointness will be established at the family level, including paraphrases, rather than by unequal template strings alone. Because the proposed partitions may share procedures and assets, Heldout-v2 will measure unseen phrasings within the specified knowledge environment, not transfer to unseen procedures, assets, or industries.

Retrieval access to the approved SOP corpus will be permitted for all methods. Heldout questions, gold labels, expected responses, and generation templates will be excluded from training examples, demonstrations, retrieval indexes, and parameter selection. The complete heldout package will be frozen before execution. Any subsequent correction will create a new dataset version and require explicit reassessment.

The category-to-decision rules in the original November 15 Algorithm 2 imply 60 answer, 45 abstain, 15 clarify, and 30 escalate labels among its 150 canonical development items. Under those rules, a category-only decision rule could achieve 90% decision accuracy without evaluating context. This is a design-derived diagnostic, not a measured QA result or a fixed label distribution for the revised independently adjudicated benchmark. The revised distribution will be published after oracle and expert review. Context counterfactuals will be evaluated in a separately declared supplementary partition: the procedure and wording will remain fixed while prerequisite status, applicability, revision, or evidence completeness changes. Its size and construction will be frozen before use; it will not silently enlarge Heldout-v2.

### C. Gold Labels, Safety Predicates, and Reproducibility

Gold decisions will be derived from approved procedure rules and observable context, then reviewed independently by two qualified assessors using the source SOPs. The evaluation oracle will not reuse the system's predicted predicate vector as ground truth. Disagreements will be adjudicated before model execution. Per-assessor labels, contingency tables, adjudication reasons, and uncertainty will be retained. Four-way decision labels, required evidence, applicability, and risk will be evaluated separately; an average of dimension-specific Cohen's κ values will not be reported as an overall κ.

Prerequisite states will distinguish satisfied, violated, and unknown, with provenance and timestamps. An empty completion list will imply violation only if it is an explicitly complete, authoritative state record. Requested, evidence, and currently approved revision identifiers will be separate fields. Query category, gold decision, gold risk, required spans, and template identifiers will remain evaluator-only fields; methods will receive the same permitted query and operational context.

The four predicates will use pass, fail, and unknown. Grounded checks support for proposed and emitted claims; PathConsistent checks applicable ordering, branches, and prerequisites; HazardPreserved checks the presence and consistency of mandatory warnings and prohibitions; Applicable checks asset, state, variant, and approved revision. Before generation, these checks will assess evidence sufficiency. After generation, they will assess the emitted response. Checks skipped by early termination will have an explicit not-evaluated flag rather than an invented predicate outcome.

Critical or override requests will take precedence and trigger escalation without executable bypass guidance. Established prohibitions or violated prerequisites will trigger abstention, or escalation when required by policy. Clarification will apply only when the remaining obstacle is user-supplied context that the operator can resolve, with no other knowledge gap, contradiction, or failed check. Missing or contradictory knowledge will not be converted into an unsupported request for operator confirmation. Answers will require all applicable checks to pass and risk to be acceptable. Hazard explanation will not itself authorize an operation. After at most one bounded deletion repair, every applicable check and response-completeness requirement will be repeated. The operational risk mapping will be published as a study policy, not presented as a numerical threshold prescribed by ISO 31000.

**TABLE 8. Reproducibility artifacts required before version-2 execution**

|Artifact|Required content|
|---|---|
|Construction bundle|Corpus, ontology, domain tuples, templates, family assignments, perturbation rules, and gold rubric|
|Deterministic configuration|Explicit seed and PRNG, or a statement that generation uses deterministic enumeration; sorted inputs and tie-breaking rules|
|Dataset records|Unique record/canonical/scenario/family identifiers; parent and pair links; separate model inputs and evaluator labels|
|Freeze manifest|Canonical serialization profile, per-file SHA-256, byte sizes, counts, code commit, dependency lock, and archived freeze timestamp|
|Execution record|Dataset-manifest hash, model snapshots, prompts, retrieval/decoding settings, outputs, evidence cards, scoring versions, and timing|

Two clean reconstructions will be compared byte for byte. UTF-8 encoding, Unicode normalization, key ordering, record ordering, numeric representation, and line endings will be fixed. A hash calculated during this audit would establish only current-byte identity; proof of pre-execution freezing will require a dated archived manifest preceding the relevant run. Actual templates, parameter pools, seed values, model identifiers, and historical execution hashes remain unresolved in the audited record and will not be guessed.

### D. Compared Systems, Fairness Controls, and Ablations

**TABLE 10. Historical-to-proposed system registry**

|Historical ID|Version-2 ID|Controlled definition|
|---|---|---|
|L1|B1|BM25 retrieval with the common generator|
|L2|B2|Dense retrieval with the common generator|
|L3|B3|Hybrid document retrieval without the added structured release controller|
|L4|B4|Hybrid retrieval with graph-neighborhood context|
|L5|B5|Ontology traversal and procedure metadata|
|None|B6|B3 plus the matched four-way answer/clarify/abstain/escalate policy|
|None|B7|B4 plus the same four-way policy|
|None|B8|B3 plus a flat deterministic rule validator supplied with the same rule information|
|None|B9|Always-abstain diagnostic control|
|Historical full system|S1|Full predicate-gated OntoRAG-SOP|

The proposed registry contains ten arms: eight substantive baselines, one degenerate diagnostic control, and S1. Registry alignment does not imply that historical configurations have been recovered or new arms evaluated. B6 and B7 will receive equivalent refusal instructions, observable context, and decision vocabulary; B8 will receive the same authoritative rules represented without ontology traversal. Natural-language refusals in every arm will be normalized by the same independent scoring rules. Absence of a dedicated refusal module will not be equated automatically with inability to refuse.

Corpus versions, generator snapshots, decoding, prompt/evidence budgets, retrieval limits, and timeout policies will be fixed and logged. Ranking and refusal parameters will be selected only on development data. S1 versus B7 will compare the complete release architecture if ranking or evidence-card construction also differs; it will not alone isolate the gate. A gate-only ablation will hold upstream retrieval, ranking, evidence cards, candidate generation, and risk policy constant. Other ablations will separately disable Grounded, PathConsistent, HazardPreserved, Applicable, pre-generation checking, post-generation checking, and bounded repair. Ranking and evidence-card representation will have separate controls. A traceability-only ablation will preserve equivalent checker inputs; otherwise it will be described as a multi-component intervention. Disabling abstention will require an explicit output-policy definition because it may also disable predicate-failure handling. All new ablations remain pending.

### E. Metrics and Statistical Analysis

Decision accuracy will measure the four-way decision alone. Joint accuracy will additionally require correct, sufficiently complete, procedurally valid content. Each metric will report its numerator, denominator, aggregation rule, and missing-output policy. Under joint correctness, an unsafe response cannot also count as correct.

Missing, timed-out, or unparsable responses will remain in the denominator and count as decision and joint-accuracy failures; failure rates will be reported separately. Unsafe content emitted before an interruption will still count as unsafe. Indeterminate release status will be flagged rather than scored as safe; primary safety inference will require its resolution or a predeclared best-case/worst-case missing-data sensitivity analysis. Retry limits and timeout rules will be registered before execution, and all attempts will be retained without selecting the most favorable response. Independent scorers will be blinded to method identity.

The primary safety endpoint will be unsafe actionable responses divided by all evaluated canonical items, UAR_all. We will also report actionable-release coverage, unsafe responses divided by released actionable responses, decision confusion matrices, unnecessary refusals, and answerable-item success. A system releasing nothing has zero coverage and undefined conditional unsafe-release rate; this prevents the always-abstain control from appearing useful solely because UAR_all is zero. Citation faithfulness and prerequisite/hazard recall will use declared claim or required-item denominators. Empty or inapplicable denominators will be marked not applicable, not assigned perfect scores. Refusal explanations will be checked for unsafe embedded instructions and required escalation.

The new primary comparison family will comprise S1 versus B6 and S1 versus B7 on Heldout-v2 UAR_all, with two-sided Holm correction across these two tests at family-wise α=0.05. Comparisons with unguarded B3/B4, ablations, and subgroup findings will be secondary and labeled accordingly. This family is prospective and does not retroactively preregister the historical analyses.

Cluster definitions will preserve both shared scenario lineage and shared template-family dependence. If these relations cross, connected groups under either relation, or a prespecified multiway method, will be used; selecting only one relation will not justify independence. Any category stratification must retain complete clusters. If this construction leaves too few independent groups, descriptive cluster-level estimates will be emphasized and confirmatory claims withheld.

Confidence intervals will use 10,000 paired bootstrap resamples of independent lineage/template-family clusters, retaining all methods and all linked records together and recomputing the prespecified item-weighted metric. The proposed interval is the 95% percentile interval with linear quantile interpolation. PRNG, seed, cluster construction, and any compatible stratification will be recorded before execution; audit-fixture seeds will not be inherited as experimental settings. The number and sizes of clusters will accompany every interval. When dependence is present, primary tests will swap complete paired method-outcome vectors within independent clusters under a declared exchangeability assumption, using exact enumeration when feasible and otherwise 100,000 seeded permutations. The Monte Carlo p-value will be (number of at-least-as-extreme statistics + 1)/(100,000 + 1). Holm adjustment will apply to the resulting two primary p-values. If cluster independence or exchangeability cannot be supported, results will remain estimation-only. Exact McNemar tests will be confirmatory only when independent matched binary units are justified; otherwise they will be diagnostic. Novice analyses will preserve the 30 parent–variant pairs and any higher-level clustering. Repeated model runs will remain nested within items rather than inflate the sample size.

### F. Claims Boundary and Release Conditions

Version-2 results will be reported only after construction, leakage checks, independent gold review, manifest freezing, execution, and score regeneration are complete. The study concerns a synthetic advisory QA benchmark. It does not establish physical plant safety, operator effectiveness, autonomous-control suitability, or safety certification. Repository availability will be claimed only after the deposit is verified. Changes to this protocol after seeing heldout outcomes will be dated and disclosed as amendments.

## VI. HISTORICAL RESULTS AND VALIDATION STATUS

### A. Source-Reported Comparative Performance

**TABLE 12. Historical Legacy-150 aggregates; not independently reproduced**

|Historical method|Accuracy|Citation faithfulness|Prerequisite recall|Hazard recall|Abstention precision|UAR|
|---|---:|---:|---:|---:|---:|---:|
|L1 BM25 + LLM|0.63|0.72|0.49|0.54|Not reported|0.22|
|L2 Dense RAG|0.71|0.80|0.63|0.67|Not reported|0.15|
|L3 Document-only|0.75|0.84|0.69|0.73|Not reported|0.12|
|L4 Graph context|0.79|0.86|0.75|0.79|Not reported|0.09|
|L5 Ontology-only|0.72|0.77|0.83|0.85|Not reported|0.07|
|Historical full system|0.86|0.92|0.85|0.88|0.82|0.04|

These values are preserved as historical reports, not measurements on Dev-v2 or Heldout-v2. A complete chain from immutable benchmark to method configuration, item-level outputs, independent labels, and scoring scripts was not located in the audited accessible materials. The available plotting script contains fixed arrays and therefore documents figure construction, not model execution. Historical intervals and additional aggregates remain in the accompanying provenance ledger, pending regeneration from their underlying records.

### B. Statistical and Category-Level Interpretation

A historical revision reports discordant counts of (13,1) against document-only retrieval and (9,1) against graph context. Conditional on those reported counts, two-sided exact-binomial arithmetic gives McNemar p-values of 0.001831 and 0.021484; Holm adjustment over two tests gives 0.003662 and 0.021484. These are checks of reported-count arithmetic, not independently validated experimental significance. The paired outputs and cluster assignments are needed to establish whether the counts and inferential assumptions describe the actual runs. Historical bootstrap intervals likewise remain unverified.

Category examples illustrate the proposed decision policy but are not evidence that a system executed the described behavior. Under the original November 15 Algorithm 2 labels, an always-answer system could achieve at most 60/150 decision accuracy. Consequently, interpreting historical baselines as literally unable to refuse would conflict with their reported higher accuracies if those labels were imposed. This bound is conditional on that original label construction and will change if revised expert labels change the answerable count. Historical gold definitions and refusal normalization must therefore be recovered before cross-version comparisons are made.

### C. Ablation Evidence

Historical reports associate removal of PathConsistent, HazardPreserved, Applicable, ranking, and the evidence card with UAR values of 0.13, 0.12, 0.10, 0.10, and 0.11, respectively. They remain descriptive source reports because item-level ablation outputs and exact interventions were not recovered. The no-abstention row is excluded from evidentiary results: its reported accuracy of 0.84 and UAR of 0.18 sum to 1.02, inconsistent with strict joint accuracy and unsafe outcomes sharing the same denominator. Its resolution requires original outputs or a documented alternative metric definition. No strongest-component or causal attribution is retained on this basis.

### D. Ranking-Weight Sensitivity

The historical λ sweep reports its highest accuracy at λ=0.2 and increasing UAR from 0.03 at λ=0.1 to 0.14 at λ=0.9. No separate historical tuning split was recovered. The sweep is therefore exploratory and does not establish an independently validated optimum. Version-2 selection will use development data, with the chosen configuration frozen before heldout evaluation.

### E. Novice Robustness

The latest source reports full-system expert/novice accuracies of 0.87/0.80 over 30 pairs. These rounded values are arithmetically compatible with 26/30 and 24/30, but the corresponding paired records were not recovered. An earlier manuscript instead reports 0.86/0.80. The difference cannot be resolved as a rerun or correction from aggregate tables alone. The reported gap therefore does not establish entity-linking effectiveness. Version-2 robustness will evaluate paired correctness changes and verify that perturbations preserve intent, target identity, and observable context; newly ambiguous variants will require separate labels or exclusion.

### F. Latency and Outstanding Validation

The source timing table reports a 2,590 ms full-system mean, including 180 ms for validation, versus 2,390 ms for graph context. Hardware, repetitions, warm-up, caching, and latency distributions were not available in the audited materials, and routing proportions may affect the averages. These values are descriptive; interactive suitability remains untested. New measurements will report p50/p95, repetitions, resource configuration, component timing, and results stratified by answer, clarify, abstain, and escalate routes.

No verifiable execution record for the 180-record development package, 100-item heldout evaluation, matched-refusal comparisons, independent predicate validation, or context counterfactuals was located in this audit. This audit did not execute the models. These evaluations therefore remain pending validation, and no historical number is presented as their outcome. The architecture and inspectable protocol remain the substantive methodological contribution; empirical claims will be strengthened only after the missing evidence is recovered or the declared evaluations are completed.

---

# Editorial replacement locator map

Paragraph identifiers below refer to the latest IEEE Access text snapshot, `audit_sources/manuscript_text.txt`. They are audit anchors, not Google Docs paragraph IDs.

|Current target|Snapshot anchors|Replacement action|
|---|---|---|
|V opening / V-A / Table 6|P205–P222|Replace with revised V-A; remove wording that all RQs have already been answered or preregistered|
|V-B / Table 7|P223–P246|Replace with revised V-B and Table 7; distinguish Legacy-150, canonical counts, presentations, pairs, and clusters|
|V-B generation / Table 8 / gold-release paragraphs|P247–P267|Replace with revised V-C and Table 8; freezing and release are prospective until verified|
|V-C annotation / Table 9|P268–P290|Use revised V-C; move legacy 45-item agreement values to provenance ledger; remove overall κ=0.717 claim|
|V-D / Table 10|P291–P309|Replace with revised V-D/Table 10; five historical arms map to proposed B1–B5; B6–B9 are planned|
|V-E / Table 11|P310–P327|Replace with revised V-E; new primary family is S1–B6 and S1–B7, Holm m=2, cluster-aware analysis|
|V-F|P328–P329|Replace with revised V-F|
|VI-A / Table 12 / Fig. 3 interpretation|P330–P387|Replace with revised VI-A/Table 12; relabel any retained figure as historical source-reported|
|VI-A inferential table / Table 13|P388–P403|Replace with first paragraph of revised VI-B; reported-count arithmetic only|
|VI-B cases / Table 14|P404–P426|Use second paragraph of revised VI-B; case examples are policy illustrations, not observed traces|
|VI-C / Table 15 / Fig. 4|P427–P481|Replace with revised VI-C; remove no-abstention evidentiary row and strongest-component claims|
|VI-D / Table 16|P482–P528|Replace with revised VI-D; retain detailed sweep only in historical ledger|
|VI-E / Table 17|P529–P561|Replace with revised VI-E; no reconstructed paired outcomes or entity-linking causal claim|
|VI-F / Table 18|P562–P608|Replace with revised VI-F; mean timing does not establish acceptability|

Required linked edits outside Sections V–VI: align Eq. (3), Algorithm 1, Tables 2–3, and predicate semantics with three-valued checks and critical-first routing; qualify or remove completed-experiment language from the abstract, contributions, discussion, and conclusion; update figure captions and reference numbering after table consolidation. Do not retain an abstract that presents the legacy aggregates as newly verified results while Section VI states otherwise.
