# 慢速、明確拒絕及斷線的編輯UI比較

[run.cjs](run.cjs)｜[results.json](results.json)。2027-01-03 台灣時間既有 Chromium headless/Playwright、Node HTTP loopback；執行 PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs 重現。自製單一作者編輯UI與記憶體伺服器，server與瀏覽器在同程序，真fetch、500ms等待、首送422 explicit rejection、再送200 success、browser context offline 與重在線讀查。

代表圖：[盲目pending](blind-pending.png)／[明確pending](explicit-pending.png)、[盲目失敗](blind-rejected.png)／[明確失敗](explicit-rejected.png)、[盲目確認](blind-ack.png)／[明確確認](explicit-ack.png)、[盲目斷線](blind.png)／[明確回查](explicit.png)。實驗中真UI操作與請求記錄，已目視代表圖。第一段兩組服務端均確認C；盲目UI丟失C、D、E，C需腳本重新填入；明確組分開既有確認、送出中及當前草稿，未確認時不顯示已保存。第一段離線 case 請求未到伺服器。另新增回應遺失階段：服務端接受F後 destroy socket，作者等待中另改G。盲目組誤顯示C/失敗並丟G，明確組回查後顯示F且仍保留G。此次兩組各一次 UI click 發出F，但server各見兩筆POST F（無程式層重試）；這是真實傳輸觀察，非所有瀏覽器皆如此，也不表示本實驗驗證真實冪等。兩個額外截圖：[盲目回應遺失](blind-response-lost.png)、[明確回查F及G](explicit-response-lost.png)。禁止將這個原型視為真正式存檔、多人語意、安全重送、防重複提交、真人偏好或實體裝置AT。

回應遺失擴充測試也驗回查控制因成功而隱藏時的焦點交接，僅於原本焦點仍為回查按鈕時回草稿，重跑斷言 focus=draft。
