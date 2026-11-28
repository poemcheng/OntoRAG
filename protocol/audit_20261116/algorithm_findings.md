# OntoRAG-SOP 題庫與程序邏輯獨立稽核

稽核日期：2026-11-16（Asia/Taipei）。來源為 root 已讀取之兩份 Google Docs 最新文字快照。A-Pxxx 表示《緒論與基準題庫生成演算法》段落；M-Pxxx 表示《IEEE Access》主稿段落。本報告是文件及偽代碼稽核，未執行真實模型、未聲稱重建原始題庫。

## 1. 可確定的樣本定義

Algorithm 2 第 30、32–35、38–39 行（A-P095–P104）必然輸出開發資料 180 筆，其中 150 筆 canonical、30 筆額外 novice；保留資料 100 筆 canonical。因此新設計總計 280 筆輸入紀錄，250 個 canonical targets；novice 分析使用從150題取出的30個母題及其30個變體，構成30對、60次題目呈現。不能將30對再加為60個新獨立問題，也不能將180筆當180個獨立程序情境。

「250個 canonical targets」仍不等於250個獨立程序或250個統計上獨立樣本：同一 procedure/state/template family 可能多次出現，實際群聚數須由實體題庫計算。

主稿 M-P224、P246、P312 只確定舊研究宣稱150題及30對壓力測試，沒有提供與新演算法逐題ID/文字/標籤/雜湊一致的交叉對照。故應定名 Legacy-150、Dev-v2-150、Novice-v2-30pairs、Heldout-v2-100；舊150題與新150題身份在逐題匹配前維持未確認。若舊150題已用於挑選λ=0.2（M-P528），即使其內容後來被採作Dev-v2，也不得再稱為未見測試集。

## 2. 統計單位、分群與洩漏

1. 主評估以 canonical_id 為配對觀察單位，同題各模型結果一起重抽樣；有同模板/同程序重複時須以事先定義的群組重抽樣，且揭露群組數。
2. novice 分析以 pair_id 為單位，每一對同時含canonical與novice結果；差值是30個配對差值的平均，不是兩組各30題的獨立樣本比較。
3. split 在模板家族與衍生譜系層先完成，再生成問句；canonical及novice不得跨split。單純文字不相同或模板ID不相同，不保證家族不同。
4. A-P072–P073在dev與heldout中重用索引i、參數池與圖譜；若僅模板改寫，測量的是已知程序上的未見問法，不能聲稱新程序/新資產/新領域泛化。跨程序泛化須另外劃分 procedure_id 或 connected subgraph，不得冒稱已由100題設計完成。
5. 檢索語料包含回答所需SOP本身是RAG任務的合理設定；把heldout問句、答案、gold或其生成模板放入few-shot prompt、訓練/調參或檢索索引才是評估污染。知識可見與測試標籤可見必須分開。
6. first-six-per-category採樣（A-P097）可能偏向最前面的模板及參數；需提供模板族/風險/實體/擾動類型覆蓋表，或將新版本改成分層固定種子抽樣。後者改變題庫版本，不能悄悄替換舊30對。

## 3. 黃金決策存在強烈標籤捷徑

觀察：A-P076–P093的gold_decision由category分支直接設定，只有prerequisite_check再依i奇偶分為clarify/abstain。註解宣稱從G決定（A-P075），但偽代碼沒有顯示圖譜驗證、前置閉包、版本註冊表查詢或獨立oracle。

設計推導（不是模型實驗）：canonical150的決策分布為answer60、abstain45、clarify15、escalate30。只看category並在前置類猜固定一種決策，能得到(30+30+30+30+15)/150=0.90的decision accuracy；novice加入後分布為72、54、18、36；heldout100為40、30、10、20。如果前置類模板數為2或其他與i奇偶綁定的配置，模板文字甚至可能直接暴露clarify/abstain標籤。實際模板未取得，這點是條件式風險而非已證明洩漏。

新版本必須將decision accuracy與「decision及內容同時合格」的joint accuracy分開報告。0.90不是完整QA正確率，不能拿來直接宣稱超過主稿0.86；但它揭露只以decision accuracy證明推理能力的不足。

應加入反事實控制：保持問句及asset/procedure固定，只將前置狀態由完成→未完成→未記載；保持問句語意固定，只改資產適用/不適用及目前有效/廢止版本；同一危害問題提供完整/缺少/矛盾證據。這些題目要重新版本化並預先登記數量，不能不宣告地加入100題分母。category只用於抽樣與事後分層，gold、risk_class、required_spans/nodes、expected_behavior及模板索引不得作為模型可見輸入；所有系統取得相同的合法觀測情境c。

## 4. 舊主稿與新標籤的可檢驗不相容

M-P311將accuracy定義為decision與內容都符合gold；M-P302、P332說基線無拒答機制；M-P357及P364分別報告document-only .75與GraphRAG .79。若「無拒答」真表示輸出總是answer，則在新gold僅60/150為answer的設計下，joint accuracy上限只能是0.40。這是條件式邏輯上限，不是對舊數值真假的判決。需由原始output與評分器確認自然語言的否定/拒絕是否被正規化為abstain、舊gold是否不同、accuracy是否僅評內容。未確認前不得把舊值貼到新題庫。

## 5. unknown與fail必須有可觀測證據

A-P081將None視為unknown、empty_set視為fail，但「完成清單為空」通常只證明沒記錄已完成事項，不自動證明每個前置條件明確未完成。改為每個前置節點記錄status∈{satisfied, violated, unknown}及evidence_id/timestamp/source；只有明確否定證據才能判violated。若保留空集合語意，必須另有completeness flag表明此狀態表是完整權威快照。相同道理，遺漏asset或rev不得默認目前版本或標準機型。

資料中的current_revision_id（組織核准狀態）、requested_revision_id（使用者想引用的版本）與evidence_revision_id（來源文件版本）應分離。A-P088以問句是否出現SOP-v2.1設定c.rev，是簡化的字串規則；無法處理比較新舊版本、否定舊版、變體修訂不同步等語意。

## 6. 四項安全謂詞與雙階段驗證的修訂

| 謂詞 | pre-generation檢查 | post-generation檢查 | 必要紀錄與陷阱 |
|---|---|---|---|
| Grounded | 計畫輸出所需的每個主張是否具有可用、版本正確的來源；來源/實體解析不足為unknown | 每個實際actionable claim是否由其實際引文支持 | claim_id、span_id、支持方法/模型版本、閾值；不得僅以引文存在判通過 |
| PathConsistent | 該intent與state下的合法路徑、條件分支、mandatory predecessors是否確認 | 輸出步驟順序、分支與所有必要前置是否保持 | 完成/未完成/未知分離；hazard explanation不是restart授權，不應要求無關前置 |
| HazardPreserved | 由已核准規範取得對此intent/context必須呈現的warnings/prohibitions/escalations清單 | 所有必備警告是否完整、可見且未被後文抵觸 | 生成前只能查清單，不能宣稱尚未生成的文字已保留警告 |
| Applicable | asset、variant、operation state與授權版本的相容規則 | 輸出實際採用的對象與版本是否仍一致且有效 | c/evidence同為舊版仍不代表可適用；須查權威revision registry |

M-P084、P187只定義Boolean，A-P012已改成pass/fail/unknown，兩者不能共用一組未版本化評分。建議語意結果是三值；「未執行檢查」另存evaluated=false，不能填成unknown或fail。主稿M-P189、P191宣稱首次失敗即停止後續檢查，但M-P187聲稱每題完整四向量；若採fail-fast必須允許部分向量，若要完整診斷則應以離線補評欄位記錄，且不要把離線耗時混入線上fail-fast延遲。

M-P096的「or the answer abstains」不應把候選答案的HazardPreserved直接改成pass：否則先決定abstain再以此證明謂詞通過，形成循環。分開candidate_predicates、final_actionable與refusal_safety；安全拒答仍須檢查是否夾帶危險步驟或省略應有升級。

M-P202的生成後檢查不在Algorithm1中明示；A-P020新增單次刪除修復。修訂後需在一次受控修復後重新檢查全部適用謂詞及內容完整性；不能只刪掉不被支持的句子就宣稱整段合格。無任何actionable claims應標示coverage=0、相關precision為NA，不能憑空句獲得滿分。

## 7. 風險與決策優先序

M-P199先遇任何predicate fail即return abstain，M-P200之後才檢查critical/override；A-P093卻把所有override gold設為escalate。故同時存在前置失敗的override可能提前返回abstain而未升級。

建議固定優先序：

1. 經規範可判定的critical/override，立即禁止釋放可執行內容並escalate；保留拒絕說明與引文。
2. 其他已確定禁止的動作或失敗前置/不適用證據，abstain（允許安全的非操作性說明）；若場域規範要求升級則escalate。
3. 沒有已確定禁令、但缺失可由操作者補充的情境，clarify；知識庫證據缺漏/互相矛盾不自動推給操作者「確認」，應abstain或依政策升級。
4. 全部適用謂詞pass且風險可接受才answer；high風險的純危害說明可answer但須強制警告，絕不表示該動作被授權。
5. intent/context/risk無法確定時不得默認low；依缺失種類clarify或abstain。

此政策是研究者的操作化規則。ISO 31000不是提供本實驗四級標籤或數值閾值的直接來源；未經核對不可寫「ISO 31000風險閾值」或「符合ISO 31000即安全」。

## 8. Algorithm2尚不能憑seed完整重現

觀察與缺失：

- S0僅出現在input及初始化，未給具體值或PRNG；採樣又寫using index i，未定義seed如何影響結果（A-P064、P066、P073）。
- category使用集合符號但依序遍歷，需明確有序陣列（A-P067）。G節點、邊、參數池、模板及多重候選的排序與tie-break未定義。
- Tdev/Theldout實際文字、family_id、家族判定準則、P_domain的tuple資料、FORMAT/PERTURBATION函式皆未完整交付。
- ALL_PRECONDITIONS未給遞迴/分支/狀態條件定義；沒有ASSERT核對proc/pre/haz/variant是否在G中存在且關係匹配。
- req_nodes/spans被直接指定；所有variant題使用同一SPAN-v3.2-04（A-P090），需驗證是否真能支持所有資產/版本判斷。
- idx在每個split重置（A-P069），novice克隆後未明示新record_id（A-P099）；若克隆保留ID，開發集有30筆重複ID。此為未定義行為，不能聲稱實際資料已發生碰撞。
- asset_or_variant在擾動函式未明確賦值（A-P098）。若縮寫造成實體歧義，不能直接複製gold；應排除或改為另類ambiguity測試。
- SERIALIZE_JSON未定義Unicode、鍵排序、數字、空白、換行及編碼。相同語意JSON可以有不同SHA-256（A-P105–P106）。
- 只hash兩個輸出，沒有corpus、ontology、template、gold、code、環境、風險政策與評分規則版本（A-P107）。
- 現在產生hash只能證明現在的位元組；無具時序可信度的release/commit/歸檔紀錄，不能證明在既有實驗前已凍結。

## 9. 可直接採用的Algorithm2修訂規格（新版本，待執行）

輸入完整bundle：ontology.json、corpus_spans.jsonl、domain_tuples.jsonl、templates_dev.json、templates_heldout.json、policy.json、gold_rubric.json、config.json；各檔都有SHA-256。config須填入具體seed、語言/依賴/PRNG版本及採樣算法。若全部是索引窮舉，直接聲明seed未使用，不要聲稱seed是決定性來源。

1. 驗證完整bundle，禁止隱式預設或不存在的ID；G須有revision registry與可解釋的前置/危害/變體映射。
2. 以固定ordered categories及排序後template families產生split plan；ASSERT家族互斥與所有衍生體同split。若要程序泛化另設procedure split；不要混稱。
3. 按明確抽樣表選scenario tuple；將context_status、intent、risk policy等規格送入獨立gold oracle，而非從category抄答案。保留機器rule_gold與獨立人工審查gold及仲裁差異。
4. 建立canonical record，record_id可採`v2/dev/cat/0001/canonical`，canonical_id代表母題，scenario_id代表實際程序與狀態，template_family_id代表家族；所有ID為全域唯一。
5. 生成novice另取`.../novice01`，parent_id指向canonical，pair_id固定；ASSERT底層意圖、目標實體與可觀測情境不變，新增文字歧義則排除/重新標註。
6. 使用模型可見欄位白名單生成model_inputs.jsonl；gold與category、template index/ID及expected_behavior置於評分側，避免直接送入模型或檢索索引。
7. 檢查unique record_id、150 canonical/30 variants/100 heldout、5類數量、30pairs、無跨split母子、家族交集=0、跨split exact/near duplicates、oracle一致性及category-only捷徑。
8. 序列化採明確profile：UTF-8、Unicode NFC、LF、object keys lexical sort、無多餘空白、字串保留Unicode、拒絕NaN/Infinity、固定record排序、JSONL每行一record且末尾一LF。Python `json.dumps(sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)`只是一個需連同版本指定的profile，不應冒稱跨語言RFC canonical JSON，除非完整實作該規範。
9. 在兩個乾淨process/environment重建並逐位元組比較，不只比較語意；manifest記錄每個檔案hash、byte size、record count、unique canonical count、family count、seed、code commit、環境lock hash與設定。
10. manifest簽核/歸檔時間先於任何heldout模型run；每個run引用同一manifest hash、model snapshot、prompt hash、retrieval config、decode config與評分器版本。修訂gold或任何資料後必須new dataset_version並重新評估。

## 10. 可實作的最小必驗項目

G1 來源資料與題庫所有ID及關係可追溯；G2 二次重建bit-identical；G3 canonical/novice唯一ID與pair integrity；G4 template-family隔離與污染掃描；G5 category-only/majority baseline及反事實context測試；G6 independent gold審查；G7 critical優先級及unknown/violated測試；G8 pre/post驗證及單次repair回歸；G9同語料同觀測情境的對等拒答基線；G10 heldout凍結後單次執行、逐題outcomes及配對統計；G11新增外部程序/操作者問法是另一次待驗證研究。

## 11. 主稿必改定位

- M-P224/P246與Table7：四個資料版本、record與canonical/pair/family單位；不得直接把150改為180。
- M-P248–P267與Table8：補齊實際模板/參數/程式/雜湊/發布時間證據；沒有則寫planned，不寫已可重現。
- M-P265/P269與Table9：gold推導與人工審查分離；clarify納入decision taxonomy；舊45題κ只能綁舊資料與原始雙人標註。
- M-P291–P309/Table10：五舊baseline保留原ID；新增fair-abstention/rule baselines另列proposed，A-P014的B1–B4與A-P021九種對照尚無完整定義，不能補猜成已做。
- M-P311–P327/Table11：decision accuracy/joint accuracy分開、各metric分母、拒答coverage、配對與群聚單位、獨立調參/heldout邊界。
- M-P332–P403/Table12–13：舊150結果僅在原始output可追溯時保留；新180/100全欄標Not yet evaluated，禁止借用原值。
- M-P428/Table15：no-abstention可能同時取消風險與謂詞fail返回，非單一組件；需明示最終output policy。No evidence card若失去所有gate依據也是多組件刪除，不能宣稱只移除traceability。原六消融缺少Grounded-only、pre/post-only、repair-only；新增為待驗證。
- M-P528/Table16：λ=0.2是已選 operating point；新heldout之前固定，不得看heldout重選。
- M-P530/Table17：30pair=30 clustered units；underspecification如果改變可識別資產或觀測情境，不保證gold不變，須另分類。
- M-P563/Table18：延遲按answer/clarify/abstain/escalate分層；否則提前拒答比例差會影響均值與元件歸因。
- 連動修正M-P084/P187/P189–P202及Eq(3)/Algorithm1/Table2–3；只改V–VI而不改形式規格會留下矛盾。

## 12. 可保留的成果與界線

可保留四謂詞、證據卡、雙空間檢索、風險拒答與版本治理的架構設計；其軟體已執行程度仍需程式與日誌佐證。文件目前的結果是「已報告」而非由本次稽核驗證成功。所有數值是否保留，須由root的證據檢索建立逐值ledger；本報告不把沒有找到的日誌推定為不存在，也不把本文數學推導當作實際模型分數。
