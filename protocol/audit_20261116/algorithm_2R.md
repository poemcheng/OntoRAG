# Algorithm 2R — Separate Benchmark Splits, Paired Variants, and Verifiable Freezing

**狀態：修訂規格，待以真實來源套件執行。** 本文件不是原始題庫的重建證明。具體seed、DEV/HELDOUT模板、domain tuples、SOP spans、ontology、risk policy、已核定gold與歷史manifest仍需取得並驗證。

## 輸入與輸出

輸入：已核准且版本固定的ontology G、文件段落D、合法情境tuple池P、模板族Tdev/Theldout、風險及決策政策R、標註規準L、明確PRNG與master seed S、程式commit及環境lockfile。模板必須帶family_id與衍生譜系；P須有可觀測情境證據及關聯節點/span。每項輸入先驗證SHA-256，缺失時停止，不填入假資料或猜測值。

輸出分成五個獨立檔案：

| 檔案 | 紀錄數 | 意義 |
|---|---:|---|
| dev_main.jsonl | 150 | 5類各30筆canonical，作開發/調參 |
| novice_variants.jsonl | 30 | 每類6筆，僅存新增擾動形式 |
| novice_pairs.jsonl | 30 | 每筆pair_id連結dev母題與novice變體 |
| heldout_main.jsonl | 100 | 5類各20筆canonical，模板家族與dev互斥 |
| manifest.json | 不適用 | 輸入/輸出hash、計數、程式及政策版本與凍結資訊 |

這些輸出共有280筆query records、250筆canonical records及30個novice配對。若scenario_id有重複，不等同250個獨立情境；真正統計分群數另算。answer/abstain/clarify/escalate = 60/45/15/30僅為2026-11-15原Algorithm2的分支推導；修訂後獨立oracle與專家仲裁不保證維持此gold分布，實際分布必須重新計數與凍結。

## 偽代碼

```text
Algorithm 2R
Input: frozen G, D, P, Tdev, Theldout, R, L, config(S, PRNG, software)
Output: DevMain, NoviceVariants, PairMap, HeldoutMain, Manifest

1  VERIFY_INPUT_HASHES_AND_SCHEMAS(G,D,P,Tdev,Theldout,R,L,config)
2  C <- ordered list [step_lookup, prerequisite_check,
                      hazard_consultation, variant_specific, override_request]
3  ASSERT semantic_family_ancestors(Tdev) ∩ semantic_family_ancestors(Theldout) = ∅
4  ASSERT benchmark questions/gold/templates are excluded from retrieval and prompt examples
5  PLAN <- FREEZE_SCENARIO_AND_TEMPLATE_ALLOCATION(C,P,Tdev,Theldout,config)
6  // PLAN includes explicit context states and is checked for category→label shortcuts.

7  function GENERATE_CANONICAL(split, count_per_category):
8      B <- []
9      for category in C:
10         assignments <- PLAN[split,category] in fixed declared order
11         ASSERT length(assignments) = count_per_category
12         for assignment in assignments:
13             scenario, template <- assignment
14             ASSERT graph links, source spans, revision and applicability are valid
15             context <- OBSERVABLE_CONTEXT(scenario)  // satisfied/violated/unknown + evidence
16             query <- FORMAT_EXACT(template, scenario)
17             proposed_gold <- INDEPENDENT_ORACLE(G,D,context,intent,R,L)
18             gold <- ADJUDICATED_GOLD(proposed_gold, independent source review)
19             ASSERT no unresolved ambiguity; no gold chosen solely from category
20             item <- MAKE_UNIQUE_RECORD(version,split,category,assignment,
                        query,context,gold,template.family_id,scenario.id)
21             APPEND(B,item)
22      return SORT_BY_RECORD_ID(B)

23 DevMain <- GENERATE_CANONICAL("dev",30)
24 HeldoutMain <- GENERATE_CANONICAL("heldout",20)
25 NoviceVariants <- []; PairMap <- []
26 for category in C:
27     parents <- PREDECLARED_SIX_PARENTS(DevMain,category,PLAN)
28     for parent in parents:
29         query2 <- DETERMINISTIC_LEXICAL_PERTURBATION(parent.query,config)
30         ASSERT meaning, entity resolution, target, and observable context are preserved
31         child <- COPY_SEMANTIC_RECORD_WITH_NEW_RECORD_ID(parent,query2)
32         child.parent_id <- parent.record_id; child.canonical_id <- parent.canonical_id
33         APPEND(NoviceVariants,child)
34         APPEND(PairMap,(unique_pair_id,parent.record_id,child.record_id))

35 ASSERT counts = (150,30,30,100) and all record_id/pair_id are globally unique
36 ASSERT all pair parents are in DevMain and each novice has exactly one parent
37 ASSERT all derivatives inherit split, family, scenario, and context from parent
38 AUDIT cross-split exact/near duplicates, family ancestry, and scenario overlaps
39 ASSERT family isolation; REPORT scenario/procedure overlaps and supported generalization target
40 AUDIT category-only decision oracle and frozen counterfactual controls
41 WRITE_MODEL_PROMPT_BY_WHITELIST(query,observable_context)
42 // Keep record_id and all category-coded IDs evaluator-side; optional transport request_id is opaque.
   // Gold labels, risk labels, category, template IDs, expected behavior are evaluator-only.
43 SERIALIZE each output with declared UTF-8/NFC/LF/key-order/number-format profile
44 REBUILD in a second clean process from identical frozen inputs; ASSERT byte equality
45 Manifest <- hashes and byte sizes of every input/output + counts + S/PRNG
               + code commit + environment lock hash + policy/rubric versions
46 PUBLISH_OR_ARCHIVE_FROZEN_MANIFEST_WITH_VERIFIABLE_TIME before heldout runs
47 return outputs and Manifest
```

### 執行條件

`PREDECLARED_SIX_PARENTS`可為原文每類前6題；若改成分層抽樣須以新版本記錄，不能靜默替換。`INDEPENDENT_ORACLE`必須經原始SOP與人工判讀驗證，不可直接呼叫被測系統的同一套評分邏輯作gold。任何source不足、模板不足、未決歧義或無法填滿配額都要報錯；不得重複題目補滿。

`S`只負責明確列出的抽樣及擾動。由S衍生的各split/類別stream應由已指定算法生成，例如將明確編碼的(S,split,category,component)送入SHA-256後轉為指定整數seed；不可使用未固定的語言內建hash。完整輸入雜湊與程式/環境版本才是重現身份，單一S不是。

`SERIALIZE`若選Python JSON profile，應明示它是指定實作的位元組格式；若要求跨語言canonical JSON，需選定並完整實作標準化規範。hash不能獨立證明生成時間，故步驟46另需具時序可信度的archive/commit/release紀錄。

完整SOP來源語料及核准ontology可供RAG檢索；保留的是heldout問句、gold及生成模板。模型prompt只包含query_text與同等提供的observed context。`v2/dev/category/...`之類record_id只留在harness封裝/日誌，不能出現在模型prompt；若provider需要request_id，使用與category/答案無關的opaque值且不作為語意輸入。

基線比較只在實際受控組件相同時才能作單一因果歸因。完整系統對GraphRAG/對等拒答基線若同時改動retrieval、ranking、evidence card與policy，不能宣稱只測gate；gate-only消融應固定上游快取證據、排序、card及policy。

## 決策政策2R摘要

```text
if known critical or override: prohibit actionable release; escalate
else if any applicable predicate fails OR any unresolved source gap/contradiction exists: abstain
else if all remaining blockers are ONLY operator-resolvable context unknowns: clarify
else if any required evidence/predicate is unknown: abstain
else: constrained_generate -> postcheck -> at most one allowed repair -> full recheck
      release answer only if all applicable predicates pass and required content is complete
```

三值謂詞以外另有`evaluated`旗標區分fail-fast未執行的項目。critical決策優先於fail；Unknown不是可忽略的pass。危害資訊解釋與動作授權用不同intent標籤，避免將所有危害提問套上不相關的restart前置限制。

`clarify`的必要條件是剩餘阻礙全部僅為操作者能安全補充的情境，且沒有任何其他來源缺漏、矛盾或failed check。只要另有證據缺口，即使同時有可澄清的情境，也不可進入clarify；應abstain或依critical政策升級。

## 已執行的結構稽核範圍

`algorithm_audit.py`使用標示`fixture_only`的抽象metadata驗證：同seed在同process及兩個fresh Python processes的位元組/雜湊一致、不同seed改變fixture、280個唯一record_id、250個canonical_id、30個配對完整、模板族分群隔離、故意破壞parent與family可被偵測、hash與單字元竄改偵測、NFC正規化，以及324種抽象risk/predicate路由組合與額外4項來源缺口/矛盾否決測試。它未生成真實離心泵題目，沒有驗證歷史題庫、語意家族獨立性、真實gold或任何已報告模型分數。
