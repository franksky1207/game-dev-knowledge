# 英語 OCR 與雙欄、關鍵數學符號
以原創文字經 Pillow 生成 [fixture.png](fixture.png)，環境既有 Tesseract 5.5.0、eng模型。程式重現：`python3 probe.py`，輸出 [results.json](results.json)，模型SHA、字詞位置、引擎分數均保存。本次只測5個設定，兩次執行JSON一致。硬編碼系統font/model路徑若不同需手動調整並記錄；無需下載依賴。這不是繁中OCR或一般真實文檔的錯誤率。詳[正式知識](../../knowledge/document-publishing/recognition-verification.md)。
