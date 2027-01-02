# 延遲公告與世代隔離

[run.cjs](run.cjs)｜[results.json](results.json)。2027-01-03 台灣時間既有 Chromium/Playwright headless。重現 `PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs`。完全自製的 DOM log 與30ms定時器，未引用或執行 React Aria。比較晚回呼只判定目前 log 已掛入 vs 捕獲原 owner 與 epoch；銷毀舊 log、建立新 log 後，對照組殘留舊公告，新方案僅發布合法新公告。兩者備註焦點不變。僅 DOM文字及發出事件軌跡，不代表真人語音、助讀器發聲、第三方框架有缺陷或真實產品驗收。
