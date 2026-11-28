# 離心泵題庫生成原理與參考實作

此套件說明如何把有版本的手冊證據、設備情境與模板，轉成可追溯且可獨立標註的題目。正式目標為 150 個開發原題、30 個新增新手版本及 100 個保留原題；目標數量尚未建成或經專家驗證。

## 閱讀順序

1. `generation_guide_zh.md`：方法原理、來源與情境的差異、資料切分、標註、重現，以及完整實作說明。
2. `figures/`：三張方法圖，分別為來源流程、樣本計數、情境決策。每張提供可編輯 SVG、高解析 PNG 及向量 PDF。
3. `code/README.md`：可執行示範的命令、輸入／輸出、檢查範圍及限制。
4. `code/verification/verification_report.json`：實際軟體驗證紀錄。

## 已完成的程式示範

示範使用 2 份 KSB 手冊的來源身分、13 個有節頁錨點的中文證據摘要、13 組預先編寫的規則及 15 個合成情境，產生 10 個主題原題、5 個新手版本與 5 個保留示例。摘要、規則、情境與模板由 AI 助理在本對話起草，尚待專家核對。合計 20 筆問句紀錄、15 個 canonical IDs、5 對母子關聯。

全部題目的 `gold_decision=null`、`annotation_status=unreviewed`。規則提出的候選決策另欄保存，不冒稱為專家標籤。沒有模型推論、模型準確率、不安全回答率或統計顯著性結果。

在 `code/` 目錄使用 `inputs/environment.json` 指定的 CPython 3.12.14 執行：

```bash
python generate.py demo --out my_demo
python generate.py verify --out my_demo
python -m unittest discover -s tests -v
```

題庫產生器只使用 Python 標準函式庫，無需 API key 或網路。原廠 PDF 未重新散布；來源 URL 與原檔 SHA-256 保存在 `code/inputs/sources.json`。本次執行核對凍結的整理資料，沒有重新下載原廠文件。

`production` 命令會明確拒絕正式釋出。正式題庫需要另行完成來源與現場配置核對、語義家族審查、雙人標註、分歧裁定及凍結程序；增加題數或更新雜湊不能取代這些工作。

## 重要實作決定

- 生成前先檢查模板家族、情境家族及原題／衍生題的聯集連通分量，禁止跨集相依群組。
- 同一原廠來源可供開發與保留測試公平檢索；保留題目、模板與 gold 不可進入檢索及調參資料。
- 模型輸入只含 `query_text` 及 `observable_context`；分類、ID、候選答案及 gold 留在評分端。
- 種子控制已定義的表述選擇，不更動凍結切分。UTF-8／NFC／LF／鍵序採明示的 Python 私有 profile。
- 23 項測試已通過，兩個新程序的 13 個輸出檔逐位元組相同。這些是軟體行為驗證，並非語義、現場安全或模型效果驗證。

## 圖形的再製

`figures/build_figures.py` 是繪圖原始碼，需 Pillow、Noto Sans CJK 字體與 Inkscape；其依賴與題庫產生器分開。`figure_manifest.json` 記錄三張圖各三種格式的 SHA-256。圖中的 150／30／100 均是正式規劃數，不是本次示範產出數。

`PACKAGE_CHECKSUMS.sha256` 是套件內容摘要清單，不包含其自身；用途為完整性核對，不證明專家核定或實驗執行時間。
