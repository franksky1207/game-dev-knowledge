# 感知色彩與白字對比的四策略比較

[知識主題](../../knowledge/art-direction/perceptual-palette.md)｜[原創測量腳本](run.cjs)｜[數據](results.json)｜[本機可開 HTML 色盤](preview.html)｜[比較畫面](preview.png)

24個角度、4策略96個色塊；以公開 Oklab 轉換方程獨立實作簡化固定 L/h chroma reduction，沒有使用、安裝或移植 Color.js／Material。HSL hue 與 OKLCH hue 不保證同一顏色，僅比較各策略內的結果範圍。以8bit量化sRGB相對亮度算白字對比。Chromium headless 151.0.7922.34 以生成 hex 實際渲染，96個 DOM 色與 Canvas 讀回相符。非測原生 oklch 的瀏覽器 gamut mapping。

已有 Node、Playwright、Chromium：

    CHROME_PATH=/path/to/chromium node run.cjs

未指定 CHROME_PATH 使用既有預設 browser，所有本機資料自行產生，關閉 page/browser。24色有17色出 sRGB；硬裁色相偏差最高14.93°，保持 hue/L 降C最高0.40°但白字24色皆低於4.5。依同一目的重新求可顯示明度，24色都達白字4.5。色盤不是正式美術或完整 WCAG/CVD/真機辨識驗收；底圖混色與真人偏好另驗。
