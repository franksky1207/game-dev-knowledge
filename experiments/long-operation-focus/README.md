# 長時作業切換焦點隔離實驗

[測試](run.cjs)｜[結果](results.json)。2027-01-03 台灣時間，以既有 Chromium/Playwright headless；重現 `PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs`。自製合成情境而非正式遊戲程式、儲存或下載。

對照單純 hidden 控制與有條件焦點交接；開始、暫停、繼續、舊進度99丟棄、新進度25、背景完成100、取消清除、確認清除。兩組底層只為記憶體狀態 model（storedSnapshot=0、preserved=true 是合成欄位，不是實測儲存或存檔保護）。普通 hidden 後焦點 BODY 3處；有條件焦點交接各移到當前暫停、繼續、開始。背景完成時備註焦點保持，清除首次確認焦點保留、取消返回清除。未測真實 AT、真網路、資料完整性、裝置或真人操作效率。
