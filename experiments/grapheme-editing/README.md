# 字數與編輯語意的匹配

[run.cjs](run.cjs)｜[results.json](results.json)｜[實圖](examples.png)。2027-01-03 台灣時間既有 Chromium headless／Playwright；`PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs`。七組自製混排樣本，輸出 UTF16 code units、codepoints、UTF8 bytes、clusters、第一個slice/codepoint/cluster及Canvas文字寬度。以實際 DOM input + Playwright insertText 與 Backspace，測 maxlength=4 可能切掉部分 ZWJ cluster、正常輸入確實整簇刪除；截圖目視確認顯示差異。孤立 surrogate 在 JSON 中以轉義保存而不是假裝合法字元，瀏覽器字型替代可能使不同 codepoint 外觀相似（以資料代碼驗證）。非完整 Unicode、實體輸入法、真人、所有瀏覽器或正式產品驗收；亦不將 Intl.Segmenter 取代安全資料限制。
