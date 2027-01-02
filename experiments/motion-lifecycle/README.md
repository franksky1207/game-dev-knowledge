# 低動態生效與動畫取消的互動生命週期

[測試](run.cjs)｜[結果](results.json)。2027-01-03 台灣時間既有 Chromium、Playwright headless。重現：`PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs`；預設本環境 playwright 及其 Chromium。自製 HTML/CSS，未安裝新依賴、未修改正式遊戲。

四種關閉 UI 情境：正常、開始即低動態、中途開啟低動態、途中移除元素；另驗 Web Animations API cancel 導致 finished promise 拒絕。

正常只有 transitionrun+transitionend；初始低動態完全沒有事件；途中低動態及移除皆 run+cancel。只靠 transitionend 的清理在後三例沒執行，立即分離互動狀態的策略則都能維持 inert 及焦點歸還。WAAPI cancel 觀察 AbortError。

注意此 CSS 以 prefers-reduced-motion 時 transition-property:none 明確停止效果；只變 transition-duration 未必停止已開始的轉場。350ms 用於觀測而不是主程式清理策略。未測真人不適、Safari、實體裝置及多屬性嵌套動畫；也未測真實資料交易結算。
