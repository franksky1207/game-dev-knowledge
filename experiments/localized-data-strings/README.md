# Bidi隔離、在地數字真值及取整語法

[run.cjs](run.cjs)｜[results.json](results.json)｜[實圖](bidi.png)。2027-01-03 台灣時間既有Chromium headless/Playwright，以 `PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs` 重現。自製名字/數字；無真使用者資料，未使用外部套件或原始碼。兩組RTL名稱混在繁中LTR句子，邏輯文字相同，比對實際range座標與目視截圖；在地數字比較五地區，實際格式化、formatToParts與錯誤的反解析；英文、德文、阿語 0.99 在顯示整數時比較複數選擇。JSON把NaN序列化為null（實際JS斷言NaN），不能解讀為合法空值輸入。未測完整翻譯、語音、AT、實體設備或所有 locale 規則。
