# CLS 與主要工作區錨點的隔離比較

[知識主題](../../knowledge/performance-resources/visual-quality-cost.md#版面穩定性cls-與關鍵工作區錨點須分開驗證)｜[本機原型](index.html)｜[腳本](run.cjs)｜[數據](results.json)｜代表390px畫面：[點擊推移但CLS0](after-click.png)、[純加高但CLS0](resize-pure.png)、[固定欄位](stable.png)。

4視口（320×720、390×844、844×390、1280×900）、7種情境28輪。真 Chromium headless 151.0.7922.34 PerformanceObserver 與工作區 rect/offset/面積量測；點擊由 Playwright 真正輸入事件，其他情境程式更新。自動／點擊後同樣推移52px但後者hadRecentInput，CLS0；只有transform位移52px、只有高度+52px（內部標記固定）的兩種純控制也無 CLS。混合情況有少量文字或內標記移動，不將之誤歸 transform；固定三欄位的更新全部0變化。

重現：既有 Node、Playwright、Chromium。

    CHROME_PATH=/path/to/chromium node run.cjs

不指定使用現有 Playwright 預設。只本地 file URL，每個 page 與 browser 皆關閉。未下載web-vitals或測完整頁面生命週期；自行依session window聚合本地短操作。這不是正式遊戲／真機／真人體驗或 render pipeline 效能測量。
