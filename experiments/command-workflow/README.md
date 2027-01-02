# 創作工具的共用命令、預覽、復原及過期操作

[知識主題](../../knowledge/ui-ux/action-discovery-and-reversibility.md)｜[本機可開 HTML](index.html)｜[腳本](run.cjs)｜[測量狀態](results.json)｜[窄屏畫面](preview.png)

兩個自造圖形，簡單 toolbar + dialog + Ctrl+K；共同命令 registry、只有真確認才異動、單一意圖的群組 undo/redo、查詢 generation、版本檢查。相同三視口，三輪各12個記錄 checkpoint，0 JS error。明確人工模擬晚到結果與其他來源；不是多分頁、持久化、正式產品、多人同步、真實交易或真人 UI 易用性驗收。未執行或移植 VS Code 程式。

重現需要已安裝 Node、Playwright、Chromium：

    CHROME_PATH=/path/to/chromium node run.cjs

原環境 Chrome headless 151.0.7922.34；不指定 CHROME_PATH 則使用 Playwright 既有預設。僅 file URL 與合成資料，關閉每個測試頁及 browser。

右移兩個入口、highlight/Escape零寫入、多物件對齊群組undo/redo、redo分支清除、過期查詢/版本拒絕與外部更改後拒絕舊undo皆實際 assertions；writeCount 包含合法編輯與 undo、redo、注入外部改動，不當成交易記帳。原型以共享狀態及簡單快照為示意，正式大型資料須改為領域權威與正確的 Undo 前提、防重複持久化與協作控制。
