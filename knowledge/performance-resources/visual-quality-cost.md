# 高品質畫面與呈現成本共同驗收

2027-01-02 官方瀏覽器工程方法查閱：[Chrome/web.dev：Rendering performance](https://web.dev/articles/rendering-performance)、[高效CSS動畫](https://web.dev/articles/animations-guide)、[Compositor layer管理](https://web.dev/articles/stick-to-compositor-only-properties-and-manage-layer-count)。DOM更新可能觸發樣式、布局、繪製與合成；在已有適合圖層的前提下，transform或opacity通常可只合成；大量圖層仍耗記憶體，濾鏡／模糊／重繪的成本需實際追蹤。Canvas／WebGL、Safari及低階手機各有不同瓶頸，不因CSS屬性名稱宣稱跨裝置流暢，不為所有部件盲目設定will-change。此為官方文件原理核對，未跑外部perf工具或實際frame-time。

[局部襯底隔離比較](../art-direction/scene-led-interfaces.md#可重現隔離比較局部襯底全屏染色及穩定透明度)的6.088%畫面染色代理是對比／美術保留的決策證據，不是GPU成本。若正式美術採局部遮罩、動態透明度或增加Shader，依相同合法畫面與事件實測：基準、固定局部襯底、必要自適應候選，保存實際畫面、每次切換與換場前中後。計數畫面範圍、透明層、動態FX峰值、alpha狀態變化、解碼和重繪範圍；另測p50/p95 frame-time與長幀及不同品質／裝置條件。避免只為理論染色量節省卻增加逐幀分析、畫面跳動或額外圖層；若性能差而正式結果與閱讀正常，先找既有靜態、局部及有限更新方案，必要才測後處理。研究Safari、PWA、真機發熱、功耗與長時間資源累積應以可取得裝置條件明記，不能用合成數據或Chromium視口代替。
## 版面穩定性：CLS 與關鍵工作區錨點須分開驗證

[web.dev CLS](https://web.dev/articles/cls)、[WICG Layout Instability API](https://wicg.github.io/layout-instability/) 與[GoogleChrome/web-vitals 94b3b4b](https://github.com/GoogleChrome/web-vitals/tree/94b3b4bced9d63b4ff6bfb8290bf1f505daa00bb)（Apache-2.0，2027-01-02查閱）的 [LayoutShiftManager.ts L20–45](https://github.com/GoogleChrome/web-vitals/blob/94b3b4bced9d63b4ff6bfb8290bf1f505daa00bb/src/lib/LayoutShiftManager.ts#L20-L45)、[onCLS.ts L99–103](https://github.com/GoogleChrome/web-vitals/blob/94b3b4bced9d63b4ff6bfb8290bf1f505daa00bb/src/onCLS.ts#L99-L103) 說明 CLS 衡量非預期版面位移的最大 session-window 合計；忽略 hadRecentInput（常見符合條件的輸入後500ms），位移相隔小於1s、首末小於5s歸同一群，取最大群。不衡量所有動畫、所有可見區變形或工作區面積；transform 不應因自身變化當 layout shift；僅尺寸改變且沒有其他可見起點改變也可能無 shift。CLS 為網站的重要指標，但遊戲、工具、畫布或即時讀值的關鍵操作位置可能仍變動而總分很小甚至0。DevTools 的 [Layout Shift Regions](https://developer.chrome.com/docs/devtools/rendering/performance) 與[診斷方法](https://web.dev/articles/debug-layout-shifts)可定位實際移動來源，不能以0分宣告畫面穩定。

[隔離實驗](../../experiments/layout-anchor-stability/README.md)使用合成主要工作區、即時資訊與一個更新控制，真 Chrome headless 151.0.7922.34、4視口×7情境，共28輪。同步取得 PerformanceObserver layout-shift entry、hadRecentInput、source、stage 的 getBoundingClientRect（視覺）及 offsetTop/Height（layout）：

| 390×844 實際情境 | 視覺 Y / layout Y 變化 | 高度變化 | 隔離 CLS |
|---|---:|---:|---:|
| 自動資訊區長高推移工作區 | +52 / +52px | 0 | .0173989 |
| 使用者點擊後同一資訊區長高 | +52 / +52px | 0 | 0（entry 有近期輸入） |
| 只有 transform 位移 | +52 / 0px | 0 | 0 |
| 只有工作區加高，內部標記固定且無下方依賴 | 0 / 0px | +52px | 0 |
| transform 同時更新未固定資訊文字 | +52 / 0px | 0 | .0002371（來源文字，不是 transform） |
| 改高度同時更新資訊及置中標記 | 0 / 0px | +52px | .0007165（來源文字與標記） |
| 40px固定欄位、數值更新，保留原有效工作區 | 0 / 0px | 0 | 0 |

四視口皆呈現同一幾何規律、無 JS error；自動推移單次 CLS .01056–.03711，沒有超過常被視為好的0.1整體網站指標，仍發生52px主要區域位移。亦證明兩類實際 CLS 小幅非零來源不是 transform 自身，而是同時變動的文字與置中標記。原型不使用第三方 web-vitals、未測真實網頁完整 session 或玩家感受，CLS 聚合為同一短隔離操作模擬。

實務驗收可同時記錄主畫布、比較欄位、控制、閱讀行首等關鍵 anchor 的視口位置、實際 rect 及有效可見 area，記錄在連續數值更新、資源完成、工具列開關、布局切換的合法情境下是否出現無意圖變化。分開：
- 預期角色／景深／打擊震動及轉場：明確意圖的呈現動畫可以位移，但其外部容器、固定 HUD 與可互動目標不能無意跟著變動，非所有位移皆錯誤。
- 資料更新／排版推移：使用符合實際內容的固定資訊欄、等寬數字（查字型）、語意原子及合理留白；不能只加大固定區吃掉主要影像。比較原有效可視面積與比例，避免畫面不晃但永久變更小。
- 作者／玩家主動縮放或改視口：錨點重新計算是正常意圖，要檢查同一資料和位置連續性，而非所有 resize 都當 bug。
- 專案領域驗收與網站指標並用：不偽造用戶輸入讓 hadRecentInput 排除缺陷，不靠 transform 包裝原不該發生的位移以逃避 CLS，不用單一量測冒充完整真人體驗。同時區分布局、視覺、輸入命中及 render/canvas backing store 大小。
