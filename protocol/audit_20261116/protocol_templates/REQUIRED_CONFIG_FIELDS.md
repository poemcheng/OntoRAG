# 執行前必填的未決設定

此清單沒有預設值，亦未宣稱設定已取得。未釐清者保持待補，禁止猜測。

| 項目 | 必須提供的真實資料 |
|---|---|
| 資料身份 | Legacy與新版本逐題對照、dataset_version、來源與輸出manifest |
| 來源bundle | corpus、ontology、domain tuples、dev/heldout完整模板與family lineage之檔案、版本、SHA-256 |
| 確定性生成 | master seed、PRNG算法/版本、seed stream衍生方法、排序/同分決策、擾動規則 |
| 序列化 | UTF-8/NFC/LF、鍵/紀錄排序、浮點與換行profile、實作版本 |
| Gold | 獨立來源審查、rubric及policy版本、兩位獨立標註與仲裁、凍結時間及發布定位 |
| 模型 | generator實際ID/snapshot或供應者限制、embedding/reranker ID與版本 |
| Prompt/解碼 | 完整prompt hash、temperature/top-p/max tokens/seed及API支援狀態 |
| 檢索 | chunker、top-k、evidence budget、graph hops、λ/μ/ν、retrieval config hash |
| 謂詞 | support checker/threshold、path/branch規則、必要hazard規則、revision registry及unknown處理 |
| 決策 | critical優先級、clarify/abstain邊界、有限修復規格及版本 |
| 公平比較 | 系統ID與組件表、相同可觀測情境、對等拒答與調參預算、預先指定主比較 |
| 統計 | 主要metric、分析單位/cluster key、bootstrap次數與seed、binary test、Holm family內容 |
| 延遲 | 硬體/端點、clock、warm-up、重複次數、cache策略、隨機request order、四種決策分層 |
| 重現環境 | code commit、dependency lockfile hash、兩個乾淨process重建比對與真實輸出日誌 |

`run_config.schema.json`定義的是完成蒐集後的有效資料格式；本次未建立任何帶猜測值的run_config instance。
