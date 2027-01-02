# 高品質畫面與呈現成本共同驗收

2027-01-02 官方瀏覽器工程方法查閱：[Chrome/web.dev：Rendering performance](https://web.dev/articles/rendering-performance)、[高效CSS動畫](https://web.dev/articles/animations-guide)、[Compositor layer管理](https://web.dev/articles/stick-to-compositor-only-properties-and-manage-layer-count)。DOM更新可能觸發樣式、布局、繪製與合成；在已有適合圖層的前提下，transform或opacity通常可只合成；大量圖層仍耗記憶體，濾鏡／模糊／重繪的成本需實際追蹤。Canvas／WebGL、Safari及低階手機各有不同瓶頸，不因CSS屬性名稱宣稱跨裝置流暢，不為所有部件盲目設定will-change。此為官方文件原理核對，未跑外部perf工具或實際frame-time。

[局部襯底隔離比較](../art-direction/scene-led-interfaces.md#可重現隔離比較局部襯底全屏染色及穩定透明度)的6.088%畫面染色代理是對比／美術保留的決策證據，不是GPU成本。若正式美術採局部遮罩、動態透明度或增加Shader，依相同合法畫面與事件實測：基準、固定局部襯底、必要自適應候選，保存實際畫面、每次切換與換場前中後。計數畫面範圍、透明層、動態FX峰值、alpha狀態變化、解碼和重繪範圍；另測p50/p95 frame-time與長幀及不同品質／裝置條件。避免只為理論染色量節省卻增加逐幀分析、畫面跳動或額外圖層；若性能差而正式結果與閱讀正常，先找既有靜態、局部及有限更新方案，必要才測後處理。研究Safari、PWA、真機發熱、功耗與長時間資源累積應以可取得裝置條件明記，不能用合成數據或Chromium視口代替。
