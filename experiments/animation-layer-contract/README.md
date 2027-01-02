# 作者多層動畫的真瀏覽器實驗

PLAYWRIGHT_PATH=/path/to/playwright CHROME_BIN=/path/to/chrome-headless-shell node probe.cjs

現有 Playwright/Chromium/Python Pillow，不安裝依賴。真 WAAPI add/replace/accumulate、不同固定順序、往返指定 currentTime、cancel、commitStyles 中間與終態，讀取 DOMMatrix/getBoundingClientRect；另真 SVG [截圖](group-opacity.png) 比較群組 opacity 與逐物件 opacity 之重疊像素。用自產方塊，無外部素材。非真人、美感、實際動畫長場景、硬體效能或真機驗收。 [數據](results.json) 和 [正式知識](../../knowledge/narrative-interaction/stage-data.md#分層作者資料播放時間與合成順序)。

另執行 node author-model.cjs 得 [model-results.json](model-results.json)，自編 1秒三層場景、絕對 seek、非法資料10例及 presentation cue ledger；純 Node 資料驗證，與瀏覽器 WAAPI 測試分開，非正式作者工具。
