# 結構化貼上與純文字退路

[run.cjs](run.cjs)｜[results.json](results.json)。2027-01-03 台灣時間既有 Chromium headless／Playwright，`PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs`。合成 DataTransfer、ClipboardEvent，明確 isTrusted=false。自製固定 HTML/文字樣本（不讀 OS 使用者剪貼簿），不執行外部程式、不修改正式產品。

同內容五blocks，rich 小型 allowlisted data model／新DOM投影保留 heading、paragraph、bullet×2、paragraph及粗體，plain 全部段落；每例一筆domain合成修改，外部 owner/review屬性、script、連結目標未帶入。template只用自製可信樣本，不聲稱 HTML parser 能安全處理任意不可信輸入，也不提供正式 sanitizer。未測真 clipboard、任意樹、表格、公式、媒體、Undo/redo、資料權威、真人AT。
