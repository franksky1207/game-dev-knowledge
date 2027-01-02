# 清單－詳情的多面板自適應實驗

[知識主題](../../knowledge/ui-ux/adaptive-pane-architecture.md)｜[可直接本機開啟的 HTML](index.html)｜[操作腳本](run.cjs)｜[數據](results.json)

同一80筆合成資料、字體與內容、功能，六視口比較三策略。預設自適應；網址附 ?mode=fixed（760px最小雙欄）或 ?mode=packed（不分裝置壓縮雙欄）可看對照。內容與樣式皆本庫自行建立，沒有複製或執行 AndroidX/Apple 程式。

390px相同視口截圖：[固定](fixed-390.png)｜[壓縮](packed-390.png)｜[自適應](adaptive-390.png)；另有[固定版完整溢出畫面](fixed-overflow-full.png)（輸出實際寬度大於390，不能當手機可見範圍）。固定版有水平溢出，packed雖無溢出但正文6行／草稿209px；自適應正文4行／草稿358px。320px亦可查完整JSON。

重現（既有 Node、Playwright 與 Chromium）：

    CHROME_PATH=/path/to/chromium node run.cjs

未設定時使用 Playwright 既有預設 browser。原實驗 Chromium headless 151.0.7922.34、18輪 plus 一個多步 resize/back/保存流程。無網路、無未知依賴；逐頁與 browser 清理。

同一流程確認篩選及scrollTop 586儲存/還原、ID40/42草稿、寬窄切換、收窄時目前搜尋意圖、明按儲存才計數1。樣例草稿為記憶體，沒有正式後端/交易、重新載入及裝置真機測試。760px分界並非通用規則；比較候選故意有「固定寬」和「硬壓縮」負例，不能因此宣稱所有兩欄一致失敗。
