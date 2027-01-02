# 拖曳意圖、單點替代與焦點實驗

自製兩欄素材分組，不引用產品素材或外部函式庫程式碼。原始碼[probe.html](probe.html)、[run.cjs](run.cjs)、[results.json](results.json)。

在 2027-01-03 台灣時間，用既有 Playwright/Chromium headless 執行；可在有相同工具的環境，以 `PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs` 重現。預設使用環境本身的 playwright 及其瀏覽器。未安裝新依賴。

三視口320×720、844×390、1280×900，各7項，共21。實際鼠標捕獲使 pointerup target 為原拖曳把手，而不是畫面上的目的地；以座標 hit test 可找到目的區。拖到外面、Escape、版本變更、CDP touchCancel 均未提交；直接點兩次與鍵盤 Enter、Tab、Enter 都執行同一權威命令且回到素材控制。每項重新建立資料 revision。

第一次實驗因 render 每次 append 同一 DOM 子樹（即使 parent 不變）導致鍵盤焦點離開，Tab 路徑錯誤；修正只於真正移動時重新掛載，並在點按命令完成後恢復焦點。這是 Chromium 觀察，不能推論所有跨容器重排與 AT 都相同。

不驗證實體觸控、Safari、螢幕閱讀器、真人完成時間、真正多人資料層及完整 WCAG 合規。CDP touchCancel 為瀏覽器驅動事件注入，不等於真實手勢引發的取消。原型沒有自動捲動或大量項目、跨 viewport 拖曳。
