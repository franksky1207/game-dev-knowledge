# 可見視口與排版座標最小實驗

[run.cjs](run.cjs)｜[results.json](results.json)。2027-01-03 台灣時間、既有 Playwright/Chromium headless，以 `PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs` 重現。

初始390×844、CDP Emulation.setPageScaleFactor=2、重設 scale 並改成844×390；實際讀 innerWidth/Height、dvh 場景、VisualViewport與位置、resize 事件。縮放时 layout/dvh 不變、visual 195×422，layout固定底部794–844落在可見區外，測試 visual overlay bottom=422；橫向版面 resize 才讓場景844×390。只演示 offset=0 與固定大小的小控制，非完整視覺覆層、真 pinch 手勢、實體鍵盤、Safari、真旋轉或完整玩家流程，不宣稱必然所有瀏覽器相同。
