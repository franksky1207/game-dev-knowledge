# 互動查詢結果與明細的一致性隔離實驗

日期2027-01-03；自編HTML/JS、6筆合成資料，沒有正式產品資料或外部依賴下載。執行使用既有Playwright和Chromium headless，命令：
`PLAYWRIGHT_PATH=/path/to/playwright CHROME_PATH=/path/to/chrome-headless-shell node run.cjs`
（若本機已安裝playwright及預設瀏覽器，可直接 `node run.cjs`。）[結果](results.json)保存每一步的篩選、圖/表ID、摘要、圖表語意名稱、焦點、刷選區域顯示狀態。

- 模式legacy故意以「篩選後若有任何資料則顯示，否則顯示全部」做明細；shared由同一查詢狀態決定。沒有執行或複製Vega-Lite或Highcharts。
- 390×844、844×390各兩模式（4輪）。滑鼠在單維度分數圖拖曳30–60及由鍵盤Tab切換輸入範圍並Enter套用，皆實際回傳 b,c,d；清除是全體6筆。
- 範圍45–50明確啟用，但0筆匹配。兩模式摘要皆0/6，圖無選中標記；legacy明細6筆、shared明細0筆。再清除後皆全體6筆，焦點保留在清除。
- 初輪注意到一般hidden不能假定對SVG元素實際生效，改用 `style.display` 並斷言初始及清除後刷選區域不顯示；所有4輪在修正後重跑。這是原型自身修正，不是外部套件缺陷。
- 手機直向 [legacy](390-legacy-no-match.png)、[shared](390-shared-no-match.png)實際截圖比較已檢視；短橫 [legacy](844-legacy-no-match.png)、[shared](844-shared-no-match.png)是相同操作留證。此處只驗證機制、沒有真人圖表理解或美感評分、真實輔助技術、真機觸控和大資料效能。SVG單維點圖僅為示意，不是完整響應式圖表元件。
