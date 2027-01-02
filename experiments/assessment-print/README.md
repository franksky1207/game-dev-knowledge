# A4 圖文練習分頁、閱讀結構與學生／教師版本實驗

自行製作的版面測試，8 個合成題面（7 個短題、1 個跨頁長題）、4 張由固定 SVG 資料產生的三角形示意、可見作答區以及獨立教師版測試記號。不是正式教材、真實學習者資料或任何遊戲題庫。方法結論見[可列印評量文件](../../knowledge/document-publishing/assessment-print-layout.md)。

## 重現

本機已有 Python、Playwright、Chromium、PyMuPDF、pypdf、Pillow、Noto Sans CJK TC 即可：

```sh
python verify-print.py --chrome /path/to/chrome-headless-shell --output-dir /tmp/assessment-print
```

原環境 Chromium 151.0.7922.34，Playwright 1.62.0，PyMuPDF 1.26.6，pypdf 6.21.4。程式使用獨立 page、封鎖外網，完成即關閉；輸出 4 份可印主試驗 PDF、1 份藏字反例、完整頁面合成 JPG、長題細節 JPG、JSON。原始 PDF 由程式重現，不將每份重複輸出納入知識庫。

## 測試結果

- A4 15mm 上下、16mm 左右，11pt 繁體中文，四方案相同原始題目順序及手寫行數。
- 自動分頁：6 頁，7 個短題中 4 個分頁，末頁僅少量上一題作答線；圖都在原題頁但短題作答中斷。
- 整題禁止分頁：8 頁，短題皆完整；長題高於可用頁面，仍分成第 7、8 頁，沒有續題提示。不能將 CSS avoid 視為強制永不跨頁。
- 語意分組：9 頁，短題皆同頁，長題第 7、8 頁有續題／作答區標籤；同時較費紙且空白較多。這是可閱讀性與密度之間的真實取捨，不判定頁數最多或最少者普遍最佳。
- 教師版語意分組同為 9 頁，8 個教師專用測試記號皆可抽取；三個學生版 HTML 未輸出該記號、PDF 可抽取文字亦為零。另作反例：白底白字記號不可見仍可抽取，display:none 記號不出現在該 PDF 文字，但兩者仍存在來源 DOM。隱藏樣式不是保密權限。
- 各版具 StructTreeRoot、Lang zh-Hant-TW、1 個 H1、8 個 H2；分組版另含 3 個 H3、四幅 SVG 的 4 個替代文字。PDF 標記存在不等於讀屏體驗或 PDF/UA 合規。
- 未發現文字超出邊界與 JS 錯誤。所有圖像初版因 SVG 網格上的 open path 沒設 fill:none 而呈黑色區塊，文字和標記檢查未識別；視覺檢閱後修正並重印。

[完整頁面比較](assessment-print.preview.jpg)、[長題兩頁細節](assessment-print.detail.jpg)、[測試數據](assessment-print.results.json)。

限單一 Chromium 引擎、A4、固定版面與樣本字型；不含真實列印機的裁邊、雙面裝訂、節墨、其他紙材、公式/點字或實際讀屏驗收。合成題面非教學設計，不作為真實試卷品質標竿。
