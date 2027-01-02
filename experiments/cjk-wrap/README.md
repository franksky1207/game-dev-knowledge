# 繁體中文混排的語意斷行

[知識主題](../../knowledge/ui-ux/cjk-typography.md)｜[實驗腳本](run.cjs)｜[完整行字串及數據](results.json)｜[180px・20px五策略畫面](comparison.png)

5個自製繁中混排樣本×120／180／240px×16／20px×5策略，共150面板。Noto Sans CJK TC、Chromium headless 151.0.7922.34 真正 layout／DOM Range，Intl.Segmenter grapheme 粒度。未安裝字型或套件。檢查橫向溢出、定義語意原子的分行、少量常見行首／尾禁則標點；不是 CLReq 或 Unicode 完整驗證器。

已有 Node、Playwright、Chromium 和同字型時：

    CHROME_PATH=/path/to/chromium node run.cjs

不指定 CHROME_PATH 使用現有 Playwright 預設 browser。只本地生成HTML、關閉頁面與browser，輸出 JSON 和截圖。保留行字串而非只有摘要，以核查實際內容及字型變異。

strict/keep-all 分別6/12樣本溢出；aggressive 0溢出但10個語意原子分行與6/3行首/尾常見禁則違反。semantic 0溢出、0原子分行，但長技術識別碼後接逗號仍有2個行首違反；保護尾端短區間後150面板中的該策略30個樣本均無3類問題。此為特定短樣本、字型及 Chromium，沒有真人或跨OS結果；真正長識別碼也可獨立呈現，不強制尾段規則。
