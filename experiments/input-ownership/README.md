# 組字、文字區與遊戲快捷鍵所有權

[執行器](run.cjs)｜[事件證據](results.json)。2027-01-03 台灣時間既有 Chromium/Playwright；`PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs` 重現。未安裝新依賴或讀取實際使用者輸入，自製固定資料。

用 CDP Input.imeSetComposition 帶入「ㄓㄨㄥ」，模擬 Enter，Input.insertText 提交「中文」，再以 Playwright 真鍵盤事件輸入 w、contenteditable、textarea、其他按鈕、遊戲控制範圍、重複 keydown 與失焦。不是作業系統真注音輸入法或真人語音輸入。輸出特別保留 isTrusted：此 CDP 路徑開始/更新為 true，compositionend=false；不能用來概括實際 OS/UA 的 isTrusted 或事件順序。Enter keydown/keyup 的 isComposing=true；同回合 beforeinput insertLineBreak 反而 false，因此不能只依單一 input event 推斷是否處於真正組字意圖。

未分類的全域鍵盤處理器在進入遊戲前觸發5次（Enter及4次w），兩次重複遊戲按鍵後共7；scope、composition、repeat與blur合約在進遊戲前0、真遊戲按鍵後僅1，失焦清掉 held key，兩方案文字均「中文w」。不是瀏覽器完整輸入法、所有特殊快捷鍵或實體可及性驗收。
