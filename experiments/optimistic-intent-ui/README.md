# 慢速、明確拒絕及斷線的編輯UI比較

[run.cjs](run.cjs)｜[results.json](results.json)。2027-01-03 台灣時間既有 Chromium headless/Playwright、Node HTTP loopback；執行 PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs 重現。自製單一作者編輯UI與記憶體伺服器，server與瀏覽器在同程序，真fetch、500ms等待、首送422 explicit rejection、再送200 success、browser context offline 與重在線讀查。

代表圖：[盲目pending](blind-pending.png)／[明確pending](explicit-pending.png)、[盲目失敗](blind-rejected.png)／[明確失敗](explicit-rejected.png)、[盲目確認](blind-ack.png)／[明確確認](explicit-ack.png)、[盲目斷線](blind.png)／[明確回查](explicit.png)。實驗中真UI操作與請求記錄，已目視代表圖。兩組服務端都只接受C；盲目UI丟失C、D、E，C需腳本重新填入；明確組分開既有確認、送出中及當前草稿，未確認時不顯示已保存。離線 case 請求未到伺服器，沒有驗證已提交回應遺失或真正恢復保證。禁止將這個原型視為真正式存檔、多人語意、安全重送、防重複提交、真人偏好或實體裝置AT。
