# 系統強制色的焦點與狀態投影

[run.cjs](run.cjs)｜[results.json](results.json)。2027-01-03 台灣時間既有 Chromium headless/Playwright，以 `PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs` 重現。原創樣式與測試文字，不是實際產品。

深／淺媒體設定 × 正常／forcedColors active，390×500；每種分別實際聚焦只有陰影與雙色焦點的按鈕，擷取8張 PNG 和 computedStyle。兩種強制色下 shadow=none 且沒有 outline，目視焦點消失；另一種保留系統色兩像素邊框，色塊-only不可辨識，具形狀及勾選文字的狀態保持可見。代表圖：[深色強制雙色焦點](dark-active-ring.png)、[淺色強制陰影焦點消失](light-active-shade.png)，已實際檢視。圖與瀏覽器數據互證，而非完整真人及Windows AT驗收。未測所有自訂系統色、真Windows系統設定、逐像素對比或完整WCAG合規。
