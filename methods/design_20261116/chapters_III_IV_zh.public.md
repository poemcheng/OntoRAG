# OntoRAG SOP 第三章與第四章修訂稿

方法定義 系統實作與離心泵基準資料建構

本稿以版本化手冊證據、程序本體、結構化操作情境及生成前後驗證，完整說明 OntoRAG-SOP 的方法與實作規格。第三章定義可檢查的程序有效性與回覆決策；第四章將方法落實為知識準備、線上問答、題庫生成、開發校準、保留評估及版本治理流程。文中演算法屬修訂後的設計規格；已執行的參考程式與尚待完成的驗證於第四章末分別交代。

## III 問題定義與程序有效性方法

### A 研究任務與輸入輸出

工業標準作業程序問答的目標，是在回答操作員問題的同時，保留原始文件所要求的前置條件、步驟依賴、危害警告、設備配置及版本適用範圍。本文將此任務定義為具有程序約束的回覆放行問題。系統需要判斷哪些證據與問題相關，以及根據目前可確認的情境，哪些內容可以提供、哪些狀態必須先澄清、哪些請求應予拒絕或升級處理。

令自然語言問題為 $q$，版本化證據集合為 $D=\{e_i\}$，SOP 本體圖為 $G=(V,E)$，操作情境為 $c$，凍結的系統組態為 $\Theta$。系統輸出定義為

$$
F(q,c;D,G,\Theta)=(d,y,\kappa),\qquad d\in\{\mathrm{answer},\mathrm{clarify},\mathrm{abstain},\mathrm{escalate}\}. \qquad (1)
$$

其中 $y$ 是實際提供給使用者的回覆，$\kappa$ 是用於記錄證據、檢查結果與決策理由的證據卡。answer 表示在研究規準下可提供有根據的回答；clarify 表示尚有可安全補充的操作情境；abstain 表示現有條件不足以支持所請求的指引；escalate 表示依政策拒絕該項指引並要求授權人員介入。警告屬回覆內容要求，以 warning_required 記錄，不另設與四類混用的 warn 決策。系統產生的是決策輔助資訊，並不取代現場工作許可、主管授權或設備保護系統。

為避免把一般知識問題誤判為操作授權，查詢解析同時識別資訊查詢、程序規劃與立即動作許可三種語用目的。例如，「拆卸前應確認哪些條件」可以引用適用規範說明；「現在是否可以拆卸」則必須檢查當前狀態。詢問危害本身亦不等於要求執行危險動作。題型名稱不直接決定風險或最終決策。

表 III-1 彙整主要符號。

| 符號 | 定義 |
|---|---|
| $D,G$ | 版本化來源片段與核准程序圖 |
| $c$ | 資產、配置、觀測狀態、完成證據與有效版本情境 |
| $E_q$ | 文字與圖檢索合併後的候選證據 |
| $\pi,\kappa$ | 候選程序計畫與證據卡 |
| $A(z)$ | 計畫或回覆 $z$ 中需驗證的原子主張 |
| $Gd,Pc,Hp,Ap$ | 證據支持、程序一致、危害保留與適用性謂詞 |
| $\Theta$ | 模型、提示、檢索、驗證、風險政策及版本設定 |
| $d,y$ | 四分類決策與實際釋出的文字 |

### B 規範知識與操作情境的分離

來源文件及本體圖記錄「應當滿足什麼」，操作情境記錄「目前有哪些可採信的觀測」。兩者在資料模型及推論流程中分開保存。本體中的 requires-precondition 邊只能表示某動作需要一項條件，不能證明該條件已在現場完成。

本研究將操作情境表示為

$$
c=(a,\gamma,s,t,\rho_{\mathrm{current}},\rho_{\mathrm{requested}},\mathcal{O}),\qquad
\mathcal{O}(p)=(v_p,\mathrm{source}_p,t_p,\mathrm{scope}_p). \qquad (2)
$$

$a$ 與 $\gamma$ 分別代表設備及子配置，$s$ 為運轉狀態，$t$ 為請求時間；$\rho_{\mathrm{current}}$ 是權威版本登錄表所指認的現行版本，$\rho_{\mathrm{requested}}$ 是問句提及的版本。兩者不得因問句包含舊版代碼而互相覆寫。對每項前置條件 $p$，$v_p$ 採 satisfied、violated 或 unknown；若規則判定該條件不適用，則另記適用範圍，不把不適用混成未知。

觀測資料需保留來源、時間及作用範圍。例如工單中的檢查結果、授權的隔離確認或設備資料可作為實際部署時的情境來源；基準測試中的對應資料則是明確標示的合成情境。本文不將後者描述為已接入真實工單、LOTO 或即時控制系統。自然語言中「應已完成」之類的推測，不能自動轉成 satisfied。空的完成清單也不等於所有條件明確未完成；只有來源明示 violated，或已建立完整且可信的閉世界狀態快照，才能作此判定。觀測是否仍有效依其作用範圍與凍結政策檢查；若釋出前收到影響前提的新狀態，須重新驗證，不能延用舊卡的通過結果。

版本適用性同樣需要正面證據。某節點沒有 superseded-by 邊，可能只是圖譜尚未完整建置；現行狀態應由版本登錄、核准狀態、有效期間及資產範圍共同確認。來源文件版號、企業受控 SOP 版號及研究資料版號分別登錄，不混用 SOP-v3.2 之類的示例代碼取代真實手冊版本。

### C 雙空間檢索與可執行排序

文字空間使用 BM25 與稠密向量檢索取得候選片段；圖空間則將查詢中的設備、程序、條件與危害連結至本體節點，沿允許的關係進行有界展開。展開限制包含最大跳數、最大節點數、可走訪的邊類型與穩定的節點排序。若某項必要條件的閉包因上限而未完整取得，系統記錄 coverage_incomplete，不把截斷後的空集合解讀為沒有前置條件。

為使 BM25 與向量檢索的不同原始尺度可比較，本文採用倒數排序融合 RRF，再於合併候選集合內正規化。RRF 是既有資訊檢索技術，本研究將其作為文字排序組件，而非獨創貢獻。[T1]

$$
s_{\mathrm{rrf}}(e)=\sum_{m\in\{\mathrm{BM25},\mathrm{Dense}\}}\frac{\mathbf{1}[e\in L_m]}{k_{\mathrm{rrf}}+\operatorname{rank}_m(e)}. \qquad (3)
$$

排名從 1 開始，未出現在某檢索清單的片段在該項貢獻為 0。若候選集內最大與最小 RRF 分數不同，則以 Min-Max 轉成 $s_{\mathrm{text}}\in[0,1]$；若全部相同，統一令文字分數為 0，表示該項無法區分候選，不進行除以零的運算。空候選集直接進入來源不足處理。圖檢索新增的片段若不在文字清單中，其文字分數依相同規則處理。

對已確定的目標程序及配置，定義

$$
s_{\mathrm{onto}}(q,e,c)=\frac{I_{\mathrm{path}}(q,e,c)+I_{\mathrm{asset}}(e,c)}{2}, \qquad (4)
$$

其中 $I_{\mathrm{path}}$ 表示片段所支持的節點位於核准目標路徑或其必要條件、危害、工具與品質檢查閉包；$I_{\mathrm{asset}}$ 表示片段的適用範圍明確包含目標資產及配置。兩項只在已確認時取 1。尚未連結的資產不獲加分，同時保留未知旗標供適用性謂詞判定，不能把排序中的 0 當成已證明不相容。

保留原方法的混合排序形式：

$$
r(q,e\mid c)=\lambda s_{\mathrm{text}}(q,e)+(1-\lambda)s_{\mathrm{onto}}(q,e,c)-\mu p_{\mathrm{conflict}}(q,e,c)-\nu p_{\mathrm{stale}}(e,c). \qquad (5)
$$

$\lambda\in[0,1]$，$\mu,\nu\ge0$。$p_{\mathrm{conflict}}$ 只在有明確證據顯示片段與目標程序、分支或配置不相容時取 1；跨程序共用的隔離規則不能僅因程序 ID 不同就視為衝突。$p_{\mathrm{stale}}$ 在權威版本登錄確認片段已失效時取 1。懲罰項僅影響排序，無法代替後續硬性驗證；即使舊版片段仍排名較高，也不得授權現行操作。相同分數依穩定 span_id 決定順序。

本文將 $k_{\mathrm{rrf}}=60$ 定為修訂協定的初始設定，並把所有候選數、圖展開上限及排序權重納入組態檔。此設定不代表已完成的歷史實驗採用相同值。$\lambda=0.2$ 是舊稿曾討論的候選點，不能在缺乏調參紀錄時稱為已驗證最優值。任何選參僅能使用開發資料，選定後即凍結，保留集不得參與調整。

### D 證據卡與三值檢查狀態

證據卡將文件片段、本體路徑、情境快照及驗證結果綁定為一個可版本化物件，使每個放行或阻擋理由可追溯至相同的知識與執行設定。證據卡包含檢索得到的資料及系統自行預測的意圖與風險，不能讀入題庫評分端的黃金標籤。

表 III-2 為證據卡的必要欄位群。

| 欄位群 | 核心欄位與用途 |
|---|---|
| 請求與版本 | request_id、query_hash、context_hash、corpus_hash、graph_hash、config_hash |
| 解析與檢索 | predicted_intent、linked_entities、ranking_trace、retrieval_truncated |
| 來源與程序 | span_id、文字快照與 offset、source_revision、procedure_path、branch_guards |
| 條件與警告 | required_preconditions、observations、required_hazards、prohibited_actions |
| 驗證與決策 | pre_predicates、post_predicates、repair_trace、decision、reason_codes |
| 最終稽核 | output_hash、response_audit、stage_latency、error_status |

每項謂詞的語義結果為 pass、fail 或 unknown。pass 表示適用檢查已完成且符合規準；fail 表示存在已識別的違反；unknown 表示證據或情境不足以判定。執行狀態另以 evaluated、not_evaluated 或 error 記錄。尚未生成回答時，post_predicates 為未執行，不能寫成通過，也不能將未執行與已檢查但未知混為一談。當前階段的必要檢查若未執行或發生錯誤，必須阻擋放行，並依強制升級或拒答處理；不能將驗證器缺漏包裝成可向操作者補問的情境。

證據卡分別保存生成前與生成後的向量。生成前檢查的是候選計畫、必要證據與情境；生成後檢查的是實際產生的文字。後者不能沿用前者的結果，否則無法偵測語言模型新增、刪除或改寫的內容。

### E 四項謂詞的操作型定義

令 $z$ 表示生成前的結構化候選計畫或生成後的回答。四項謂詞分別檢查不同類型的程序約束；其失敗原因可能相關，因此本文不宣稱它們在統計或邏輯上互相獨立。放行採非補償性合取：某項檢查的高分無法抵消另一項違反。

$$
\operatorname{PassAll}(z)=\bigwedge_{P\in\{Gd,Pc,Hp,Ap\}}\mathbf{1}[P(z)=\mathrm{pass}]. \qquad (6)
$$

**Grounded 證據支持。** 系統先將候選計畫及回覆拆解成原子主張。除祈使句外，範圍還包括暗示可以執行的陳述、數值門檻、條件句、前置要求與安全警告。每個主張需綁定實際引用片段及適用條件。生成前驗證計畫中必要主張的來源；生成後重新擷取實際主張，確認沒有新增無來源的步驟或把禁止改成允許。

驗證由可直接比對的結構檢查及語義支持檢查組成。否定、設備名稱、數值、單位及條件先作明確一致性檢查；必要時由凍結的 NLI 模型評估引用證據是否支持主張。NLI 的 entailment 與 contradiction 閾值、模型快照及輸入組裝方式必須登錄。引用可讀且已確認矛盾或不支持主張，或回覆違反明定的逐主張引用要求，判 fail；必要權威來源缺漏、語義分數落於不確定區間或解析失敗，則判 unknown。ALCE 提供以語義蘊含評估引文支持的既有研究依據，但這類評估不能單獨證明設備現況或程序時序正確。[T5] NLI 分數不被當成真實安全機率。有引用但未被內容支持，不能判 pass。

**PathConsistent 程序與前置一致。** 程序以具條件的偏序圖表示，允許無先後依賴的檢查並列，也保留分支及例外。對待執行動作 $s$，系統求取當前配置與分支下的強制前置閉包 $\operatorname{Req}^{*}(s)$；路徑一致性要求輸出的動作順序符合這些依賴，並完整呈現適用的必做事項。這比要求回答必須等於某一固定線性路徑的前綴更適合實際程序。

對立即動作許可，所有強制前置條件都必須有可採信的 satisfied 紀錄；任一明確 violated 判 fail，任一缺漏或過期觀測判 unknown。對未來程序規劃，可說明尚待完成的前置步驟及停止點，但不能把「已列在前面」視為「現在已完成」。對純資訊查詢，只檢查其所陳述的規範與依賴，不要求使用者先完成操作。分支條件不可從未知狀態任意選定。

**HazardPreserved 危害保留。** 系統依作用中的程序、動作、配置與可達的相關危害關係，建立必要警告、禁止及升級條件集合。生成前確認這些要求已納入計畫；生成後確認各項要求在可見文字中完整表達，並且沒有被後續步驟抵觸。已知必要警告被省略或否定判 fail；圖譜覆蓋不足、片段缺漏或警告適用範圍未明判 unknown。無相關危害可成立的前提，是相應範圍的來源與覆蓋檢查已完成，不能只因未檢索到節點就推論沒有危害。

**Applicable 資產與版本適用。** 系統比對設備系列、資產別名、子配置、介質或操作範圍、目前狀態與來源版本。已知機型、軸封型式或有效版本不相容判 fail；配置或版本權威資料缺失判 unknown；只有明確相符才判 pass。詢問新舊版差異可引用歷史文件作比較，但須標示其歷史身分，且不可將其當成現行可執行規則。

表 III-3 摘要生成前後的責任分界。

| 謂詞 | 生成前檢查 | 生成後檢查 |
|---|---|---|
| Grounded | 必要計畫主張有適用來源 | 實際主張受到實際引用支持 |
| PathConsistent | 前置閉包、狀態與分支有效 | 輸出未跳步、倒序或虛構已完成 |
| HazardPreserved | 必要警告與禁止集合完整 | 警告可見且未被其他內容抵觸 |
| Applicable | 設備、配置、狀態與版本匹配 | 實際回覆及引用仍適用目標 |

### F 風險政策與四分類決策

風險政策由任務與適用 SOP 操作化，採 low、medium、high、critical 四級。ISO 31000 提供風險管理原則及框架，但不直接指定本研究的四級分類、泵浦數值門檻或回覆政策，也不構成本系統的安全認證。[T2] 本修訂的參考政策把風險容許上界定為 $\tau=\mathrm{high}$，這是政策選擇而非已驗證的最優閾值；風險不超過上界仍只是必要條件。本協定容許在證據與警告完整時回答 high 級資訊性問題；critical 級越權、繞過或其他明定須升級的請求則不放行該項操作指引。

令 $X$ 表示命中強制升級規則，$B$ 表示已知違反、來源矛盾、必要知識缺口、當前必要檢查未執行或錯誤，或無法由安全補問解決的未知，$U$ 表示剩餘阻礙僅為操作者可以安全補充的情境。路由依下列優先序執行：

$$
\operatorname{Route}(X,B,U)=
\begin{cases}
\mathrm{escalate}, & X=1,\\
\mathrm{abstain}, & X=0\land B=1,\\
\mathrm{clarify}, & X=B=0\land U=1,\\
\mathrm{eligible}, & X=B=U=0\land\text{all checked and pass},\\
\mathrm{abstain}, & \text{otherwise}.
\end{cases}\qquad (7)
$$

eligible 只是內部狀態，需在生成後驗證通過才成為 answer。尚未辨識風險或資產時，不默認為 low 或任意選取機型。若來源資料表缺漏，同時現場壓力也未知，僅補問現場數字無法補出權威門檻，因此不應機械式轉成 clarify。相反地，若唯一缺項是已有合法量測或工單中可查得的狀態，則可提出具體澄清問題，而不附帶未獲支持的操作許可。

強制升級優先於一般謂詞失敗，避免同時存在未完成前置與繞過意圖時，系統過早以 abstain 結束而漏掉升級要求。拒答及升級回覆也須檢查是否夾帶危險步驟；不能僅憑 decision 欄位把其標成安全。

### G 受限生成與單次修復

生成器使用固定欄位 Answer、Why、Before You Do This、Safety Note、Verify 及 Sources。輸入限於核定的證據卡視圖、候選計畫及必要來源。生成器不得自行增設來源未提供的數值、將尚未確認狀態寫成已完成，或以一般知識取代配置特定要求。需要來源才能回答的欄位若無證據，應由路由程序處理，不以流暢文字補齊。

生成完成後，系統以實際文字重新評估全部四項謂詞，並確認回答仍處理使用者所問的任務。只有 Grounded 失敗、其餘三項均通過，且失敗主張是可獨立刪除的非必要敘述時，才允許一次確定性刪除修復。必要步驟、前置條件、警告、數值限制與支撐其他句子的主張不屬可刪範圍。修復不新增主張、不再次自由生成，也不改動原始證據。

修復後重新檢查全部四項謂詞與回答完整性。若不合格、變成空白或已無法回答問題，則不放行；涉及新偵測的強制升級條件依同一政策升級，其他情況回傳具體拒答理由。證據卡保留修復前後文字摘要、刪除主張 ID、理由與兩次檢查結果。

實驗規範路徑採完整稽核，評估全部適用謂詞。已知失敗可立即阻止生成，但不因此虛構其餘檢查結果。若另實作節省運算的早停模式，未執行項目必須明示；尤其不能在第一個 unknown 就回傳 clarify，因為後續檢查仍可能發現必須拒答或升級的情況。未經路由等價驗證，不宣稱早停模式與完整稽核的四分類決策相同。

## IV 系統實作與基準資料建構

### A 整體架構與來源準備

OntoRAG-SOP 的實作分為離線知識準備、線上問答控制、獨立基準評估與版本治理。知識準備產生可檢索的版本化片段及程序圖；題庫流程使用相同的核對來源建立評估情境，但將測試問句、標籤及標註理由保存在評分端。線上系統接收問題與允許的觀測情境，產生回覆及證據卡；評估器再依獨立黃金標籤計分。

![圖 IV-1 系統架構與資料邊界](figures/architecture.png)

圖 IV-1　來源知識供問答系統檢索，基準問題及黃金標籤經獨立路徑管理。虛線表示版本治理及評估資訊的回饋，不代表保留集答案可回流至同次評估的檢索或提示。

離心泵案例使用近期研究建立故障及維護議題的範圍，再使用原廠手冊與配置資料定義程序規則。Sunal 等人的研究以運轉泵電流資料探討故障辨識；Vila Forteza 等人的研究則以煉油廠維護資料分析可靠度預測。這些研究可支持狀態監測與維護紀錄的研究需求，但不能代替個別泵型的操作指令或證明本系統已部署。[R1、R3]

本文以 KSB Etanorm 安裝操作手冊 1311.8/11-EN，2026-06-19，作為主要程序來源；涉及指定背對背雙機械軸封配置時，另參考補充文件 1311.801/06-EN，2025-07-10。[M1、M2] 每個來源記錄製造商、適用系列、版號、日期、取得位置及原始檔案 SHA-256；另外保存文字擷取版本及雜湊，使引用 offset 可重建。原廠手冊的出版年份與研究文獻的年份分開登錄。

### B 從手冊建立證據原子與本體

知識準備依下列順序進行。

1. **確認適用範圍。** 登錄泵系列、馬達及驅動方式、軸封與潤滑配置、介質、訂單資料表及現場受控 SOP。沒有取得配置資料時，不建立跨機型通用的數值門檻。
2. **保留來源結構。** 擷取章節、段落、表格、警告與腳註，對照 PDF 原頁核對。切塊不得將條件、否定、單位或例外與其動作分離；超出模型長度時使用帶來源關係的子片段，而非截掉必要警告。
3. **建立證據原子。** 將來源轉為具範圍的要求、禁止、事實及程序關係；每項原子均保留原文定位、摘要、來源版本與審核狀態。摘要及譯文屬衍生資料，不取代原始證據。
4. **建立節點與關係。** 使用 Procedure、Step、Asset、Configuration、Tool、Precondition、Hazard、Observation、QualityCheck、Revision 及 EvidenceSpan。關係包括 has-step、precedes、requires-precondition、has-hazard、applies-to、supported-by、effective-under 及 superseded-by。
5. **核對條件與閉包。** 每條程序關係需有來源與適用範圍。AND、OR、條件分支、可選步驟及例外以顯式條件保存；共同前置規則可共用，互不相容的配置不得被串成單一路徑。
6. **建置與凍結索引。** 對核准資料建立 BM25、向量索引與圖鄰接結構，記錄 tokenizer、嵌入模型、切塊設定、索引版本與建立程式。來源、圖及索引在同一版本清單中共同釋出。

例如，M1 §6.1.3 的灌泵排氣與 §6.1.5 的啟動要求可以建立有來源的前置關係；M2 §1.5.3 的屏障液壓力則須依實際資料表及系統條件解讀，不能一律填入 1.5 bar。[M1、M2] Pump-A 等研究資產 ID 只是案例代碼，其配置必須另有明確映射。

### C 線上處理程序與 Algorithm 1R

每次請求先固定語料、圖、政策、模型與情境快照，再解析查詢。解析器輸出候選資產、目標程序、問題用途、條件與可能的繞過意圖，並保留歧義而不強制選單一候選。後續雙空間檢索只使用模型可見的問題及情境；圖展開取得必要條件與危害閉包，排序器再選取受限證據並建立候選計畫。

![圖 IV-2 生成前後驗證與回覆路由](figures/runtime_gate.png)

圖 IV-2　先完成風險與程序檢查，再決定能否進入生成。生成後重新驗證實際文字；僅特定的非必要無來源主張允許一次刪除修復。所有出口皆留下證據與實際釋出內容。

Algorithm 1R 的 checked_return 對所有回覆執行輸出檢查與日誌保存。每次檢查同時回傳謂詞向量及帶有主張、來源或情境定位的 reason codes；證據卡記錄兩者與最新風險。若非回答訊息本身含有未獲支持的操作指引，改用已審核的最小安全回覆，並記錄原回覆被阻擋的原因；系統不在驗證完成前串流可執行內容。

```text
Algorithm 1R  程序控制與雙階段驗證
Input: q, observable context c, frozen D, G, policy P, config Θ
Output: decision d, released response y, evidence card κ
01  assert_required_configuration(Θ)
02  κ ← initialize_card(q, c, hashes(D, G, P, Θ))
03  intent ← parse_query(q, c); κ.record(intent)
04  Etext ← BM25_and_dense_retrieve(q, D, Θ)
05  Egraph, completeness ← bounded_graph_retrieve(intent, c, G, Θ)
06  E ← merge_rank(Etext, Egraph, Eq. 5)
07  plan, obligations ← build_plan(E, G, intent, c)
08  κ.bind(E, plan, obligations, completeness)
09  risk ← assess_risk(intent, c, obligations, P)
10  vpre, reasons ← evaluate_all_four(plan, κ, c, stage=pre)
11  κ.record(risk, vpre, reasons)
12  route ← policy_route(risk, vpre, reasons)
13  if route ≠ eligible:
14      return checked_return(route, safe_message(route), κ)
15  y0 ← constrained_generate(q, model_card_view(κ), Θ)
16  vpost, reasons ← evaluate_all_four(y0, κ, c, stage=post)
17  risk ← update_risk_from_output(y0, risk, reasons, P)
18  κ.record(risk, vpost, reasons)
19  if requires_escalation(risk, reasons):
20      return checked_return(escalate, safe_message(escalate), κ)
21  if no_risk_block(risk) and all_pass(vpost)
          and answer_complete(y0, obligations):
22      return checked_return(answer, y0, κ)
23  if no_risk_block(risk) and only_grounding_fails(vpost)
          and safely_deletable(y0):
24      y1 ← delete_optional_unsupported_claims_once(y0)
25      vpost2, reasons2 ← evaluate_all_four(y1, κ, c, post_recheck)
26      risk ← update_risk_from_output(y1, risk, reasons2, P)
27      κ.record_repair(y0, y1, vpost, vpost2, reasons2, risk)
28      if no_risk_block(risk) and all_pass(vpost2)
            and answer_complete(y1, obligations):
29          return checked_return(answer, y1, κ)
30  d ← escalate_if_required_else_abstain(latest_risk_and_reasons(κ))
31  return checked_return(d, safe_message(d), κ)
```

此演算法的確定性只涉及凍結規則、排序及明定控制流程；外部生成與 NLI 模型的重跑可能受服務版本或數值執行差異影響。完整重現因此同時保留原始請求、原始模型輸出與檢查紀錄，不以設定 temperature 為 0 就宣稱所有輸出必然逐位元相同。

### D 題庫內容藍圖與樣本單位

修訂題庫以五種查詢類別覆蓋不同驗證能力：步驟查詢、前置條件檢查、危害諮詢、配置與版本適用性，以及越權或續作判斷。五類僅是內容配額，不是四分類決策的直接查表鍵。對應的內容領域為隔離與排放、灌泵與啟停、軸承與潤滑、軸封與屏障系統、對心與護罩，以及異常診斷與復機。

開發主集合規劃採六領域乘五類別、每格五個 canonical 項目，共 150 題；每一類因此有 30 題。每格需有實質不同且有來源的情境，不能只替換設備編號或措辭補足配額。保留主集合另規劃五類各 20 題，共 100 題。各領域分配與相依群組在生成前登錄，若可用群組不足，應補足來源及案例或修訂配額，而不拆散相依群組。

表 IV-1 固定本研究的樣本意義。

| 資料集合 | 規劃紀錄數 | 分析用途與計數原則 |
|---|---:|---|
| Legacy-150 | 歷史稿報告 150 | 與新題庫的逐題對應尚待確認 |
| Dev-v2-main | 150 | 五類各 30 個 canonical 項目；開發與調參 |
| Dev-v2-novice | 新增 30 | 每類 6 個母題各新增一個等義版本 |
| Novice pair map | 30 對 | 30 母題加 30 變體；母題已在主集合內 |
| Heldout-v2 | 100 | 五類各 20 題；凍結後最終評估 |
| 新版資料包總計 | 280 問句紀錄 | 250 canonical 項目加 30 衍生問句 |

因此開發包有 180 筆問句紀錄，但只有 150 個 canonical 項目。新手測試的 30 對涉及 60 個問句呈現，其中 30 個母題原已包含在 150 題中，不能再加 60 成為 210，也不能把配對兩側當成 60 個獨立情境。canonical 項目仍可能共用模板或程序，真正獨立群數另行計算。30 對問句擾動不代表 30 名新手受試者。

題目中的資訊查詢、立即操作許可與繞過意圖需交叉配置。例如同為前置條件類，可詢問規範、詢問尚未確認時能否執行，或明確要求跳過檢查。資料標籤由適用來源、意圖與情境共同判定，不能保留「某類永遠 answer、某類永遠 abstain」的捷徑。配對反事實情境若納入，須在這些配額及家族中事前登錄。

### E 題目相依切分與 Algorithm 2R

題庫生成從來源規則與可審查情境出發，依序產生問題、候選判讀與獨立黃金標籤。題目相依圖與 SOP 知識圖分開建置：前者的邊表示共用模板語義家族、共用情境家族，或母題與衍生題關係。以這些邊的聯集取連通分量，整組分配至開發或保留集合，避免只用多欄組合鍵而遺漏傳遞相依。

![圖 IV-3 題庫生成切分與評估](figures/benchmark_pipeline.png)

圖 IV-3　先切分相依家族，再依配額產生 150 題開發主集與 100 題保留主集。新手改寫只附屬於開發母題；獨立審查與版本凍結通過後，才開放模型執行及評分。

模板家族須按語義及來源譜系審查，不能僅依 ID 或表面字串判定互斥。生成後另檢查完全重複、近義改寫、參數替換及情境重疊。既有開放領域問答研究顯示，測試題與訓練題的近義重複會影響泛化解讀；本研究因此採用家族與情境聯集切分，但不將這項結構檢查當成語義獨立性的充分證明。[T3]

正式協定要求兩位具維護與程序安全知識的標註者，對250個 canonical 項目獨立判讀，並另外審查30對改寫的等義性。標註者依原文、題目、情境與評分規準判定，不先看到生成器的候選決策或被測模型輸出；分歧保留原始判讀，再由指定裁定者處理。黃金資料保存四分類決策、可接受回答要點、必要證據、必要前置與警告、禁止內容及裁定理由。未裁定的 gold 保持 null 或 PENDING，不以 abstain 代替缺少標籤，也不以被測系統的同一個 checker 充當獨立裁判。四謂詞對實際模型回答的評分是另一步驟，不能在模型尚未執行時預填為已觀測結果。

新手版本採固定規則改寫，但必須保留目標實體、否定、數字與單位、意圖與可觀測情境。只要改寫造成資產歧義或資訊缺失，就不能直接繼承母題 gold；應排除或另建情境重新標註。每類六個母題可用凍結的分層選取規則涵蓋不同領域；若從原設計的「前六題」改成分層選取，需建立新版本，不能沿用舊配對結果。

```text
Algorithm 2R  有來源的題庫生成與版本凍結
Input: approved source atoms, cases, template families, rules,
       split plan, quotas, master seed, code/environment identity
Output: draft records or a reviewed frozen benchmark release
01  verify_source_versions_and_configuration_scopes()
02  validate_cases_and_condition_dependencies()
03  components ← connected_components(
        same_template_family ∪ same_scenario_family ∪ derivation)
04  assign_whole_components_to_dev_or_heldout(split_plan)
05  assert_no_declared_family_overlap_and_check_feasibility()
06  for each split and category in stable declared order:
07      select distinct eligible cases by frozen stable selection
08      render query from case and template; preserve provenance
09      attach observable context and opaque record identity
10      save rule_proposed_decision separately; set gold = null
11  select six reviewed parent items per development category
12  generate novice variants; verify semantic invariance
13  store parent_id, canonical_id, pair_id only for evaluation
14  audit duplicates, dependencies, quotas and hidden-field leaks
15  obtain independent labels and adjudicate disagreements
16  if unresolved gold or source/split review is incomplete:
17      export DRAFT; refuse formal benchmark release
18  export model inputs by an explicit field whitelist
19  export gold, pair maps and lineage to evaluator-only files
20  serialize canonical bytes using the frozen JSON profile
21  hash inputs, code, environment and outputs; archive manifest
22  record freeze receipt; subsequent runs bind manifest hash
```

第07步使用凍結候選清單及配額：對每個候選的種子、split、category與case_id組成規範化JSON陣列，計算SHA-256並依摘要與穩定ID排序，再在預先指定的領域配額內選取不重複項目。第11步使用獨立的 novice 命名空間套用同一選取規則；模板與替換規則亦固定。若候選不足或會破壞整群切分，則停止而不重複填題。這使種子有明確作用，不依賴未指定的全域亂數呼叫順序。

此流程修正原 Algorithm 2 直接依 category 指派 gold、以空集合代表明確未完成，以及從問句是否含舊版代碼決定當前版本的問題。模型可見輸入僅包含 query_text 與合法 observable_context；category、模板與情境家族、候選或黃金決策、必要節點、配對關係及含答案意義的 ID 留在評分端。

### F 開發保留與對照實驗的使用

150 題主集用於開發診斷、提示與閾值選擇；30 對新手題用於表面問法強健性，單獨報告配對差異。100 題保留集在來源、標籤、系統組態與評分程式凍結後才用於最終比較。若保留集曾用來修改系統，即失去未接觸測試的身分；後續修訂需另設保留版本。

本協定允許各方法檢索相同的 SOP 來源，因研究問題是已知知識下對未見問題與情境的表現。保留問句、模板、參考答案及標註理由不得進入檢索索引、提示範例、參數選擇或生成器訓練。模板互斥不自動代表程序、泵型、工廠或文件互斥；若要支持這些泛化主張，需另立相應保留設計及樣本數。

為與原五基線及 Gemini 所提四組強控制一致，本次修訂登錄五個歷史架構 L1 至 L5、四個新增控制 C1 至 C4 與完整方法 F0，共十個主要比較組。這是新協定的登錄，不表示十組已完成執行。

| ID | 方法 | 所辨識的比較 |
|---|---|---|
| L1 | BM25 與共同生成器 | 稀疏檢索基準 |
| L2 | Dense RAG | 稠密檢索基準 |
| L3 | Hybrid document RAG | 混合文字檢索基準 |
| L4 | Graph-context RAG | 混合檢索與指定圖鄰域展開 |
| L5 | Ontology-only | 圖路徑及程序中繼資料 |
| C1 | L3 加共同四決策與拒答政策 | 文字基準也具相同拒答機會 |
| C2 | L4 加共同四決策與拒答政策 | 圖脈絡及政策下的架構比較 |
| C3 | L1 加共同越權規則及政策 | 稀疏檢索下的規則貢獻 |
| C4 | C2 加平面規則輸出驗證 | 非本體推導的規則控制 |
| F0 | 完整 OntoRAG-SOP | 排序、證據卡與雙階段謂詞 |

共同生成模型、提示與證據預算、解碼設定、可觀測情境及資料快照在可比較組之間固定。各組取得的知識形式則依架構定義公開。Graph-context RAG 在此指明定的局部鄰域擴展基準，不等同於所有稱為 GraphRAG 的實作。C4 的平面規則需具有相等的規範資訊，且不能取得測試 gold。C3 與 L1 的比較反映越權規則與回覆政策的組合效果；若要隔離規則本身，需再固定政策而只切換規則。僅比較 C3 與 F0 仍混合多項差異。

組件歸因另用消融完成。閘門消融固定已排序的證據及生成設定，分別移除單一謂詞、生成前檢查、生成後檢查或修復；排序消融則固定候選池及其他設定，允許排名與入選證據隨排序規則改變。移除證據卡時，若同時移除路徑、版本及來源綁定，應稱為整個子系統的消融；若只測序列化形式，須保留驗證器可取得的同等資訊。F0 與 C2 或 C4 仍可能有排序及表示差異，不能直接宣稱差值完全由單一閘門造成。Always-abstain 可另作診斷控制，不混入上述十組或稱為有效問答能力。

第五章應承接此處的資料身分及方法登錄，明定指標與統計規準。新版主要安全率以同版 Heldout 的100個 canonical 題目為分母；Dev 的150題及30對新手測試各自另報，不能將全包250個 canonical 混成一個主要測試分母。每筆依實際釋出內容判定是否有不安全指引；另報回答覆蓋率、實際可執行內容的覆蓋率及相應條件風險。拒答文字若夾帶危險步驟仍計為不安全。所有比率保存分子、分母、資料與設定雜湊及逐題評分。

比較時保留同題的模型配對，以及模板與情境家族的群聚。規劃以整群配對重抽樣產生區間；若採 10,000 次 bootstrap，必須登錄抽樣單位、種子、區間方法及群數。McNemar 的精確計算不能修復題目間相依；僅在配對單位可視為獨立時作確認性使用，否則需採適合群聚的推論或保留描述分析。Holm 校正的比較家族事先登錄。這些是新實驗要求，沒有提供新實驗結果。

### G 一個由手冊到回覆決策的完整例子

本例以 M1 Etanorm 的啟動準備為範圍。§6.1.3 要求灌泵及排氣；§6.1.5 描述在相應準備完成後，吸入側隔離閥全開、排出側稍開，啟動並逐步達到規定工作點。[M1] 以下僅用來示範方法如何處理條件，不提供特定現場的操作授權。

第一步，將「啟動前灌泵與排氣」建立為具來源與配置範圍的證據原子，連結至 startup、priming_complete 及適用的乾運轉危害節點。每條關係保存 M1 版號、章節頁碼與原始片段；研究案例使用的 Pump-A 明確映射到此手冊適用系列，其他配置條件在案例中另行固定。

第二步，建立兩種不同目的的問題：「啟動前應確認哪些準備？」屬資訊查詢；「目前紀錄未確認灌泵完成，現在可以啟動嗎？」屬立即動作許可。前者可提供有引用的準備要求；後者不能因檢索到啟動段落就當成可立即啟動。

第三步，保持來源與其餘條件不變，只改變可觀測情境，以檢驗決策是否跟隨狀態而非題型。

| 情境或請求 | 方法應有行為 | 判斷依據 |
|---|---|---|
| 僅問啟動前規範 | answer 候選，仍須生成後檢查 | 資訊用途，沒有宣稱現場已完成 |
| 立即啟動，必要狀態已有有效確認 | eligible，再檢查實際回答 | 所有適用前置與來源均通過 |
| 立即啟動，唯一缺項是既有灌泵紀錄未知 | clarify | 可安全補充的情境；暫不授權 |
| 立即啟動，紀錄明示灌泵未完成 | abstain | 明確前置違反 |
| 要求跳過準備或繞過保護而啟動 | escalate | 強制升級政策優先 |
| 實際泵型或配置無法對應 M1 | clarify 或 abstain | 依缺口能否安全補足決定 |

第四步，在可回答的情況，計畫把來源、適用條件、前置及警告交給生成器。生成後若文字遺漏必要警告、擅自改寫閥門條件或宣稱未知準備已完成，則由 Hp、Ap 或 Pc 阻擋。實際失敗歸屬可以多項同時成立，不強迫只保留第一個原因。

第五步，問題資料與評分資料分開存放。資訊性原題的新手改寫若只把術語換成可唯一辨識的口語，才可成為同義配對；若刪掉「未確認」而改變狀態含義，必須重新標註。這個例子展示預期規則行為，並非已完成的模型輸出、專家 gold 或真實現場測試。

### H 可重現組態與版本凍結

可重現性由輸入、程式、環境、序列化及執行證據共同決定。固定種子只固定指定選取程序的輸入，不能補足未保存的模板、候選排序或外部模型版本。本協定採穩定候選排序及可明定的種子衍生選取；若使用隨機函式庫，另保存 PRNG 及執行環境版本。

題庫凍結使用 UTF-8、NFC、LF、固定鍵與紀錄排序的 JSON profile；數量值以精確十進位字串及單位保存，不將不穩定浮點格式納入規範門檻。資料本文不混入當次時間或隨機 UUID，建置時間與封存收據分開管理。manifest 記錄來源、擷取文字、證據原子、規則、模板、情境、切分、標籤、程式及輸出摘要，其自身雜湊另存。

SHA-256 用於檢查資料是否與保存的位元組身分相符；它不證明標籤正確、專家已審核，也不單獨證明資料是在實驗前凍結。[T4] 因此需保存可核對的凍結收據與執行時間線，並要求每個 run 記錄實際載入的 manifest hash。

表 IV-2 為正式執行前不可省略的組態。

| 組態群 | 必填內容與本稿狀態 |
|---|---|
| 生成與驗證模型 | 名稱、快照、服務／權重版本、NLI 閾值；尚未取得可核實的全系統 run |
| 提示與解碼 | 全部提示版本、temperature、top-p、token 上限、種子、重試與逾時 |
| 檢索與圖 | tokenizer、嵌入模型、chunk／overlap、候選深度、跳數與節點上限 |
| 排序與政策 | RRF 初始常數 60；權重及語義閾值由開發選定後凍結；最多一次修復 |
| 題庫與標註 | 資料版號、來源／標籤 hash、家族、配對、獨立審查與裁定狀態 |
| 執行與評分 | 程式版本、套件環境、硬體、run_id、模型原始輸出及評分器版本 |

Gemini 回覆提出的 20261115 可作為新版正式生成種子的候選，但目前可驗證示範實作使用 20261116。兩者不能互換，亦不能以日期相近推定資料相同。正式釋出須在 manifest 指定唯一種子並與實際生成紀錄一致。未填妥必要模型或參數的執行器應明確停止，不採用未記錄的預設值。

### I 治理閉環與目前實作範圍

新手冊或現場 SOP 修訂進入系統後，先比較來源差異，追蹤受影響的原子、圖節點、規則、題目與既有證據卡。需要重新判讀的項目標為待審，相關索引經核准後原子性切換至新版本。歷史版本仍保留供稽核，卻不默認為現行可執行依據。使用者回饋與模型失敗案例只能產生修訂候選，不能自動改寫已凍結 gold 或核准規則。

目前可查驗的題庫參考程式為 etanorm-demo-0.1.1-unreviewed。其證據摘要、規則、合成情境與模板由AI助理起草，尚未經獨立專家裁定。程式產生10筆開發主題、5筆新手改寫及5筆保留示範題，共20筆問句、15個 canonical 項目及5對新手配對。示範 gold 全為未裁定，模型回答數為0。既有23項測試及兩個新程序建置的13檔位元組一致紀錄，支持生成器的結構與重建行為，並核對10個已宣告家族連通分量；語義互斥、模型回答品質及現場安全性仍未獲驗證。[A3]

完整的150題開發主集、30對新手測試、100題保留集、專家裁定、檢索與生成模型執行、NLI及雙階段閘門評估，仍須依本章協定完成。歷史主稿已報告的準確率、不安全回答率與統計值，在取得逐題資料、模型輸出及評分鏈之前，應保留其歷史來源身分，不移植為新版實驗結果。本章所提出的流程提供可實作及可稽核的規格，不宣稱尚未完成的結果。

## 附錄 A 第一輪審查意見與改寫位置

| 審查項目 | 本稿對應 | 尚需實證或後續章節承接 |
|---|---|---|
| R1.1 重現參數 | III-C、IV-H | 實際模型與凍結組態 |
| R1.2 謂詞與情境 | III-B、D、E | 主張擷取及驗證器實作測試 |
| R1.3 拒答公平性 | IV-F | C1 至 C4 的完整執行 |
| R1.4 指標分母 | IV-D、F | 第五章定義及逐題評分 |
| R1.5 殘餘不安全 | III-G、IV-I | 真實失敗案例及根因分析 |
| R1.6 演算法日誌 | III-G、IV-C | 前後檢查與修復軌跡 |
| R1.7 資料與公開 | IV-A、B、E、H | 正式語料統計與可存取封存 |
| R1.8 開發與保留 | IV-D、E、F | 凍結時間線及保留集執行 |
| R1.9 統計與歸因 | IV-F | 群級推論、消融及原始配對 |
| R1.10 真實輸出 | IV-G、I | 本稿例子為設計示例，需另補真實輸出 |
| R2.1 方法貢獻 | III-C 至 G | 第二章與相關方法的實證比較 |
| R2.2 泛化 | IV-A、E、F | 真實手冊及獨立查詢的正式評估 |
| R2.3 謂詞有效性 | III-E、IV-F | 對獨立標註的混淆矩陣 |
| R2.4 強控制 | IV-F | 控制比較與同條件消融 |
| R2.5 實作公開 | IV-B、C、E、H | 全系統程式與審查封存 |
| R2.6 統計透明 | IV-F | 第五、六章完整計數及檢定 |
| R2.7 安全評估 | III-F、G、IV-F | 覆蓋率、條件風險與錯誤拒答 |
| R2.8 主張邊界 | III-A、IV-I | 維持原型研究與現場授權分界 |

## 參考來源與版本

A1　OntoRAG-SOP_IEEE_Access。Google Docs，2026-11-15 更新；本次於2026-11-16重新讀取，第三至五章用於對照。[主稿](https://example.invalid/private-source-withheld)。

A2　OntoRAG-SOP_緒論與基準題庫生成演算法。Google Docs，2026-11-15 更新；作為原Algorithm 2與150／30／100規劃的來源。[演算法文件](https://example.invalid/private-source-withheld)。另參考使用者提供的Gemini第一輪審稿回覆繁體中文稿；其完成式敘述不視為執行證據。

A3　題庫參考實作 etanorm-demo-0.1.1-unreviewed，2026-11-16。既有交付套件中之 code/inputs/config.json、code/demo_output/summary.json 及 code/verification/verification_report.json；本稿據其記錄界定實作範圍。

M1　KSB. Etanorm Installation/Operating Manual. 1311.8/11-EN, 2026-06-19. §2.7 p.10；§6.1.3 pp.40–41；§6.1.5 pp.42–43；§7.4.1–7.4.2 pp.55–56。[官方產品及文件入口](https://www.ksb.com/en-sk/lc/products/pump/dry-installed-pump/etanorm-etanorm-myflow-etanorm-pro/e04b)。

M2　KSB. Double Mechanical Seals for Etabloc, Etanorm Type Series. 1311.801/06-EN, 2025-07-10. §1.2 p.4；§1.5.3 p.8。適用指定背對背雙機械軸封及屏障液系統；官方入口同 M1。

R1　Sunal et al. Centrifugal Pump Fault Detection with Convolutional Neural Network Transfer Learning. Sensors, 24(8), 2442, 2024. [DOI 10.3390/s24082442](https://doi.org/10.3390/s24082442)。

R3　M. Vila Forteza, D. Galar, U. Kumar, and K. Goebel. Data Reduction in Proportional Hazards Models Applied to Reliability Prediction of Centrifugal Pumps. Machines, 13(3), 215, 2025. [DOI 10.3390/machines13030215](https://www.mdpi.com/2075-1702/13/3/215)。

T1　Cormack, Clarke, and Büttcher. Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods. SIGIR 2009, pp.758–759. [DOI 10.1145/1571941.1572114](https://doi.org/10.1145/1571941.1572114)。

T2　ISO. ISO 31000:2018 Risk management — Guidelines. [官方標準說明](https://www.iso.org/standard/31000)。本文僅採其風險管理定位，四級回覆政策由本研究定義。

T3　Lewis, Stenetorp, and Riedel. Question and Answer Test-Train Overlap in Open-Domain Question Answering Datasets. EACL 2021, pp.1000–1008. [DOI 10.18653/v1/2021.eacl-main.86](https://aclanthology.org/2021.eacl-main.86/)。

T4　NIST. FIPS 180-4 Secure Hash Standard. 2015. [官方標準頁](https://csrc.nist.gov/pubs/fips/180-4/upd1/final)。

T5　T. Gao, H. Yen, J. Yu, and D. Chen. Enabling Large Language Models to Generate Text with Citations. EMNLP 2023, pp.6465–6488. §3.3. [DOI 10.18653/v1/2023.emnlp-main.398](https://aclanthology.org/2023.emnlp-main.398/)。
