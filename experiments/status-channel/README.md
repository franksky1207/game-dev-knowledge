# 狀態訊息密度與 AX 語意隔離實驗

[run.cjs](run.cjs)／[results.json](results.json)。2027-01-03 台灣時間以既有 Chromium headless、Playwright 測試，可用 `PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs`。預設 playwright 模組及其瀏覽器。無新依賴、無第三方程式碼／素材、無正式產品操作。

兩組自製合成資料：0–100 共101次進度，第二代合法開始與失敗，舊操作遲到錯誤須丟棄。每步立即更新真實進度，採所有變動通知 vs 只里程碑（示例25%）+必要結果。計數為 textContent 實際寫入次數，不是 AT 發聲事件。兩組分別104與8次，首段101與5次，末態皆進度31、失敗原因正確、原備註輸入聚焦。以 CDP 取得末態真實 AX tree 的角色、數值及 live 屬性。同步執行所有事件，不涉及真人知覺、實際發聲、等待時間或性能，更不等價跨瀏覽器合規；也未對 aria-busy 進行實測。用途是說明即時精確資訊與通知頻率可分離。
