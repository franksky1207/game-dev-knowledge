# 透明與色彩運算順序的實際像素測量

`PLAYWRIGHT_PATH=/path/to/playwright CHROME_BIN=/path/to/chrome-headless-shell node probe.cjs`。已有 Node/Playwright、Chromium、Python/Pillow。WebGL2 software context、1×1 RGBA8 與 SRGB8_ALPHA8 FBO、人工灰階 pixel、純色透明疊加，實際 framebuffer encoding 查詢及 readPixels；另試 Canvas2D compositing 與 CSS 漸層的 [101×40 截圖](gradients.png)。[機器可讀數據](results.json)、[分析與來源](../../knowledge/rendering-vfx/color-space-compositing.md)。非外部裝置/校色、HDR、完整產品或效能驗證。
