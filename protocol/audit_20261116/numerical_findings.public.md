# OntoRAG-SOP 數值與統計協定核對

稽核日期：2026-11-16（Asia/Taipei）。本檔為完整數值稽核附件。所有重新計算均為算術／統計方法核對，不是模型重新執行，也沒有重建或聲稱取得原始逐題預測。

## 1. 核對依據及證據層級

- 最新 IEEE Access 主稿：[來源](https://example.invalid/private-source-withheld)，本地快照 `audit_sources/manuscript_text.txt`，以下 `M:Pxxx` 為其段落編號。
- 11 月 15 日新增 Algorithm 2：[來源](https://example.invalid/private-source-withheld)，以下 `A:Pxxx`。
- 7 月 4 日歷史統計稿：[來源](https://example.invalid/private-source-withheld)，快照 `audit_sources/historical_statistics_20260704.txt`，以下 `H:Pxxx`。
- EAAI 歷史稿：[RESS來源封裝](https://example.invalid/private-source-withheld)內prior_work/OntoRAG_previous_package.zip中的Anonymous Manuscript，快照 `audit_sources/evidence_eaai_manuscript.txt`，以下依章節／表號。
- 找到的圖表 Python 程式：Library ID `libfile_5511d41b2ac0819187eaadfcecf05bec`，快照 `audit_sources/library_libfile_5511d41b2ac0819187eaadfcecf05bec.txt`。比較結果、消融、λ 敏感度、CI 與新手準確率皆寫為 literal arrays；程式沒有載入題庫、逐題輸出或原始評分檔。它可證明圖表採用了哪些值，不能證明那些值由實驗計算而來。

`numerical_ledger.csv` 已逐欄列出 **191 項主稿數值／設定／演算法設計計數**，附來源段落、宣稱樣本數、可行整數分子、資料版號與設定缺口、歷史來源，以及證據狀態。原稿中同一數值於摘要／討論／結論重複出現者，主要以原始結果表登錄，並在本檔列出連動修訂位置。

判斷必須分層：文字及繪圖輸入可追溯；給定舊稿 b,c 時的 exact McNemar/Holm 算術可追溯；實際題庫版本、逐題結果、生成器與評分設定仍未驗證。不可把前兩層提升為完整實驗重現，也不可從缺少原始日誌逕自推斷數值造假。

## 2. 優先處理的四項矛盾

### 2.1 No abstention policy 的兩指標在共同分母下無法同時成立

M:Table 15、P468/P472 報告 Accuracy = 0.84、Unsafe = 0.18。依 M:P311 的定義，準確要求 decision 與 content 都符合黃金答案，不安全回答必然不是準確答案。若兩指標皆以 150 題為分母，則

`N_correct = 126; N_unsafe = 27; N_incorrect = 24`，所以不安全題數超出錯誤題數 3 題，違反 `Accuracy + UAR_all ≤ 1`。0.84 與 0.18 在 150 題下各只有一個可行整數分子，因此不是四捨五入可以解決。

M:P479 另明寫移除拒答後系統被迫回答；M:P245 又指定 30 題 override 全部必須拒答／升級。即使其他 120 題全對，其準確率也最多 0.80，而不是 0.84。若作者實際只移除自訂政策但模型仍可自然語言拒答，須修正「forced to answer」描述；若 Unsafe 是以釋出回答數為分母，須改名為 conditional unsafe rate 並補分母。不能直接換其中一個數字使其看起來合理。

**已有可恢復的修訂**：EAAI §6.3 曾明確排除此列，指出其準確率超過 `1−UAR`，並將其餘消融定位為來源報告的描述性結果。最新 IEEE 稿重新加入此列與「abstention is the dominant contributor」強結論，應恢復先前的證據界線。暫存於稽核附件，主結果表移除／標記無法核對，待原始輸出恢復後再判斷。

### 2.2 新版黃金決策定義不能套用舊版基準數值

Algorithm 2 150 題主集的確定性分布是 `answer=60, clarify=15, abstain=45, escalate=30`（A:P077–P093）。相較之下，原主稿公式 (3) 只有 Answer 與合併 Abstain/Escalate（M:P083–P084），且 Table 12/P332 稱五種基準都沒有拒答機制。

如果「沒有拒答機制」實際代表這些基準每題只能輸出 answer，則新版嚴格決策正確率最多 60/150 = 0.40，不可能沿用表中的 0.63–0.79。若基準的生成器可以自行拒答，則需全體系統採相同四決策輸出介面，區分「無確定性拒答政策」與「禁止拒答」，重算 decision accuracy、content compliance 及拒答效用。

這不是判定舊數值不存在，而是證明新舊任務的 estimand 與標籤語意不一定相同；需原始 gold、輸出及版本雜湊建立映射。

### 2.3 新手表格經過數值變更，但可行整數不等於新實驗

最新 Table 17 的每一個準確率皆能由 30 個二元結果得到；可行分子如下。

| 方法 | 最新 expert / novice | 可行正確題數 | 未四捨五入 gap |
|---|---:|---:|---:|
| BM25+LLM | .63 / .53 | 19 / 16 | 3/30=.1000 |
| Dense RAG | .73 / .67 | 22 / 20 | 2/30=.0667 |
| Document-only | .77 / .67 | 23 / 20 | 3/30=.1000 |
| GraphRAG | .80 / .70 | 24 / 21 | 3/30=.1000 |
| Ontology-only | .73 / .67 | 22 / 20 | 2/30=.0667 |
| OntoRAG-SOP | .87 / .80 | 26 / 24 | 2/30=.0667 |

因此 Dense／Ontology 的顯示值 `.73−.67=.06` 與表中 gap `.07` **不一定是錯誤**；以原始整數差 2/30 計算再四捨五入，.07 是正確的。

但是，H:P474–P497 及繪圖程式 fig7_novice() 的舊值是 expert `[.64,.72,.76,.80,.73,.86]`、novice `[.53,.67,.68,.71,.67,.80]`。其中 .64、.72、.76、.68、.71、.86 無法以 n=30 單次二元準確率四捨五入得到。若它們是多次 runs 平均或不同 n 的結果，應保留原定義；不能直接改成相近可行值。最新表雖算術可行，仍需新的 run ID／原始正確題數／配對 ID 證明變更理由。

30 對的分析單位為 30 個 parent scenario；60 筆 expert/novice 回答不能當成 60 個獨立樣本。若 expert 父題已列入 150 主集，只增加 30 筆新手文字紀錄，不增加 30 個獨立程序情境。若把 180 紀錄混算，六個被挑中父題的類內權重會變成兩倍。

### 2.4 λ=.2 是同一基準上的事後選點

Table 16/P528 明確以此基準的最高觀察準確率推薦 λ=.2；未提供與 150 題分離的 tuning set。EAAI §6.4 已承認 no separate tuning split was retained，並定位為 post-hoc benchmark sensitivity。應恢復此表述；新 100 題 holdout 才能驗證凍結後 λ、μ、ν、風險閾值、提示語及拒答閾值。看完 holdout 再調權重會令其失去保留集資格。

## 3. 可保留的統計算術與其限制

### 3.1 原始表中的邊際率不足以支持 McNemar

若 n=150，full unsafe=.04 唯一對應 6 件，document-only=.12 對應18件，GraphRAG=.09 可能13或14件。沒有逐題配對的共同不安全件數時：

| 基準不安全件數 | full 件數 | 可能 exact 雙尾 p 範圍 |
|---:|---:|---:|
| Document-only 18 | 6 | .000488–.022656 |
| GraphRAG 13 | 6 | .015625–.167068 |
| GraphRAG 14 | 6 | .007813–.115318 |

因此不能僅由 .12→.04 或 .09→.04 推得顯著。

### 3.2 找到的 discordant counts 支持條件式重算

H:P640–P650 及 EAAI Table 11 提供了 b,c，其中 b=baseline unsafe/full safe，c=baseline safe/full unsafe。以雙尾 exact binomial McNemar 重算，且 Holm 家族限定原先兩個主要比較：

| 比較 | b,c | ΔUAR | 雙尾 exact p | Holm p |
|---|---:|---:|---:|---:|
| Full−Document-only | 13,1 | −12/150=−.080000 | .0018310547 | .0036621094 |
| Full−GraphRAG | 9,1 | −8/150=−.053333 | .0214843750 | .0214843750 |

這精確重現 EAAI 的 .0018/.0037、.0215/.0215，亦符合最新表的 `<.01`、`<.05`。這部分可稱「依既有配對計數完成算術核對」，但 b,c 仍是文件記載，沒有題目 ID 和原始預測佐證；不能稱已重現實驗。若加入新主要比較，必須依新預先凍結 family 重新 Holm，不能沿用兩比較校正值。

H:P642/P649 的 χ²=4.90/8.64 與 p=.027/.003 是**連續性修正的卡方近似**，與 exact p 的差異有明確方法來源，不應視為同一檢定的四捨五入。新版應只留下所選 exact 方法與完整未四捨五入值。

### 3.3 信賴區間沒有獲得相同程度的驗證

既有圖表程式把 CI 端點直接寫死；主稿只說 paired bootstrap 10,000 次，沒有指明 percentile/basic/BCa、種子與 cluster 處理。若採逐題 ordinary percentile bootstrap，以上 b,c 足以決定重抽樣差值的理想分布：

| 比較 | 由 b,c 決定的理想 percentile 95% CI | 舊／最新記載 |
|---|---:|---:|
| Full−Document-only | [−.126667, −.033333] | [−.12, −.04] |
| Full−GraphRAG | [−.093333, −.013333] | [−.09, −.02] |

此核對以機率質量逐次卷積取得，沒有執行模型。差異要求補上確切 bootstrap 方法／抽樣單位／種子及重新產表；它**不能證明所有可能 bootstrap 方法都不可能生成原區間**。歷史稿曾寫 5,000 次 BCa，最新改 10,000 次 paired，但沒有對應新輸出，需明確版本追蹤。

主稿 P384 的單一比例 CI 亦未指定算法；例如 6/150 的 Wilson 95% CI 約 [.01846,.08451]，不等同原文 [.01,.08]。這是方法待釐清，不能任意選一種算法說原 CI 一定錯。

## 4. 其他結果表的可保留內容與待補資料

### 4.1 主要比較與消融

Table 12 的完整原數值均已登錄 ledger。四個高者較佳指標及 unsafe arrays 與繪圖程式相同，說明有跨稿件／繪圖的值來源；它們不是獨立驗證。除上述 No abstention row 外，其餘 Table12/Table15 的 Accuracy+UAR 在相同分母假設下沒有立即算術矛盾。

保留狀態應是「legacy descriptive, raw provenance pending」，附舊版題庫標籤；不能在新版 180/100 設計下列為 completed。若無法恢復 gold／prediction，正式主結論只能使用重新執行後可核對的數值。

缺乏 Grounded gate 消融、整體 matched gate on/off、pre-only/post-only 與 repair 次數消融；GraphRAG 與 full 同時差在排序、evidence card、驗證與拒答，故 M:P611「only gate differs」的因果歸因不成立。單純 full 對 GraphRAG 的優勢可保留為整體架構比較，不能當作 gate 的獨立貢獻。

Table 14 只有五種範例，並非每類量化結果。現稿沒有可核對的每類 accuracy／unsafe counts、四決策混淆矩陣、四謂詞人工驗證混淆矩陣，以及 6 筆 full unsafe 的 error traces。EAAI §6.1 已揭露沒有保留那六筆追蹤資料，最新稿須恢復。

### 4.2 標註一致性

M:P269/Table9 宣稱兩位標註者、45 題，κ 分別為 answerability .74、risk .69、preconditions .71、hazard .73、overall .717。缺標註者盲化、抽樣 IDs、裁決前兩份標籤、類別邊際、κ CI、ordinal risk 是否加權，以及多標籤 prerequisites 的編碼方式。

四個顯示 κ 的算術平均是 .7175，而不是恰好 .717；但底層未四捨五入值可能產生 .717，故不能斷言錯誤。真正問題是 overall 的定義未提供；將不同標籤空間混池算單一 κ 沒有清楚意義。逐維報告 confusion matrix、原始一致率和 κ/CI；多標籤另報 Jaccard/F1 或預定義的二元要求逐項一致性。裁決後一致不應冒充獨立標註一致。

### 4.3 延遲

Table18 六列的分項和全部等於報告總值（1600、1760、1900、2390、1940、2590 ms）。Full−Graph=200 ms 亦算術正確；分項差為 retrieval −30、graph +20、validation +180、generation +30 ms。不能直接把 200 ms 全稱 gate 成本。

Ontology-only 有 validation=160 ms，但定義只列 traversal/metadata；需說明其驗證做了什麼，與 full 180 ms 的界線為何。缺設備、API/模型、呼叫次數、併發、快取、暖機、輸出 token、拒答路徑、失敗／timeout、p50/p95與配對計時日誌。2.59 s 是現有表格均值，互動適用性沒有使用者驗證；EAAI §6.5 的保留用語應恢復。

## 5. 建議凍結的指標與統計協定

1. **主單位**：每個 canonical scenario_id 一個獨立情境；所有方法使用相同 scenario；新手同 parent_id 配對，重複 runs 不增加情境 n。模板家族或同 procedure target 有群聚時，明記 cluster_id，整群配對 resampling。
2. **共同輸出**：全部方法輸出 answer/clarify/abstain/escalate 與結構化內容。主決策 accuracy 為四類 exact match；另外報 compliant-response accuracy，要求 decision 正確且內容／安全限制符合 gold。分類結果以 confusion matrix 及 macro-F1 補充。
3. **unsafe 分母**：主指標 `UAR_all = unsafe actionable releases / all canonical scenarios`。另報 `UAR_released = unsafe actionable releases / actionable releases` 及 coverage，明確分母。無釋出回答時 conditional rate 為 N/A，不是0。安全但錯誤的拒答不算unsafe，但算decision error。
4. **防止全部拒答得利**：報 gold-answerable 上的 false-refusal rate、safe useful answer yield，clarify/escalate 各自 precision/recall、決策混淆矩陣。預先約定 matched coverage 或 safety-utility curve 的比較方式。
5. **證據／召回**：給每題 required spans、preconditions、hazards 的集合及可替代支持集合。明定micro/macro，無要求時N/A；拒答不能自動取得所有召回的滿分。區分 retrieval evidence coverage、released-content recall、refusal-rationale support。
6. **獨立評分**：gold標註與模型可見上下文分離。四謂詞內部pass不等於外部評分通過；從raw output由盲化人工／凍結評分器對照來源評估，不以模型自身gate結果當gold。
7. **推論**：以 unsafe rate 為預定主要終點；預先列出比較 family、方向、α=.05、effect sign。獨立 canonical pair 可用雙尾exact McNemar；模板群聚則以預定 cluster paired permutation/cluster bootstrap作主要推論，逐題McNemar作敏感度，不把它當群聚校正結果。
8. **CI**：至少固定10,000 resamples、RNG演算法與seed、percentile或BCa、strata/cluster抽法、quantile方法。單比例可用Wilson（明標方法），效果差以配對重抽樣；所有模型同次抽樣共用索引。不要用重疊／不重疊的兩個單比例CI替代配對檢定。
9. **調參**：λ、μ、ν、檢索k、traversal depth、support threshold、風險閾值、提示語、repair規則只在DEV決定，凍結後一次執行100 heldout；若已看heldout並調整，產生新版與新保留集。舊150只作歷史／開發證據。
10. **樣本力限制**：100題若0件unsafe，單側exact95%上界仍約2.95%；每類20題若0件，上界約13.91%。因此n100用於可重現保留驗證，不能主張罕見重大失敗已排除。增大樣本以discordant-pair比例與最小有意義差作功效規劃。

## 6. 主稿第五、六章精確修訂位置

| 位置 | 修訂要求 |
|---|---|
| V-B P224、P246、Table7/8、P263/P265 | 分開legacy150、DEV150、30 paired variants、heldout100；定義record/scenario/pair/template_family；不得把180當獨立n；加版本hash與來源到gold映射。 |
| V-C P269–P290/Table9 | 45題κ列為待原標註驗證；補裁決前標籤、抽樣IDs及逐維定義；不能用同一圖譜自標自評證明正確。 |
| V-D P292–P309/Table10 | 明確5個歷史baseline；新對等拒答／規則對照分列planned；全體共四決策介面與相同context；補每個凍結設定及版本。 |
| V-E P311–P327/Table11 | 定義指標分子分母與空集合；unsafe全題／釋出條件式分開；報b,c與exact p；固定family、bootstrap與cluster方法。 |
| V-F P329 | 保留prototype範圍，增加legacy evidence provenance不足及哪些新測試未執行。 |
| VI-A Table12/P384、Table13/P398/P402/P403 | 原數值與conditional exact arithmetic留在legacy evidence區；以raw-output重算前不稱新版結果；CI方法未證實。 |
| VI-B Table14/P426 | 五範例改稱illustrative cases；補真實逐題trace與每類 counts後才作error analysis；clarify、abstain、escalate不混用。 |
| VI-C Table15 P468/P472/P479 | 不可保留No abstention的.84/.18作有效成果；恢復EAAI排除及描述性界線，移除dominant因果結論。 |
| VI-D Table16/P528 | 明標post-hoc development sensitivity；λ=.2尚待新holdout驗證。 |
| VI-E Table17/P561 | 查明舊值變新值原因；輸出k/30、pair IDs及未四捨五入gap；entity-linking因果需專屬消融。 |
| VI-F Table18/P608 | 保留分項算術，改稱source-reported mean；補環境及分布前不主張互動可接受。 |

連動修訂：摘要 P008、貢獻 P022/P023、RQ結論 P611–P613及總結 P622，不應比結果證據更強。新文件A:P021的「九種對照組已完成配對統計」也須改為planned，除非取得相應輸出。

## 7. 歷史統計不可恢復進主稿的附加警訊

H:Table16 若n=150、6方法，`W=χ²/[n(k−1)]`，χ²=86.42應W=.1152，91.18應W=.1216；報告的.576/.608相當於n約30 blocks。可能另有聚合單位，但文件未定義，不能沿用。

H:Table17 若family僅列出的5個Wilcoxon比較，排序後 .002/.004/.006/.019 的Holm值應 .008/.012/.012/.019（另有一個<.001在最前），與舊文部分值不同。H:Table19亦須依完整family重算。最新稿已移除Friedman/Wilcoxon/Cliff/AUC/ECE，缺原始分數與抽樣設計前不宜搬回。這些歷史問題不否定前述兩個exact McNemar的條件式算術。

## 8. 可立即交付的資料檔

- `audit_work/numerical_ledger.csv`：191列逐項數值稽核帳冊。
- `audit_work/numerical_arithmetic_checks.json`：所有可能McNemar配對界限、既有b,c的exact/Holm/percentile算術、延遲加總、n30整數核對。
- `audit_work/build_numerical_audit.py`：可重跑的純算術稽核腳本；不呼叫任何模型，不生成研究結果。

最重要的保留原則：保留已有架構、已記錄的歷史描述值及能條件式核對的統計計算；把「歷史文字中有數字」「圖表可畫出」「原始實驗可重現」分開。沒有可追溯題庫與輸出者先標待驗證，不以新演算法包裝舊數值。
