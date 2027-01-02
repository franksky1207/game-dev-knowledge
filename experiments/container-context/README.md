# 同一元件於不同容器及 intrinsic size 的隔離試驗

[知識主題（自適應多面板補充）](../../knowledge/ui-ux/adaptive-pane-architecture.md#進一步可重用元件應感知自己容器而不只全域視口)｜[腳本](run.cjs)｜[數據](results.json)｜[代表畫面](preview.png)

5種父容器請求寬、3個視口，2策略30個真 Chromium 靜態布局（headless 151.0.7922.34）。原型對照 viewport>=520轉雙欄、container內容寬>=480轉雙欄；同元件相同文字、摘要及按鈕。前者6/15窄容器仍錯用雙欄，最小正文66px；後者0/15、254px。單獨測試 inline-block 由180px內容撐出的寬182；加入 inline-size containment 時寬2px並溢出；明訂外部寬後恢復。這是布局適用條件而非所有情形只應用容器查詢。

已有 Node、Playwright、Chromium：

    CHROME_PATH=/path/to/chromium node run.cjs

未指定使用既有 Playwright 預設；只讀本地生成資料，關閉 browser。資料是合成 UI 幾何，不是正式產品、真人閱讀、Safari 或效能實測。
