# 巢狀主題與設計代幣作用域

[知識主題](../../knowledge/ui-ux/design-token-architecture.md)｜[可直接開啟的本地 HTML](preview.html)｜[腳本](run.cjs)｜[數據](results.json)｜[代表畫面](preview.png)

10個自製合成 token，3種主題、2種密度、2個寬度，三策略共36個瀏覽器面板。既有 Chromium headless 151.0.7922.34 實測，不是現在任何正式產品的 UI、真人、Safari 或 AT。沒有安裝第三方依賴。

## 重現

有 Node、Playwright 與 Chromium 時：

    CHROME_PATH=/path/to/chromium node run.cjs

若未指定 CHROME_PATH，使用 Playwright 已有的預設瀏覽器。腳本由自有資料產生 HTML，page.setContent 只渲染隔離面板，沒有外部網路請求；輸出 JSON、HTML、PNG，終止 browser。簡化解析器只理解完整字串 alias、型別和值，拒絕環、缺失引用及跨型別參照，並非完整 DTCG validator。

## 觀察

根 alias + 子區域只改 primitive：12情境中2個完整吻合、8個對比不足；子範圍重宣告 alias 或逐 context 編譯：各12/12吻合、0/12低於4.5。主要原因是 CSS custom property 的 var() 在繼承之前就解析；黑底深色文字的負例可在截圖直接看到。此比較故意以原始 token 改 panel 背景，而文字／action/target 取不同層 alias，揭露混合架構的危險；不代表所有主題或根範圍樣式都失敗。沒有衡量大量 token 的效能、真人易用性或完整 WCAG 遵循。
