# 像素相位與附掛位置的實際 Canvas2D 質心測量

`PLAYWRIGHT_PATH=/path/to/playwright CHROME_BIN=/path/to/chrome-headless-shell node probe.cjs`。既有 Playwright／Chromium，不安裝外部依賴。四方法×三 DPR 投影倍率×120 frame，8×8 device px 原創純色方塊；getImageData alpha centroid 實際讀回，非 GPU 時間、完整遊戲、真 DPI 裝置或真人視覺實驗。[結果](results.json)，[原理與實證限制](../../knowledge/rendering-vfx/pixel-phase-stability.md)。
