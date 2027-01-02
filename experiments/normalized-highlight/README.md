# 搜尋正規化與原文命中範圍

[run.cjs](run.cjs)｜[results.json](results.json)｜[實際畫面](marks.png)。2027-01-03 台灣時間既有 Chromium headless/Playwright；執行 PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs 重現。自製6組混合Unicode樣本與NFKC+lowercase條件，7個匹配。對照直用正規化位置及逐簇偏移映射，實際建立DOM mark，確認原文保留、可見，目視畫面。對應逐簇的連接須等同整體正規化，本樣本全同；此策略不是完整Unicode映射算法，對多字符組合、不同語系、真正PDF跨頁、分詞、重疊命中及AT未驗。寬鬆搜尋 x²/x2 命中不代表數學或權威身分等價。
