# 透明取樣與圖集色彩污染最小可重現實驗

用自編 Playwright + WebGL 1 readPixels；不下載第三方素材，不執行外部範例。需既有 Node、Playwright、Chromium headless shell：
`PLAYWRIGHT_PATH=/path/to/playwright CHROME_BIN=/path/to/chrome-headless-shell node probe.cjs`

執行後更新 [results.json](results.json)，逐通道量測見[正式知識](../../knowledge/rendering-vfx/alpha-atlas-sampling.md)。SwiftShader 設定，非真機 GPU。測試以 1×1 canvas 純色背景、固定 UV、不做 sRGB 色彩轉換，另以 WebGL 2 textureLod 明確指定 mip 層測人工圖集，不含自動 LOD、真素材，不推論玩家體驗或效能。
