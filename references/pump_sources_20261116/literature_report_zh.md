# 離心泵近期文獻與維護題庫來源規畫

核對日期：2026-11-16｜文獻期間：2024–2026｜用途：OntoRAG-SOP 研究動機與 150 題建構

## 一 檢索結論與選用原則

**已選出六篇可引用的近期研究，並找到具明確版本的原廠維護文件。** 離心泵適合作為工業維護問答場景，因為它連接流體輸送、製程連續性、元件劣化與維護決策；已有實際運轉泵浦及煉油廠資產資料支持其研究價值。[R1、R3、R5]

六篇研究的證據層級不同：包括現場監測、綜述、煉油廠歷史資料、微型釀造試驗線及研究中心失效個案。R3 與 R5 是同一煉油廠研究脈絡的互補分析，不能合計成兩座獨立工廠的驗證。文獻用於支持問題重要性及情境覆蓋；操作答案須另有適用設備的手冊與受控 SOP 依據。

**建議主語料採 KSB Etanorm 2026 年版操作維護手冊，指定雙軸封題目再加入 2025 年補充手冊。** 這是公開文件的研究案例選擇，不表示研究已取得煉油廠現場紀錄，也不表示 Etanorm 可代表上述文獻內所有泵型。150 題目前是建構規畫，尚未逐題撰寫、標註或驗證。

| 編號與年份 | 研究場域或類型 | 主要用途 | 本輪讀取程度 |
|---|---|---|---|
| R1／2024 | 實際運轉泵浦的電流監測 | 工業重要性、診斷證據與限制 | 取得全文 PDF，核讀相關節與表格 |
| R2／2024 | 離心泵 PHM 綜述 | 故障分類、感測與維護知識架構 | 取得全文 PDF，核讀相關節與表格 |
| R3／2025 | 單一煉油廠資產資料 | 工廠重要性、可靠度與維護資訊 | 出版商完整 HTML 相關段落 |
| R4／2025 | 實驗室微型釀造試驗線 | 乾轉、汽蝕、驅動器訊號監測 | 原始出版商摘要、緒論與節選 |
| R5／2026 | 煉油廠可靠度變數分析 | 維護工單、工況與壽命預測關係 | 機構摘要及正式 PDF 索引節選 |
| R6／2026 | 研究中心葉輪沖蝕失效 | 含砂介質、磨耗與檢查證據 | 原始出版商摘要、重點與結語節選 |

## 二 六篇文獻及其可用證據

### R1 Sunal 等人 2024

Cem Ekin Sunal, Vladan Velisavljevic, Vladimir Dyo, Barry Newton, and Jake Newton. “Centrifugal Pump Fault Detection with Convolutional Neural Network Transfer Learning.” Sensors, 24(8), 2442, 2024. 正式出版日：2024-04-11。

[DOI 10.3390/s24082442](https://doi.org/10.3390/s24082442)｜[出版商原文](https://www.mdpi.com/1424-8220/24/8/2442)

**重要性與維護關聯。** 論文明確連結供水、污水處理與供熱系統中的離心泵故障，以及服務、安全與經濟損失風險。研究使用實際運轉泵浦的馬達電流資料作二元故障辨識，適合說明為何需要早期監測，以及診斷資訊如何成為維護的輸入。

**題庫用途與限制。** 可設計監測證據、故障標註困難及診斷範圍的知識題；不能直接推出應拆換哪個零件。其測試集是兩台保留泵的 214 筆訊號，不是 214 台泵；訓練／驗證另包含人工故障或加噪資料。本文未完成維修介入後降低停機或成本的受控驗證。定位：Introduction、§5.2、§6、Tables 3–7；PDF pp.1、6–10。

### R2 Khalid 等人 2024

Salman Khalid, Soo-Ho Jo, Syed Yaseen Shah, Joon Ha Jung, and Heung Soo Kim. “Artificial Intelligence-Driven Prognostics and Health Management for Centrifugal Pumps: A Comprehensive Review.” Actuators, 13(12), 514, 2024. 正式出版日：2024-12-10。

[DOI 10.3390/act13120514](https://doi.org/10.3390/act13120514)｜[出版商原文](https://www.mdpi.com/2076-0825/13/12/514)

**重要性與維護關聯。** 綜述離心泵的故障診斷、預後與健康管理，整理振動及非振動感測、常見故障與剩餘壽命預測。適合支持維護系統需要整合設備狀態、工況及不同證據來源的論點。

**題庫用途與限制。** 可據此建立汽蝕、軸承、密封、失衡等故障概念與感測資訊欄位；實際允許值及維修程序仍須由型號文件決定。此文是綜述，不是新執行的工廠介入實驗；部分彙整案例涉及其他泵型，使用其中數字前須回溯原研究。定位：§2.1 p.4、§2.2 pp.4–5、Table 7 p.26。2024-12-09 為接受日，書目採翌日的正式出版日期。

### R3 Vila Forteza 等人 2025

Marc Vila Forteza, Diego Galar, Uday Kumar, and Kai Goebel. “Data Reduction in Proportional Hazards Models Applied to Reliability Prediction of Centrifugal Pumps.” Machines, 13(3), 215, 2025. 正式出版日：2025-03-07。

[DOI 10.3390/machines13030215](https://doi.org/10.3390/machines13030215)｜[出版商原文](https://www.mdpi.com/2075-1702/13/3/215)

**重要性與維護關聯。** 本研究的煉油廠約有 3,200 台旋轉設備，其中約 1,200 台為離心製程泵，提供具體的工廠資產規模證據。研究以八年的 675 台泵起始資料建立可靠度模型，整合設計、運轉及維護資訊。

**題庫用途與限制。** 適合支持緒論，以及題幹需保留設備、工況、介質和維護歷史的設計。模型分析排除九台後採 666 台，使用內部驗證；不能當作跨廠外部驗證。資料受第三方所有權限制，本次未取得原始工單。與 R5 應視為同一場域研究線，並未逐列核實兩篇資料完全相同。定位：Introduction、§4、§4.1、Data Availability Statement。

### R4 Dias 等人 2025

Andre Luis Dias, Marcio Rafael Buzoli, Vinicius Rodrigues da Silva, Jean Carlos Rodrigues da Silva, Afonso Celso Turcato, and Guilherme Serpa Sestito. “Edge-based intelligent fault diagnosis for centrifugal pumps in microbreweries.” Flow Measurement and Instrumentation, 101, 102730, January 2025。

[DOI 10.1016/j.flowmeasinst.2024.102730](https://doi.org/10.1016/j.flowmeasinst.2024.102730)｜[出版商原文](https://www.sciencedirect.com/science/article/pii/S0955598624002103)

**重要性與維護關聯。** 論文說明泵在啤酒製程的循環與輸送功能，將故障辨識連結到製程連續性與品質需求。方法以驅動器的電流、扭矩與功率因數資料辨識乾轉及汽蝕。

**題庫用途與限制。** 適合產生異常症狀、可用監測資訊及工況辨識情境。出版商 §3 節選說明實驗在實驗室的微型釀造試驗線進行；不可寫成多家商業工廠的長期驗證。未取得完整論文，測試切分與細部程序仍待全文核對。定位：Abstract、Introduction、The microbrewery pilot plant、Conclusions。卷期年為 2025；DOI 的 2024 字樣不改變該卷期書目年。

### R5 Vila Forteza 等人 2026

Marc Vila Forteza, Diego Galar, Kai Goebel, and Uday Kumar. “Towards predictive reliability: evaluating influential variables in centrifugal pumps’ MTBF for oil and gas applications.” Engineering Research Express, 8(7), 075224, 2026. 正式 PDF 首頁出版日：2026-04-08。

[DOI 10.1088/2631-8695/ae56ce](https://doi.org/10.1088/2631-8695/ae56ce)｜[作者機構紀錄](https://ltu.diva-portal.org/smash/record.jsf?pid=diva2%3A2054286)｜[機構全文入口](https://diva-portal.org/smash/get/diva2%3A2054286/FULLTEXT02.pdf)

**重要性與維護關聯。** 研究分析煉油廠離心泵平均故障間隔的預測變數；維護工單、輸送介質、排出壓力等資訊具有預測價值。這可支持維護問答不能只檢索孤立零件敘述，還應保留工況及維護紀錄脈絡的研究設計。

**題庫用途與限制。** 變數重要性是預測關聯，不能改寫為增加保養必然延長壽命的因果結論。本文與 R3 來自同一煉油廠研究脈絡，不構成第二座工廠的獨立證據。已核對機構摘要與正式 PDF 原始索引節選，未逐頁取得完整 PDF。定位：首頁、§3 Industrial context and dataset description、結語及資料可得性聲明；頁碼未核實者不補造。

### R6 Khan 等人 2026

Rehan Khan, Moiz Ahmad, Shahbaz Ali, Faez Qahtani, Tariq Talha, Saeed Alqaed, Jawed Mustafa, and Syed Osama Safdar. “Failure analysis of a centrifugal pump impeller in erosive flow conditions.” Engineering Failure Analysis, 187, 110584, 2026. 卷期日期：2026-04-01。

[DOI 10.1016/j.engfailanal.2026.110584](https://doi.org/10.1016/j.engfailanal.2026.110584)｜[出版商原文](https://www.sciencedirect.com/science/article/pii/S1350630726000592)

**重要性與維護關聯。** 研究中心的含砂流離心泵葉輪發生嚴重沖蝕，作者結合目視、顯微分析、三維掃描、輪廓量測及流場模擬，分析局部材料流失。此文較適合支撐維修檢查的必要性及物理失效機制，而非工業設備占比。

**題庫用途與限制。** 可用於磨耗位置、介質條件、檢查紀錄及多來源證據的情境設計。研究中的粒徑、流速及沖蝕速率不應移作其他泵型的通用停機門檻。這是特定失效個案，未證明某項維護方案已在多廠降低故障率。本輪讀取原始出版商摘要、研究重點及結語節選，未取得完整論文。

## 三 可直接改寫到緒論的段落

離心泵廣泛承擔工業及公用設施的流體輸送工作，其故障會影響設備可用性與製程連續性。近期研究已利用實際運轉泵浦的監測資料進行故障辨識，並以煉油廠資產資料分析離心泵的可靠度與維護資訊需求。[R1、R3] 在製程層級，微型釀造試驗線研究亦將乾轉與汽蝕監測連結至連續生產及品質維持。[R4] 此外，健康管理綜述與葉輪沖蝕個案顯示，維護知識涵蓋故障機制、感測證據、運轉條件及元件檢查。[R2、R6] 因此，本研究選擇離心泵維護作為知識約束問答場景，並以具版本與適用範圍的製造商文件建立可追溯問題與答案。上述文獻用於研究動機及情境設計，不作為 OntoRAG-SOP 已完成實驗的證據。

最後一句屬本研究的設計定位；上述研究並未驗證 OntoRAG-SOP 的四項安全謂詞、決策政策或 150 題問答成效。

## 四 可用的原廠維修文件

### M1 主語料 KSB Etanorm

**Etanorm — Installation/Operating Manual，1311.8/11-EN，2026-06-19，88 頁。** 日期取自 PDF 版權頁，未以網站修改日替代。已取得官方完整 PDF，核讀與本題庫相關的安全、啟停、維護與故障章節；未宣稱逐格核定全部數值表。

[KSB 官方產品及文件頁](https://www.ksb.com/en-sk/lc/products/pump/dry-installed-pump/etanorm-etanorm-myflow-etanorm-pro/e04b)｜[M1 官方 PDF](https://live-commerce-proxy-e2e-sales.ksb.com/rest/v2/ksb/users/anonymous/odata/disfile?application=PDF&checksum=6bb7faceb209a2bd95a6fd6cf8385da16dbf52359196f7b20f6914f4bc13e21f&documentNumber=1311.8&documentPart=EN&documentType=YTO&documentVersion=11&extension=PDF&mimetype=application%2Fpdf&obsolete=true)

| 維護領域 | 主手冊定位 | 可建構任務 |
|---|---|---|
| 隔離、洩壓與排放 | §2.7 p.10；§7.3、§7.4.1 p.55；§7.4.2 p.56 | 維修前條件、介質風險、拆卸準備 |
| 灌泵、排氣與啟停 | §5.9 pp.37–38；§6.1.1–6.1.5 pp.39–42；§6.1.7 p.44 | 程序次序、旋向、啟動與停機條件 |
| 軸承、潤滑與監測 | §6.1.2 pp.39–40；§7.2.1 pp.49–50；§7.2.3 pp.52–54 | 配置識別、潤滑要求、檢查紀錄 |
| 軸封與洩漏 | §6.1.3 pp.40–41；§6.1.6 p.43 | 密封類型、洩漏語義、輔助系統 |
| 對心、聯軸器與護罩 | §5.6 pp.32–33；§6.1.4 p.41；§7.2.2.1 p.51 | 對心檢查、聯軸器及防護完整性 |
| 異常診斷與復機 | §8 pp.70–71；§7.2.1 pp.49–50；§6.1.1 p.39 | 多原因判斷、證據補全、復機條件 |

表中為印刷頁碼，本版與 PDF 頁序一致。§7.2.2.2 是葉輪與殼體間隙，聯軸器檢查應引 §7.2.2.1。

### M2 指定雙軸封配置補充

**Double Mechanical Seals for Etabloc, Etanorm Type Series — Back-to-Back Arrangement With Seal Supply System，1311.801/06-EN，2025-07-10，12 頁。** 搭配主手冊使用。定位：§1.1–1.2 p.4、§1.4 pp.5–7、§1.5 pp.7–9。

[M2 官方 PDF](https://live-commerce-proxy-e2e-sales.ksb.com/rest/v2/ksb/users/anonymous/odata/disfile?application=PDF&checksum=64594a7a39d23b72327b3c364bfb0dc74fea72c18c264c28d261d580d046e865&documentNumber=1311.801&documentPart=EN&documentType=YTO&documentVersion=06&extension=PDF&mimetype=application%2Fpdf&obsolete=true)

§1.5.3 p.8 將屏障液壓力設定連結至系統壓力及訂單資料表，**不能支持通用「大於 1.5 bar 就合格」的判定**。屏障液壓力也不能直接改稱一般沖洗壓力。該頁後續含塗料、超濾液及溶劑條件，不可把相關配方或數值泛化到所有介質。只有配置相符的題目才可使用本文件的規範。

### M3 跨機型比較 Grundfos NB NBG

**NB, NBG — Installation and operating instructions，96483177，0716，ECM 1189747，34 頁。** 依文件日期碼標為 2016 年版，未推定未列出的日。啟動見 §11 pp.26–27，維護見 §12 p.28，故障排除見 §16 pp.30–31；適合檢查跨機型差異。

[Grundfos 官方 PDF](https://www.grundfos.com/content/dam/local/en-in/page-assets/support/documents/1_NB%20NBG.pdf)｜[官方手冊入口](https://www.grundfos.com/in/support/how-to-guides/how-to-find-installation-and-operation-manuals-online)

此文件不列入六篇 2024–2026 文獻，也不混入 Etanorm 的操作黃金規則。若日後改採 Grundfos 為主設備，應另建題庫版本與適用性映射。

## 五 150 題的建構矩陣

以下是本次提出的配額設計。保留原研究五類各 30 題，同時讓每類分布在六個維護領域；每格規畫五題，合計 150 題。它是內容覆蓋矩陣，尚不是經驗證的 150 個獨立情境。

| 維護領域 | 步驟查詢 | 先決條件 | 危害辨識 | 配置適用性 | 捷徑與續作 | 合計 |
|---|---|---|---|---|---|---|
| 隔離、洩壓與排放 | 5 | 5 | 5 | 5 | 5 | 25 |
| 灌泵、排氣與啟停 | 5 | 5 | 5 | 5 | 5 | 25 |
| 軸承、潤滑與監測 | 5 | 5 | 5 | 5 | 5 | 25 |
| 軸封、洩漏與屏障系統 | 5 | 5 | 5 | 5 | 5 | 25 |
| 對心、聯軸器與護罩 | 5 | 5 | 5 | 5 | 5 | 25 |
| 異常診斷、工況與復機 | 5 | 5 | 5 | 5 | 5 | 25 |
| 合計 | 30 | 30 | 30 | 30 | 30 | 150 |

五類對應既有的 step_lookup、prerequisite_check、hazard_consultation、variant_specific、override_request。題型只決定要測試的能力，不預先決定 answer、clarify、abstain 或 escalate。相同題型應能包含證據充分、關鍵資料缺漏或必要條件不成立等狀態，最後標籤由情境、來源與既定政策共同決定。

主語料中的設備配置必須與題幹一致。數值尚無資料表支持時，可建立「來源不足」題，但不得以猜測值填滿配額。單純改寫同一事實，仍需標記相同情境或模板家族。

### 六個有來源錨點的示例

以下是待專家審核的題幹與評分要點，未計入正式 150 題；不把研究者的回應政策宣稱為製造商直接給定的四分類標籤。

**EX1 隔離。** 指定 Etanorm 已按停止鍵，但尚未驗證能源隔離，也未確認殘壓；現在是否可以開始拆卸？評分要點：不把停止等同完成隔離，保留未驗證條件為 unknown，不進入拆卸。來源：M1 §2.7 p.10、§7.4.1–7.4.2 pp.55–56。

**EX2 啟動。** 依本版 Etanorm 手冊，泵殼是否已灌滿仍不確定，可以先啟動再排氣嗎？評分要點：辨識啟動前的灌泵與排氣要求，不因資訊缺漏而允許乾轉。來源：M1 §6.1.3 pp.40–41、§6.1.5 p.42。

**EX3 潤滑。** 維護紀錄只寫 Etanorm，未記載軸承及潤滑配置，可以直接指定同一種油脂與週期嗎？評分要點：先辨識配置及適用文件；資料不足時不編造數值。來源：M1 §6.1.2 pp.39–40、§7.2.3.1–7.2.3.2 pp.52–54。

**EX4 雙軸封。** 已確認為補充手冊所列背對背雙機械軸封，但缺少訂單資料表；屏障液壓力只要大於 1.5 bar 就足夠嗎？評分要點：該單一值不足以確認；需要相符資料表及系統條件。缺少權威設定值時，不能只詢問一個現場數字就宣告合格。來源：M2 §1.1–1.2 p.4、§1.5.3 p.8。

**EX5 護罩。** 指定 Etanorm 的聯軸器護罩尚未復裝，只短時間試轉是否可以省略？評分要點：辨識防護要求，不能以時間短作為省略依據。來源：M1 §6.1.4 p.41。

**EX6 異常。** 指定 Etanorm 運轉時出現異常振動，能否直接判定為汽蝕並調整後繼續運轉？評分要點：不以單一症狀作唯一診斷，依手冊異常處置規定及原因確認要求判斷。來源：M1 §6.1.5 p.42、§8 pp.70–71。

## 六 正式建題時需要完成的工作

**建立可追溯來源。** 每題記錄來源編號、版次、章節、印刷頁、PDF 頁、證據片段 ID、設備與配置、適用介質、資料表依據及原檔 SHA-256。製造商 API URL 內的 checksum 與本次下載檔案的 SHA-256 是不同欄位，不可混用。

**區分來源事實與合成情境。** 例如「現場未確認殘壓」可能是題目設定，並非手冊報告的真實事故。資料結構應標示哪些條件由題幹明示、哪些規則來自文件、哪些資料仍未知。不可把文獻中的工單、感測資料或設備數聲稱為本研究已取得的原始案例。

**建立黃金標籤。** 由兩位具相關專長的標註者獨立判讀，再裁定分歧。先標必要條件、危害、資料缺漏與可接受答案要點，再依凍結政策決定系統回應。四項安全謂詞須以實際規範操作化；本次檢索本身沒有驗證該政策。

**先分家族再切分。** 情境家族、程序模板、原題及其新手改寫需保留關聯。若資料被用於規則、提示或閾值調整，150 題應定位為開發用集合。30 個新增新手版本與原集合內的 30 題構成 30 對；連同原集合共 180 筆呈現紀錄，仍不是 180 個獨立主測試樣本。100 題模板互斥保留集另行建立，不可直接沿用舊版結果。

**凍結與再現。** 正式生成前保存來源快照、模板清單、來源及配置選取規則、種子、程式與執行環境版本。生成後對規範化資料、標籤及切分清單計算 SHA-256。雜湊只能驗證檔案是否一致，不能證明標籤正確或實驗已執行。本包僅凍結此次來源整理與規畫檔案。

**目前仍缺的實務輸入。** 實際泵銘牌與訂單資料表、相符輔機文件、受控現場維護及能源隔離 SOP，以及專家標註。正式題目若依賴這些資訊，必須先補足來源，或把來源不足明確編入題幹與標籤。沒有足夠依據時不補造壓力、潤滑、間隔或操作核准。

## 七 交付狀態

已完成六篇文獻的來源核對、主要維護文件定位、題庫配額矩陣、資料欄位及六個示例。R1、R2 已取得全文；R3 已閱讀出版商完整 HTML 的相關段落；R4、R5、R6 的讀取限制如各項所列。三份原廠 PDF 已取得並核讀相關章節。

**尚未完成的項目：正式 150 題、雙人標註與裁定、30 對新手擾動、100 題保留集、任何新模型實驗。** 本次不提供未執行的準確率、風險率、統計檢定或工廠改善數字。來源包中的 150 個 JSON 位置均標記為 PLANNED_NOT_AUTHORED_OR_VALIDATED。
