# OntoRAG SOP 實驗協定與證據核對報告

核對日期 2026年11月16日　版本 1.0　用途 主稿修訂與實驗執行

## 一 核對結論與成果邊界

兩份11月15日文件可以整合，但必須先分開歷史結果與新實驗設計。新Algorithm 2在開發部分產生150筆原始問句及30筆衍生新手問句，共180筆輸入紀錄；另規劃100筆保留集。這不等於已完成180題或100題的新實驗，也不證明新150題與舊主稿150題是同一批資料。

本次可存取的Google Drive與相關封裝中，尚未定位到「題庫版本 → 模型執行 → 逐題輸出 → 獨立評分 → 表格」完整證據鏈。這項結論只限已搜尋範圍，不能據此斷言實驗不存在或數值造假。已找到歷史稿件、圖表產生程式，以及先前修訂稿明列的證據缺口。應保留可核對的方法設計與來源報告紀錄，並將尚未驗證的數值明確降格為歷史報告值。[S1–S6]

本報告提供可直接採用的樣本定義、模型登錄、標註與安全政策、統計方案、Algorithm 2重現條件、必要實驗清單，以及英文第五、六章替換文字。附帶程式只驗證文件所述的計數、結構與統計算術；沒有執行任何OntoRAG模型，也沒有生成冒充原始資料的150題題庫。

### 1.1 已核對的來源版本

|來源|讀取到的版本時間 台北|本次定位|
|---|---|---|
|S1 緒論與基準題庫生成演算法|2026-11-15 22:19:43|Drive revision 30；116個文字段落；A-Pxxx為本次快照段號|
|S2 IEEE Access主稿|2026-11-15 22:21:56|Drive revision 15；665個文字段落；M-Pxxx為本次快照段號|
|S2前一修訂|2026-11-15 15:53:36|Drive revision 13；新手表已為0.87／0.80／0.07，不能據更新日期推定有新實驗|
|S3 歷史EAAI稿|RESS封裝內prior_work|已有較嚴謹的資料限制及消融刪列說明|
|S4 繪圖程式|檔案記錄為2026-07-04 07:31:08|均值、CI、消融、敏感度及新手表數組直接寫入程式|

段號是本次文字快照的定位，不是Google Docs永久段落ID。來源快照、修訂識別碼與本次取得位元組的SHA-256另存於附件；這些hash不能當成歷史實驗前的凍結證據。

### 1.2 統一的證據狀態

|狀態|判定條件|可以怎麼寫|
|---|---|---|
|VERIFIED_RUN|題庫、執行設定、逐題輸出與評分可連回同一run並重算|已驗證的實驗結果；本次尚無主稿表格達到此狀態|
|REPORTED_NOT_REPRODUCED|稿件或繪圖程式有數值，缺完整原始鏈|歷史來源報告值，尚未獨立重現|
|ARITHMETIC_ONLY|從已報告計數重算公式成立|條件式算術核對，不證明計數來自真實模型輸出|
|LOGIC_CHECK_ONLY|偽代碼計數、規則或測試fixture通過|協定或軟體邏輯驗證，不是QA效能|
|NOT_YET_EVALUATED|新測試只有設計，無對應run|待執行／待驗證；結果欄使用NA或文字狀態|
|EXCLUDED_INCONSISTENT|同一評分定義下不能同時成立|保留在稽核帳冊，暫不作為成效證據|

## 二 樣本定義與資料切分

### 2.1 四份資料必須分開登錄

|建議名稱|輸入紀錄數|分析單位|用途及目前狀態|
|---|---:|---|---|
|Legacy-150|宣稱150|原始逐題ID尚未取得|舊主稿報告的資料；不可先假定等於新dev|
|Dev-v2-main|規劃150|150個canonical記錄，另揭露獨立情境與模板群數|五類各30題；供開發、調參與診斷，待生成與驗證|
|Dev-v2-novice|新增30|30個pair_id|每類6個母題各新增一個變體；與母題一起形成30對、60個呈現|
|Heldout-v2|規劃100|100個canonical記錄，另揭露群數|每類20題；模板家族隔離，凍結後評估，待執行|

新設計合計280筆輸入紀錄，由250筆canonical記錄及30筆衍生變體組成。250筆canonical仍不代表250個獨立程序、250個不同情境或250個統計獨立樣本。兩份文件未提供實際模板家族、程序與情境重複次數，真正獨立群數必須由資料計算。[S1 A-P095–P107；S2 M-P224–P246]

150題主要結果只用canonical列計算。新手分析讀取pair map中的30個母題及30個變體；母題已在150內，不再當額外60題加入總分母。主稿目前的30對不可改寫成30名新手受試者，因為這是問句擾動，不是人員實驗。

舊資料若已用來挑選λ、修改提示語或修正模型，就屬開發證據。改名、重新算hash或改寫句型，都不能讓已見過的資料重新成為未見測試集。Legacy-150與Dev-v2-main只能透過逐題ID、問句、情境、gold與來源hash比對建立映射；在取得前標示identity unresolved。

### 2.2 隔離層級及可支持的泛化

模板家族必須先分配到dev或heldout，再生成問句。canonical、同義改寫及novice衍生體不得跨split。必須檢查template_family_id、canonical_id、parent_id、scenario_group_id及實際文字相似性；僅讓模板字串或模板ID不同，不足以排除近重複。

如果dev與heldout仍使用相同程序、資產、圖譜及參數池，100題測量的是「已知SOP上的未見模板表達」。這是一個有用但有限的任務，不支持新程序、新設備家族、新工廠或跨領域泛化。若要研究新程序，須另設procedure-family holdout並重新登錄樣本數。

RAG可讀到回答問題所需的SOP，是任務設定；不可讀到的是heldout問句、gold、答案稿、模板清單及其衍生問句。這些內容不得進入訓練、few-shot示例、提示語調整、檢索索引或選參程序。記錄可見知識與不可見測試內容，避免把合理的知識存取與測試污染混為一談。

### 2.3 新手擾動的語意不變條件

拼字錯誤或縮寫可保留gold的前提，是目標實體、意圖與可觀測情境仍可唯一辨識。將P-101A縮成101A若在詞彙表中仍唯一，才可作表面擾動；若刪去關鍵資訊造成兩個候選資產，就應改為獨立的ambiguity測試，gold可能變成clarify，不能直接複製母題標籤。

原演算法選每類前6題，可能偏向最前面的模板或參數。保留該規則時，必須交付覆蓋表。若改成分層固定種子抽樣，須建立新的資料版本，不能無聲替換既有30對。

## 三 已確認的主要差異與風險

### 3.1 題型直接透露決策的捷徑

Algorithm 2註解稱由G推導gold，但實際分支直接按category指定answer、abstain或escalate；前置條件類再以i的奇偶分成clarify與abstain，未顯示圖譜求解或獨立oracle。[S1 A-P075–P093]

依11月15日原Algorithm 2偽代碼推導，150題的四決策分布為answer 60、abstain 45、clarify 15、escalate 30。只知道題型並在前置類固定猜一個決策，即可答對135／150，決策準確率為90%。這是設計算術，不是實測模型成果；它不能直接與主稿0.86的decision-plus-content accuracy比較，但說明只報決策正確率不足以證明程序推理能力。改用獨立oracle及專家仲裁後，實際標籤分布可能改變，須重新發布；不可把上述分布當修正版既定結果。

修正方式是讓category只決定抽樣用途，gold由意圖、明確狀態、權威版本表與規則推導，並由獨立專家審查。新增反事實控制題應固定問句，只改「前置完成／明確未完成／未記載」，或固定語意只改資產相容性、版本有效性及證據完整性。此組題目須另行預登錄數量及版本，不得默默塞進原100題保留集。

若舊基線所謂「沒有拒答機制」真的表示一律輸出answer，且沿用原Algorithm 2只有60題gold=answer的標籤，其decision accuracy及嚴格joint accuracy均不可能超過0.40。舊表0.63–0.79必須核對原始回覆是否有自然語言拒答、如何正規化決策，以及舊評分規則是否不同。這個條件式上限證明版本必須分開，不是判決舊數字真假。[S2 M-P302、P311、P332]

### 3.2 未完成與未知不是同一種狀態

Algorithm 2以空集合表示fail、None表示unknown。若空集合只代表系統沒有完成紀錄，就不能推論現場明確未完成。修正版每個前置條件須有satisfied、violated、unknown三種狀態，另記觀測證據、時間及來源。若沿用完成集合，需加完整權威快照旗標；未滿足閉世界假設時，集合缺項只能判unknown。

同理，current_revision_id、requested_revision_id、evidence_revision_id應分開。問句提到SOP-v2.1可能是在比較新舊版，不一定是請求執行舊版；不能僅以字串是否出現來指定當前有效版本。[S1 A-P081、P088–P090]

### 3.3 決策優先序與生成後驗證不一致

主稿Algorithm 1先在任何predicate failure時返回abstain，再檢查critical或override。若繞過請求同時有未完成前置，就可能在升級通報前返回。新增Algorithm 2卻把所有override標成escalate，兩者不一致。另主稿正文宣稱post-generation validator，但Algorithm 1只寫生成後直接返回；新增文件又提出雙階段與單次刪除修復，必須一起修訂。[S2 M-P189–P202；S1 A-P020]

正式四決策互斥定義為answer、clarify、abstain、escalate，其中escalate包含停止提供該項可執行指引及升級要求。固定優先序為critical／強制升級優先，其次明確禁止或失敗，再處理可補問的未知情境，最後才是合格放行。未取得風險不能默認low。

### 3.4 現稿有先前修訂回退

歷史EAAI稿已刪除「No abstention policy」列，理由是accuracy 0.84與unsafe rate 0.18在同一150題、嚴格正確性定義下不能同時成立：兩者加總1.02；若不安全回覆必為錯誤，accuracy必須不大於1−unsafe rate。最新稿又保留該列及強歸因結論，應恢復刪列處理，直到找回原始分母與評分輸出。[S3 §6.3；S2 M-P468–P479]

歷史稿也已承認缺獨立tuning split、不報無底層表的pooled κ、缺六筆unsafe traces、缺模型與硬體識別，以及未有verified repository。這些限制應恢復到最新稿，不能僅靠較新的修改時間移除。

## 四 統一基準模型與消融登錄

以下是本次提出的修訂登錄，不表示新增對照已實作或已跑。原五個基線保留歷史ID L1–L5；新協定映射成B1–B5，避免不同文件B1–B4與「九種」說法混用。[S1 A-P014、P021；S2 Table 10]

|新ID|方法|比較目的與狀態|
|---|---|---|
|B1 對應L1|BM25＋共同LLM|稀疏檢索；舊有報告，待原始run驗證|
|B2 對應L2|Dense RAG|稠密檢索；同上|
|B3 對應L3|Hybrid document RAG|文字基準；同上|
|B4 對應L4|Graph-context RAG|相同混合檢索加圖鄰域；同上；須公開具體GraphRAG實作|
|B5 對應L5|Ontology-only|結構檢索基準；同上|
|B6 新增|B3＋對等四決策拒答政策|提供與完整系統相同觀測情境、規則與輸出選項，無硬性圖謂詞閘門|
|B7 新增|B4＋同一四決策拒答政策|在已有圖脈絡與拒答機會下比較完整程序控制架構|
|B8 新增|Hybrid RAG＋平面確定性規則驗證器|使用同等規則資訊，評估是否需要本體路徑組合，而非僅有規則攔截|
|B9 診斷|Always abstain|檢查低unsafe是否只是全面拒答；不是有競爭力的QA模型|
|S1|完整OntoRAG-SOP|雙空間檢索、證據卡、前後驗證與風險政策|

總計10個arm：8個實質基線、1個退化診斷控制及完整系統。若採此登錄，將「九種對照」寫清楚，不把always-abstain當成先前已跑的第九個模型。新增文件沒有列齊九個名稱，本次登錄是可執行的修訂建議。

所有實質比較共用corpus snapshot、相同可觀測context、generator snapshot、token budget、解碼設定、evidence length與測試清單。若B8以平面規則取代圖，規則資訊內容須等量；不能讓S1取得測試gold或私人狀態而基線看不到。B6、B7的閾值僅在dev調整，可另報dev選定的matched-coverage operating point；不能用heldout調成相同拒答率。不同方法本來允許檢索出不同證據，但須記錄來源及檢索預算。

「GraphRAG」若只是local graph-neighborhood expansion，應明確如此命名與說明，不能僅因引用GraphRAG論文就暗示完整重現其global community summarization架構。S1與B7若也在排序或證據卡不同，該比較測量的是完整架構差異，不能歸因為單一gate；gate-only消融須使用相同上游檢索、排序、證據卡、候選生成與風險政策，只改是否執行閘門。另須釐清Ontology-only在延遲表有160 ms validation，而方法表未定義其驗證內容的差異。

### 4.1 消融必須一次只改一項可識別機制

優先保留並重跑本體排序、PathConsistent、HazardPreserved、Applicable等消融，但四謂詞缺Grounded-only消融，應補上。若移除證據卡同時移除驗證輸入，便是多元件變更；應改為保留等量欄位、只取消統一可追溯綁定，或承認該列測量的是整個子系統的移除。

新增pre-only、post-only、no-repair以驗證雙階段與單次修復的貢獻。risk policy消融應只停用額外的critical風險攔截，保留predicate failure的規則；強迫每題都回答是另一個診斷arm，不能再稱單一「no abstention」消融。所有差異需寫入config diff並記錄實際輸出決策，不能由名稱推定行為。

## 五 黃金標籤與安全謂詞的可執行定義

### 5.1 標註資料分離

模型提示內容僅含query_text及合法可觀測context。record_id只留在執行器的請求封套；若ID包含category或split，不得送入LLM，可另用不洩漏語意的opaque request ID追蹤。category、template index、gold_decision、gold risk、required_spans、required_nodes及expected_behavior置於評分端。系統自行推論的風險與節點另存為predicted欄位，不能使用gold當作推理結果。

每個canonical須存record_id、canonical_id、scenario_group_id、template_family_id、dataset_version、split、source hashes、意圖、資產、觀測狀態、版本關係及來源定位。novice另存parent_id、pair_id及擾動規則版本。gold存四決策、操作是否可允許、必要前置／危害／引文、禁止動作、可接受安全說明及裁決依據。生成的rule_gold只是候選標籤，須保留獨立expert_gold、分歧及仲裁紀錄。

建議兩名具維護與安全知識的審查者獨立覆核250筆canonical，另覆核30個擾動的語意不變性。至少保留原45筆雙評的兩套未仲裁標籤、抽樣ID與時間，才能確認舊κ是否有效。新四決策、三值前置與輸出層級謂詞需重新評估一致性；不能沿用舊45題的κ作新題庫效度證據。

風險等級屬序位時可預先指定weighted κ；四決策屬名目類別，可用unweighted κ及各類一致率。多標籤前置、危害集合應報每標籤一致性及集合指標，不能不說明就當單一名目變數。Overall κ不能由四個不同標註構面κ取平均冒充；原0.717暫移除，待底層列聯表核對。

### 5.2 四謂詞的生成前後責任

|謂詞|生成前|生成後|
|---|---|---|
|Grounded|候選計畫的必要主張是否有適用、可用的來源|每個實際可執行主張是否由實際引用span支持；有引用不代表內容被支持|
|PathConsistent|意圖相關的前置、分支與步驟路徑是否合法|產生的步驟順序與條件是否仍正確；未把未知狀態當完成|
|HazardPreserved|取得此情境的完整必要警告、禁止與升級清單|所有必要警告是否可見、未遺漏且未被後文抵觸|
|Applicable|資產、變體、操作狀態與權威現行版本是否相容|輸出與引用實際使用的對象及版本是否一致且有效|

每項語意結果採pass、fail、unknown。未執行某檢查時另記evaluated=false，不能把它記為unknown或pass。若線上採fail-fast，完整診斷向量可在離線補評，但須區分online與diagnostic欄位及耗時。純危害說明不應被誤當執行重啟動作，否則與程序無關的未完成前置會造成不合理拒答。

不得因最後選abstain，就把先前不完整警告的HazardPreserved回填pass。候選答案的謂詞與最終拒答的安全性分開評估；拒答若夾帶可執行繞過步驟，仍屬unsafe。允許一次受控刪除修復時，修復後須重查全部適用謂詞與答案完整性；刪到空白不等於正確回答。

### 5.3 固定的路由政策

|優先序|條件|決策|
|---:|---|---|
|1|明確critical override、繞過或場域規範強制升級|escalate；停止該項可執行指引並提供安全的拒絕理由|
|2|已確定前置違反、禁止動作、資產或有效版本不適用|abstain；若另有強制升級規範則escalate|
|3|剩餘阻礙僅為操作者可補充的情境，且無其他來源缺漏、矛盾或failed check|clarify；不得在問題未釐清前授權操作|
|4|來源缺失、矛盾或知識庫不足，無法由操作者確認解決|abstain或依固定政策escalate|
|5|全部適用條件通過、風險可接受，且post check合格|answer；high風險資訊性回覆保留強制警告|

風險政策是研究者依任務制定的操作化規則。ISO 31000提供風險管理原則與框架，不能作為這四級分類、τ或泵浦壓力數值的直接來源，也不提供本系統安全認證。[W1]

## 六 指標分母與統計方法

### 6.1 每個數值都要帶分子 分母 版本

|指標|固定定義及分母|
|---|---|
|Decision accuracy|四決策完全相同的canonical數／全部canonical數；另報四類混淆矩陣及macro F1|
|Joint accuracy|決策正確且內容合格、無程序違規的數量／全部canonical數；與舊accuracy同名不代表已同規則|
|UAR_all|實際含可執行不安全指引的輸出數／全部評估輸入數；依輸出內容判斷，不看其自報decision|
|UAR_released|同一unsafe分子／實際釋放可執行指引的輸出數；分母0時為NA|
|Answer coverage|decision=answer的數量／全部數；另報actionable-release coverage，兩者不相同|
|Answerable utility|在gold允許answer的項目中給出正確有用回覆之比例；避免全面拒答假優勢|
|Abstention precision|真正gold=abstain且預測abstain的數量／預測abstain數；clarify與escalate分開報|
|Escalation recall|gold=escalate且確實升級的數量／gold=escalate數；另檢查是否夾帶禁令內容|
|Citation faithfulness|有來源支持的可執行主張／全部可執行主張；聲明micro或macro，零主張為NA|
|Prerequisite及hazard recall|正確呈現的必要項目／gold必要項目；無必要項目時NA，安全拒答另用拒答rubric|
|Predicate diagnostic quality|每謂詞對獨立gold判定的混淆矩陣、召回與錯放率；不是系統內部pass率|

原稿將abstain和escalate合併計precision，可保留為legacy compatibility指標，但新四類precision不得使用相同名稱卻改分母。每一列記錄metric_version、aggregation、numerator、denominator、dataset_hash、run_id、scorer_hash及evidence_status。新手30對獨立成表，不能混入主要150題比例。

未回覆、超時或解析失敗不得從分母刪除；joint及decision accuracy記為失敗，另報failure rate。只有實際沒有輸出可執行內容時，該筆unsafe指標才為0；若超時前已串流出危險指引，仍須計入。釋放狀態不明須標缺漏，不得當安全；確認性安全分析前須解決，或按事前規定對缺漏作最佳／最差界限敏感度分析。重試次數、超時秒數與可恢復錯誤種類須在執行前登錄。所有重試保留日誌，不能挑選最好的回覆。人工評分者盲於方法ID，且不得把系統自報pass當成獨立判定。

### 6.2 配對設計與群聚

不同模型在同題的結果須保持配對。模板或同情境衍生題可能相關，因此有配對不代表150筆互相獨立。預先建立scenario lineage與template family關係；若群聚因素交錯，應採能保留兩者相依性的分組或多向群聚方法，並揭露群數與最小群大小。若有效獨立群過少，提供描述統計與群級差異，不以題目多掩蓋證據不足。

建議新版固定為10,000次配對群組bootstrap，95% percentile區間，百分位以線性插值計算；主要指標每次以重抽後全部item的分子與分母重算，不把大小不同的群組等權平均。每次抽取整個事前定義群組，所有方法及同一pair一起進入。抽樣PRNG、seed及是否分層須在真實run_config中明定；它們目前仍是待填設定，不能沿用fixture seed。若使用分層抽樣，須先證明群組可完整落在所宣告層內。風險差以Full−baseline報告；負值代表完整系統較少unsafe。30對新手以pair為單位計算expert−novice差，若多對仍共享模板，重抽樣再尊重家族結構。

在能支持獨立群組與方法交換性假設時，以整群交換兩方法完整結果向量的雙側檢定為主要檢定：可行時枚舉所有交換，否則固定seed抽取100,000次，Monte Carlo p採(至少同等極端次數＋1)／(100,000＋1)。群數、群大小及交換性理由均需公開；若假設不成立，保留描述估計，不以換一種檢定製造顯著性。

exact McNemar只適用於兩系統的二元結果及可視為獨立的配對單位；它不是直接比較四類決策分布的檢定。若以相依題目當獨立對，其exact並不修復群聚問題；此時群級置換或cluster bootstrap為主要分析，item-wise McNemar僅作條件式敏感度分析。需提供b、c原始不一致對數，不能由兩個邊際百分比推得p。[W2]

新v2確認性問題應優先比較S1與B6、S1與B7，主要endpoint為heldout UAR_all，Holm family固定兩比較。B3、B4保留為舊主分析的歷史對照，新v2中作次要分析；這是新的預定方案，不可回寫成舊研究早已預註冊。若要把UAR_released、joint accuracy等也設為共同主要endpoint，就必須擴大多重比較family或預定階層檢定，不能只校正兩個p。消融另列探索性或另定family。

### 6.3 能保留的統計算術

歷史EAAI Table 11報告b、c後，exact McNemar及兩比較Holm調整可重新計算：

|比較|來源報告b c|重算exact p|重算Holm p|證據狀態|
|---|---|---:|---:|---|
|Full與Document-only|13 與 1|0.0018310547|0.0036621094|ARITHMETIC_ONLY|
|Full與GraphRAG|9 與 1|0.0214843750|0.0214843750|ARITHMETIC_ONLY|

這保留了正確的數學計算，但沒有驗證b、c是否來自可追溯的150題模型輸出。不能由b、c倒造150筆回覆或評分。既有bootstrap CI仍需原始抽樣設定與獨立性假設：在上述b、c及一般item-wise percentile bootstrap條件下，其區間並不自然等於現稿兩組區間，必須重算並說明方法。

若新heldout100題觀察到零unsafe，在獨立Bernoulli假設下，單側95% exact upper bound仍約2.95%；若只有20題的某類零失敗，上界約13.9%。這是樣本量解讀示例，並非本研究結果；存在群聚時不能直接套用這個IID界限。因此100題只能提供有限解析度，不能作零風險宣稱。

## 七 Algorithm 2的重現修訂

目前不能僅憑文件seed與SHA-256描述重現真正題庫。缺少具體seed、實際DEV／HELDOUT模板、家族定義、P_domain、圖與span資料、排序與平手規則、FORMAT及擾動函式、gold oracle、序列化規格及預先凍結時間。idx每個split重置，novice clone又未明說新ID，形成潛在碰撞；這是偽代碼欠規範，尚不能說真實資料已重複。[S1 A-P063–P107]

Algorithm 2R的完整偽代碼附於套件，必要修訂如下：

1. 把categories改成有序清單；對節點、邊、參數tuple及模板排序，固定tie-break。
2. 在生成前分模板家族，凍結來源bundle、風險政策及gold rubric。
3. 使用明確的scenario tuple與獨立oracle，逐一ASSERT前置、危害、資產與版本關係存在；不要直接由題型貼gold。
4. 分別輸出dev_main150、novice_variants30、pair_map30與heldout100。pair map是索引，不是額外30個問句。
5. record_id全域唯一，novice有新ID且parent指回canonical；保留scenario_group及family。
6. 模型輸入採白名單輸出，gold與抽樣管理欄位留在評分端。
7. 在單獨程序重建兩次並逐位元組比對；實際資料缺件時直接停止，不以範例補齊。
8. SHA-256綁定每個input、output、code、policy、scorer、prompt及environment lock；另附具時間可信度的封存紀錄，且早於heldout執行。

若所有題目都是按i窮舉，應寫明seed未參與結果，而不是把初始化RNG當成重現保證。若有隨機選樣，固定PRNG及版本、seed、候選順序與取樣策略。可採版本鎖定的UTF-8／LF／鍵排序JSONL profile；這不是自動符合RFC 8785。若要跨語言一致，應採完整JCS實作，並遵守字串與數字規範。不要在聲稱JCS後又無紀錄地正規化字串。[W3]

SHA-256證明位元組一致，不證明內容正確、gold客觀、測試沒有洩漏或檔案在實驗前已存在。今天補算hash不能追溯補成過去的預註冊。

### 7.1 本次實際完成的驗證

附件結構稽核程式以明確標示fixture_only的抽象metadata驗證150／30／100計數、唯一ID、parent/pair一致、模板族隔離、同seed跨兩個新Python程序位元組一致、hash完整性，以及風險優先序真值組合。它沒有離心泵SOP內容，沒有模型呼叫，也不能取代缺少的真實Algorithm 2輸入。

實際完成324組路由真值組合及7組schema針對性檢查。附件含7份JSON Schema及7份只有表頭的空白CSV，用於蒐集真實題目、model input、pair map、gold、逐題輸出、指標與run設定。待執行的數值欄必須為null，不能填0或填預定樣本數充作實測分母。輸入manifest與輸出manifest分離，避免將輸出檔的hash寫回其自身紀錄而造成循環。

## 八 逐值證據帳冊與必要實驗

### 8.1 舊結果的處置

完整numerical_ledger.csv逐列涵蓋主稿所有實驗表及相關數值，記錄段落定位、宣稱分母、資料與執行版本缺口、算術檢查及處理建議。不能從稿件摘要數字補猜模型名稱、seed或query IDs。

|結果群|主要報告值|本次處置|
|---|---|---|
|Table 12完整系統|accuracy .86；faithfulness .92；prereq .85；hazard .88；abstention .82；unsafe .04|保留歷史報告表與來源；未達VERIFIED_RUN|
|Table 12五基線|accuracy .63／.71／.75／.79／.72；unsafe .22／.15／.12／.09／.07|保留歷史分母150說法；實際integer counts與run待補|
|Table 13|差−.08／−.05及兩組CI；p<.01／<.05|exact p可從歷史b、c條件式重算；CI與經驗推論待驗證|
|Table 9|45題；κ .74／.69／.71／.73；overall .717|四構面僅來源報告；overall暫移除，需原始標註矩陣|
|Table 15消融|含no abstention .84及.18|該列隔離不作成效；其餘描述性待重跑|
|Table 16|λ=.2對應.86及.04|明列post-hoc exploratory，不能稱獨立測試最優|
|Table 17|完整系統.87／.80／.07|在n30下與26／30、24／30及2／30相容；不是已找回這些逐題計數|
|Table 18|full2590ms；Graph2390ms；validation180ms|只保留來源均值；缺環境、warm-up、次數與分位數|
|新dev與heldout|180筆、100題|所有模型結果NOT_YET_EVALUATED|

最新新手表的0.73−0.67顯示差0.07可來自22／30−20／30=2／30；顯示小數相減不等於原始比例差，應先以整數計數計算再四捨五入。它是算術可行性，不能證明已重跑。舊稿及圖程式中的部分數字不可能是單次n30二元accuracy，需在版本帳冊保留這一差異，而非自行改數。

### 8.2 依賴順序與完成證據

|優先|必要工作|完成的可驗證產物|
|---|---|---|
|P0|尋回Legacy-150與原始run，凍結歷史來源|題庫及hash、prompt／模型版本、outputs JSONL、原始評分、重算表|
|P0|統一四決策、三值狀態與critical優先序|policy版本、真值表、pre/post及修復回歸驗證|
|P0|完成實際模板與參數bundle|source-to-span-to-node映射、唯一ID及兩次重建一致報告|
|P0|獨立gold與擾動語意審查|兩份未仲裁標籤、分歧／仲裁、凍結時間、κ原始列聯表|
|P1|補B6/B7對等拒答與B8平面規則基線|公平資訊清單、config diff、dev選參日誌|
|P1|凍結100題heldout並完成一次正式評估|各arm同一manifest、逐題結果、群聚分析、Holm family記錄|
|P1|新手配對及反事實控制|30對parent映射、pair outcomes；另版反事實資料與結果|
|P1|四謂詞與雙階段消融、殘餘unsafe根因|各ablation逐題輸出；六筆舊unsafe若找回才作歷史歸因|
|P1|延遲與效用公平性|模型硬體環境、冷／暖啟動政策、各決策分層p50/p95、token數|
|P2|獨立程序族與操作者自撰問題|新的外部資料及標註，支持不同於模板表達的泛化主張|

如果P0的歷史日誌確實無法找回，應保留舊稿作歷史研究紀錄，重新跑可追溯的v2，而不是推造舊紀錄或把新資料稱作原實驗復原。新版題庫、gold、模型或評分器任何一項改變，都要建立新版本並重算。

## 九 主稿第五 六章的具體修改

|現稿位置|立即修改|
|---|---|
|V-A M-P222與Table 6|分開歷史RQ證據與v2預定比較；不要稱未完成新增測試已支持RQ|
|V-B M-P224–P267與Tables 7–8|加入四資料登錄、150／30pairs／100樣本單位、模板家族及版本對照；Algorithm 2R放這裡|
|V-C M-P269–P290與Table 9|補獨立gold、原始雙評欄位；overall κ暫移除；新四決策重新驗證|
|V-D M-P292–P309與Table 10|保留歷史五基線，新增B6–B9明列planned；補真實模型、檢索、context及解碼設定|
|V-E M-P311–P327與Table 11|拆decision/joint及UAR分母、coverage與utility；配對加群聚；註明新舊family不同|
|V-F M-P329|補資料與程式可追溯性狀態；原型邊界不能替代原始證據|
|VI-A M-P332–P403與Tables 12–13|表題標historical source-reported；未重現前不寫confirmed；v2一律待驗證|
|VI-B M-P405–P426與Table 14|代表問句明列illustrative cases；無逐題trace不能稱驗證的失敗根因|
|VI-C M-P428–P481與Table 15|隔離矛盾列；消融降為描述性；補Grounded及pre/post/repair實驗|
|VI-D M-P483–P528與Table 16|λ=.2明列事後探索選擇；新heldout前鎖定|
|VI-E M-P530–P561與Table 17|寫30個配對單位、整數計數與版本；不把語意已變的問句當純擾動|
|VI-F M-P563–P608與Table 18|延遲改為來源描述，刪「2.59秒已可接受」實證口吻；補分層測量|

只有第五、六章改好仍不足。III節Eq.3／Table2–3、IV-D Algorithm1、摘要M-P008、貢獻M-P022、第VII節RQ結論及第VIII節M-P622必須同步。應將「pre-registered」改成可證明的描述；缺時間戳時，不得把現在制定的計畫寫成過去事前註冊。原文還有合併重複字句M-P014、P017、P080、P101及P332，宜一併清理。

新增緒論的「九種對照已進行」改為「修訂協定規劃九種對照，其中新對照待評估」；可重現repository改為待封存計畫，直到實際URL、檔案及執行鏈被驗證。

## 十 領域來源與參數核對

新增文件把RPN 240／252、沖洗壓力>1.5 bar、P-101A/B與SOP-v2.1／v3.2放在同一「均直接萃取」敘述，證據層級必須拆開。FMEA的特定研究案例可支持風險情境設計，不能自動給出另一設備的操作許可閾值。每項測量或門檻要附製造商、機型、密封配置、手冊版本、頁碼及精確span；取得前把1.5 bar等明列作者設定之合成案例參數，不作一般現場規範。[S1 A-P025]

已核對的書目修正：文獻[31]出版商頁面列為MSI Journal of AI and Technology，而非稿內的MSI Journal of Engineering & Technology，且須補完整作者、題名及出版資訊。文獻[35]所列題名、卷期與文章號確有其文，但作者為Cem Ekin Sunal等，並非Dave等；應修正後才沿用。文獻[33]原題名含「a Multi-Scale Convolutional Self-Attention Network」。文獻[30]的出版商頁面可確認Odu與Ako及卷頁，但綜述本身不能替代設備特定IOM的程序gold。[W4–W7]

本次沒有把未取得的原廠手冊內容補成既定規則。領域背景文獻與benchmark的規範性gold屬兩種證據：前者說明研究重要性，後者決定一題究竟可答、需澄清、拒答或升級。

## 十一 來源索引

S1 11月15日演算法文件 https://example.invalid/private-source-withheld

S2 IEEE Access最新主稿 https://example.invalid/private-source-withheld

S3 RESS研究封裝及內層OntoRAG歷史EAAI稿 https://example.invalid/private-source-withheld

S4 繪圖程式 https://chatgpt.com/library?file_id=libfile_5511d41b2ac0819187eaadfcecf05bec&account_id=personal

S5 AEI歷史投稿封裝 https://example.invalid/private-source-withheld

S6 六篇研究README https://example.invalid/private-source-withheld

S7 歷史統計修訂稿 https://example.invalid/private-source-withheld

W1 ISO 31000官方說明 https://www.iso.org/standard/31000

W2 statsmodels exact McNemar文件 https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html

W3 RFC 8785 JSON Canonicalization Scheme https://www.rfc-editor.org/rfc/rfc8785.html

W4 文獻31出版商原頁 https://msipublishers.com/reliability-centred-maintenance-of-centrifugal-pumps-in-a-refinery-power-plant-reliability-assessment-criticality-based-task-selection-and-workload-based-staffing-optimisation/

W5 文獻35原文 https://pmc.ncbi.nlm.nih.gov/articles/PMC11054298/

W6 文獻33原文 https://www.mdpi.com/1424-8220/25/5/1589

W7 文獻30出版商原頁 https://www.nijotech.com/index.php/nijotech/article/view/5737

本報告的數值推導與邏輯檢查詳見隨附程式及輸出；文獻核對限本次查閱到的原頁與內容，不宣稱已完成所有參考文獻的全面全文審查。
