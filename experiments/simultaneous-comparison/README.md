# 共享比較 vs 卡片化與橫捲矩陣

[知識主題](../../knowledge/data-visualization/simultaneous-comparison.md)｜[可本地開啟原型](index.html)｜[測試腳本](run.cjs)｜[完整數據](results.json)｜390px相同視口：[卡片](cards-390.png)、[固定矩陣](matrix-390.png)、[自適應矩陣](adaptive-390.png)。

三方案×11度量、三布局、六視口，共18輪。預設 adaptive，?mode=cards/matrix切換對照。各視口捲動同一度量基準值到可見位置後測三值是否完整入視口，另外確認三個方案標頭仍可見；也實際操作「只看差異」與回復。六視口皆33→27→33個資料格，0 JS error。顯示固定基準、null/0、正負非優劣、百分點差；沒有正式資料或其他產品程式。

既有 Node、Playwright、Chromium：

    CHROME_PATH=/path/to/chromium node run.cjs

不指定使用既有 Playwright 預設值。原實驗 Chromium headless 151.0.7922.34，僅本地 file URL，結束關閉 page/browser。

直向390/320：卡片與固定四欄三值0/11可同時看見，自適應11/11。桌機及短橫所有策略可同時見11/11三值，但標題隨捲動失去可見性；自適應皆11/11同時三值和標題。此為實際視口幾何，並非使用者決策正確率、閱讀速度或輔具測試。三值較長、任意方案數、複雜兩維大表仍需另行權衡。
