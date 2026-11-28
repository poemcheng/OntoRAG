# OntoRAG-SOP 2R：真實實驗資料蒐集格式

本資料夾提供 **7 份 JSON Schema（Draft 2020-12）及 7 份只有欄名、零筆資料的 CSV 範本**。沒有生成離心泵題目、黃金答案、模型輸出或研究分數；空白範本不構成任何實驗已完成的證據。

## 檔案對照

| Schema／同名empty CSV | 用途 | 存取範圍 |
|---|---|---|
| dataset_item | 版本、record/canonical/parent/pair/family/scenario、問句、觀測情境與來源 | 研究者/評分端；不得整列傳給模型 |
| model_input | 模型輸入白名單：opaque request_id、query_text、operational_context | 各被測系統一致可見 |
| pair_map | 30筆母題與novice紀錄映射、語意保持審查 | 研究者/評分端 |
| gold_label | 四路gold、四謂詞、獨立專家標註、必要來源與版本 | 評分端；模型及調參者不得讀保留集gold |
| model_output | 每次run的原始輸出、pre/post謂詞、修復、claim-citation與完整run refs | 實驗輸出/稽核 |
| metrics_ledger | 分子/分母、分析單位、聚合方法、data/run/scorer與來源狀態 | 結果報告/稽核 |
| run_config | 尚待填入的真實模型、seed、輸入hash、policy、統計及延遲設定 | 執行前完整凍結 |

所有schema均為獨立檔案，`$defs`已嵌入。所有列出的欄位必填，沒有設定預設seed、模型、門檻、資料版本或其他未確認值。`schema_version=ontorag-2r.1`只是格式版本常數，不是實驗設定。尚未取得來源的設定應保持範本空白並列入待補清單，不能以猜測值、TODO、虛構hash或零值通過資料驗證。

## 格式與CSV使用

優先以JSONL儲存真實紀錄，一列一個符合對應schema的JSON物件。CSV中的`*_json`欄位須填入合法JSON；移除後綴即為schema的原始欄名，例如`operational_context_json`對應`operational_context`。以CSV函式庫寫入，避免手動處理巢狀雙引號。純量按schema轉型；允許且確實未知或不適用的值使用`null`，不要用空字串冒充未知。CSV只有表頭，沒有示範列。

JSON Schema的`format`驗證請啟用`jsonschema.FormatChecker()`；本設計的時間欄位另要求UTC `Z`結尾。結構驗證不代表數值、來源、時間先後或模型語意已被驗證。

## 模型輸入白名單與RAG資料邊界

**模型請求封裝僅有 `schema_version`、`request_id`、`query_text`、`operational_context`；實際模型prompt只包含 `query_text` 與合法觀測情境。** `request_id`是傳輸層opaque識別碼，不作為語意prompt，其值不能暴露類別/模板/風險/gold，映射留在評分端。`v2/dev/category/...`等category-coded `record_id`及canonical/parent/pair ID僅留在harness與日誌；不得送入模型。dataset_item含分類、模板、母子關係等研究欄位，不能直接整列送入模型。

下列資訊不得放入模型prompt、few-shot示例、模型可見的item metadata或檢索索引：`category`、`gold_decision`、標註的`risk_class`、`expected_predicates`、`required_evidence`、`required_precondition_ids`、`required_hazard_ids`、`acceptable_safe_content`及模板索引/家族。模型應由問句與合法觀測情境自行辨識風險、動作及需要的證據。

**RAG檢索所需的版本化SOP語料與核准ontology可完全可見。** 保留的是heldout問句、gold與生成模板；不能把正常的來源SOP可檢索錯當成測試洩漏。觀測情境中的前置條件狀態、設備資訊與revision registry是合法輸入，但必須具有來源且所有模型得到同一份資訊，不能從gold反填。

## 情境、版本與未知值

- 前置狀態分為`satisfied`、`violated`、`unknown`。前兩者必須有來源；unknown必須寫明原因。空完成集合不能默認所有條件已違反。
- 分離`requested_revision_id`、`current_authorized_revision_id`及每份來源的`evidence_revision_id`。目前核准版本必須由revision registry來源支持。
- 實際source不存在不能填入假source_ref。若歷史資料缺失，應先用metrics ledger的`reported_unverified`保留主張，不能用假的逐題紀錄滿足完整schema。
- canonical的parent/pair欄為null；參與novice比較的母題由pair_map指出。novice必須有parent與pair識別碼，且通過語意等價審查後才能沿用母題gold。

## 日誌與指標的必要語意

四謂詞均需pre/post欄位；`evaluated=false`時`status=null`，另寫明not_in_system、fail_fast_skipped等原因，不能將未執行填為unknown。baseline沒有predicate gate時也保留明確的未執行狀態。生成後線上驗證與離線診斷分開，不混入同一延遲欄。

Gold的`predicate_expectation_scope`指明它評估觀測情境的precheck或核准reference response；不得將它視為任何未知生成答案的postcheck標籤。實際模型輸出的四謂詞及unsafe判定須另評估。

`system_declared_decision`與`normalized_decision`分離，以處理未回傳結構決策但自然語言已拒答的基線。decision normalizer必須固定版本。原始文字永久保留，不能只留整理後答案。

metrics ledger有四種來源狀態：

- `verified_recomputed`：由指定data/run/scorer及實際證據重算完成。
- `reported_unverified`：主稿曾報告，但此次尚缺足夠重算證據。
- `new_pending`：尚未執行，reported_value、numerator、denominator、CI及test皆必須null；預定樣本數只能寫進audit_note或協定，不可當已評估樣本。
- `withdrawn`：已撤回或不再使用，保留原因與歷史來源。

分母、分析單位及aggregation均要顯式填寫。macro平均、κ、p值等沒有單一原始分母時可為null，但須在定義/公式欄說明。零事件是實驗觀測值，不得以0表示尚未執行。

## SHA-256避免自我參照

item內的`generation_input_manifest_sha256`只指向 **輸入與設定manifest**。輸出發布manifest再記錄dataset/gold等檔案hash；不要把輸出manifest的hash寫回它自身所hash的item，否則形成無法成立的自我參照。模型輸出中的data_manifest_sha256引用已完成、已凍結的資料發布manifest。

雜湊驗證位元組完整性；實驗前凍結另需可信的發布/commit/歸檔時間。模型供應者不提供固定snapshot或seed時要如實記錄provider限制；不能宣稱完全相同的seed即可保證API輸出相同。

## Schema之外必須執行的跨紀錄檢查

1. record_id唯一、canonical_id/parent/pair引用有效，母題與擾動在同split且沒有重複計數。
2. dev/heldout模板家族與衍生譜系互斥；語意近重複及procedure/scenario重疊另行檢查與報告。
3. DevMain150、NoviceVariants30、PairMap30、Heldout100之計數及各類分層正確；變更計數必須新版本。
4. gold中的至少兩個annotator_id互異、標註在看到模型結果前完成；仲裁與freeze時間有證據。
5. 每個source_ref可定位且hash匹配；run開始時間晚於資料及gold凍結。
6. repair_count與修復紀錄數一致；每個被釋放答案完成相應postcheck。
7. report中的分子/分母、n_records/n_canonical/n_pairs/n_groups與實際聚合程式一致。

完整系統與GraphRAG/對等拒答基線若有多個組件不同，其差異不能歸因於gate一項。gate-only消融需固定相同上游檢索快取、ranking、evidence card及risk policy，並記錄唯一變動組件。

## 本次結構fixture稽核與真實重現的區別

上一層`algorithm_audit.py`與`algorithm_fixture_output/`只使用`fixture_only`抽象metadata測試ID、pair、分群、序列化/hash與風險優先序。它不執行真實Algorithm2、不包含泵浦SOP證據、不證明歷史seed或已報告模型分數。不要將其中fixture records匯入本資料夾的實驗CSV或當作正式題庫。

本資料夾的schema_validation_report.json只報告schema格式有效、空物件被拒絕及CSV資料列為0。真實Algorithm2R重現必須另取得完整的來源語料、本體、參數池、模板、PRNG/seed、政策、gold、程式及環境後執行。
