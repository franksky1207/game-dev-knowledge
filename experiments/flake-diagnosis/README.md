# 可觀測狀態、重載隔離與重試證據

通用主題：[變更影響與回歸選擇](../../knowledge/ai-engineering/changed-impact-testing.md)。原創 HTML 及 Playwright 控制，僅 route fulfillment 合成 https://isolated.invalid/，未對外網頁送請求。實際 Playwright 1.62.1、Chromium 151.0.7922.34；已裝環境，未新增依賴。使用自己的已合法安裝 Playwright Browser；可選設定 PLAYWRIGHT_PATH 及 CHROME_PATH。

```sh
node run.cjs > results.json
```

程式用明確 readiness barrier，而非任意睡眠模擬競爭；測實際可見、可操作、狀態文字及 localStorage 重載、獨立 context。初次實驗未聲明 UTF-8，繁中名稱 locator 找不到，isEnabled 於30000ms逾時；修正 HTML meta 及攔截 response charset 後通過。這是 harness 的可重現編碼問題，未計為真產品缺陷。Browser 結束後關閉所有自建 context。

[結果](results.json)同時保留獨立 Bernoulli 假設下任一重試通過、全 n 次通過、0 次觀察錯誤的單側95%上界，皆為算式非實測失敗機率。小型合成DOM／localStorage，不能外推真實網路、裝置、並行後端、use case、權威交易或效能。

另真 Playwright Test Runner 比對：設定已安裝 playwright 的絕對路徑，如 PLAYWRIGHT_PATH=.../node_modules/playwright sh run-retry.sh > retry-results.json。四個固定 test，1 worker、最多2 retry，JSON reporter 實讀每次 retry、status、workerIndex，期望混合結果使 CLI exit=1；wrapper 明確檢查它。不是隨機失效率實測，也未錄隱私資料或完整本機路徑。兩次執行取得相同分類及 worker 變化。
