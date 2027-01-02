# 遮擋、剪裁、縮放的有效命中範圍

[run.cjs](run.cjs)｜[results.json](results.json)｜[實際畫面](targets.png)。2027-01-03 台灣時間既有 Chromium headless/Playwright，`PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs` 重現。320×400 CSS px、DPR2，原創5按鈕情境；以每一 CSS px中心點 elementFromPoint 取樣，並在重疊、裝飾兩案例點真實鼠標。

全部 CSS 44×44；DOMRect、每種取樣點 owners 與 click 觀察完整保留。實際畫面目視左側按鈕及遮擋／剪裁／縮小。不是連續幾何面積證明，不代表手指觸控、真人誤觸率、正式產品、瀏覽器跨版及 WCAG 合規。
