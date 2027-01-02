# 可重用互動內容、作者契約與學習事件

適用互動教材、題目、遊戲內練習、產品教學及資訊圖表。題目或教材的作者工具不應各自重製完整執行環境；互動狀態與學習事件也不必成為正式交易或評分權威。

## 1. H5P：資料驅動作者工具

[H5P 套件規格](https://h5p.org/documentation/developers/h5p-specification) 將內容資料、媒體資產、執行程式及各自版本依賴分開。ZIP 套件包含 h5p.json（包裝與相依資訊）、content/content.json 以及內容型別程式的 library.json、semantics.json 等。這個架構支援組合、交換、作者工具及資料驗證，而不是每個互動都複製一套 HTML 頁面。

實際讀 [H5P.MultiChoice 1.16.27 源碼](https://github.com/h5p/h5p-multi-choice/tree/d9c8cd3077a1728b65802ea037a085d1ec369b66) 可見三層權責：

- [library.json](https://github.com/h5p/h5p-multi-choice/blob/d9c8cd3077a1728b65802ea037a085d1ec369b66/library.json) 宣告 machineName、major/minor/patch、coreApi、程式與樣式檔、執行及作者依賴。
- [semantics.json](https://github.com/h5p/h5p-multi-choice/blob/d9c8cd3077a1728b65802ea037a085d1ec369b66/semantics.json) 定義題目文字、答案陣列、正答、提示、回饋、分數區間、行為及各欄位的作者介面提示。標準編輯器可依其產生表單。
- [js/multichoice.js](https://github.com/h5p/h5p-multi-choice/blob/d9c8cd3077a1728b65802ea037a085d1ec369b66/js/multichoice.js) 實際選答、評分、重試、取得／恢復狀態與傳出事件；calcScore 對已選正答加權、錯答扣權重、最低零分，另有留白及單點模式等行為。因此「多選」顯示方式與「多選如何計分」必須分開裁決，不能假定一套計分通用。

源碼中每個答案在打亂前保存 originalOrder，idMap 將展示順序映回原順序；previousState.answers 及 xAPI result.response 使用這種映射。這可避免同一次題目作答在選項重排後歸到另一個選項。但原陣列位置仍會受作者重排影響；跨內容版本長期分析宜使用真正穩定的 optionId 及 contentRevision，而非將陣列順序當永久 ID。

在 [H5P PHP core h5p.classes.php](https://github.com/h5p/h5p-php-library/blob/8cafe4ddb3c586014152b672908027a61197a6fc/h5p.classes.php) 中，H5PContentValidator.validateText 依 semantics 允許的 HTML 標記及樣式處理文字；validateLibrary 核對允許的 library+版本、遞迴驗證子內容參數、metadata、過濾不允許欄位並檢查子內容 UUID。這比僅以作者表單限制輸入更可靠，但不能推論任何 H5P 包裹都安全：允許的程式庫仍可有漏洞，外部套件不能因符合 schema 而直接執行。

## 2. 從 H5P 提煉自己的通用作者介面

| 層 | 保留 | 不應承擔 |
| --- | --- | --- |
| 型別登錄 | 穩定 typeId、schema 版本、已審核 renderer / validator、依賴與相容性 | 讓任意作者 JSON 引入任意程式 |
| 內容資料 | 穩定 contentId、revision、次內容及選項 ID、文字、媒體來源／授權、條件與設定 | 寫入執行中的唯讀或持久進度 |
| 作者呈現 | 型別專用欄位、選項排序、素材預覽、情境與裝置體驗 | 自行實作另一個評分器或渲染權威 |
| 發布驗證 | 結構、語義、引用、合法操作／成功反例、難度要求及人工試看 | 將 JSON 驗證當玩法或教學品質已通過 |
| 學習會話 | contentRevision、局部進度、穩定觸發 ID、正式評分回覆 | 靠 UI 成功訊號代替權威提交 |

一個型別的預設應有可運作的最小內容，作者只需提供變化；同時允許特殊互動用既有低階構件組合，而非為所有題型造通用全能引擎。內容日後升級應明確處理舊資料、版本差異、引用及既有進度，參見 [資料結構演進](../data-reliability/schema-evolution-and-migration.md)。低風險教育工具可用同一份結構輸出作者、預覽與播放；安全敏感評量應分離答題端公開資料和私有答案／評分規則。

## 3. xAPI：事件表述不是評分、更不是永久玩家進度

[xAPI 1.0.3 文件](https://github.com/adlnet/xAPI-Spec/tree/ca782a1129bc6ae848640ff4e8e262334bdd0ba5) 是舊互通標準，其 README 指向新版 [IEEE xAPI 2.0](https://opensource.ieee.org/xapi/xapi-base-standard-documentation)。本次直接讀 1.0.3 並用以研究架構，**不能據此宣稱支援新版互通規格**。

[Data 部分](https://github.com/adlnet/xAPI-Spec/blob/ca782a1129bc6ae848640ff4e8e262334bdd0ba5/xAPI-Data.md) 的基本 Statement 把 actor、verb、object 作陳述，可另包含 result（score、success、completion、response、duration）、context 和 timestamp。它們各有語義：完成不必然成功、成功不等於精通，分數也不是持續學習成果。匿名統計可不選用可識別個資的電子郵件；需具個體記錄時仍須謹慎處理 actor 的識別符、保存期限及存取，僅用代碼並不等於已匿名化。

[Communication 部分](https://github.com/adlnet/xAPI-Spec/blob/ca782a1129bc6ae848640ff4e8e262334bdd0ba5/xAPI-Communication.md) 要求 LRS 對既有 statementId 不修改原狀態；建議相同 ID 但不同內容回衝突。Statement 原則上不可變，voiding 是另發新陳述令分析忽略指定舊事件，不代表實體永久刪除；Activity 定義、時間戳序列化等有規格例外。因此，若產品需要刪除個資或遵守保留期限，必須另有真實的資料生命週期政策，不能宣稱「void 即刪除」。

[H5P 與 xAPI 官方文件](https://h5p.org/documentation/x-api) 說明 H5P 主要從 JavaScript 提供事件，發布方負責整合 LRS。MultiChoice 的 showCheckSolution 後送 answered，addQuestionToXAPI 甚至帶題幹與正答 pattern，addResponseToXAPI 帶分數與答覆。在正式遊戲中若把含答案和私有互動資訊的事件轉呈客戶端或外部分析，可能直接洩漏題庫。因此：

- 正式資料權威先完成合法交易與結果提交，外部觀測事件其後投影；不得因收到重複 analytics event 重複給獎。
- 事件 key 採穩定 attemptId + transition/type 或獨立具冪等性的 eventId；同 ID 不得以新結果覆蓋。合法新作答另產生新 ID。
- 內容版本是必要分析維度，否則重排答案或更改題幹會使舊紀錄歸錯。
- 資料以必要用途最小化；不要預設蒐集逐鍵輸入、個資、背景瀏覽、題目私有規則或完整聊天內容。
- 不需使用外部 LRS 時，可以只保留適當本機或匿名聚合結果；不能為研究一項互通標準便自動新增第三方依賴與追蹤。

## 4. 研究選擇及證據限制

H5P 適合可移植的獨立互動或組合教材；QTI 著重評量內容、作答與結果交換（見 [評量權威](assessment-authority.md)），xAPI 著重活動資料互通；三者可互補但不等同。若一個既有遊戲已有完整 renderer、資料配置及正式交易權威，優先借鑑分層、版本、作者欄位及事件識別原理，未必應引入 H5P runtime、其套件發布方式或 LRS。

2027-01-02 查閱。MultiChoice 固定 d9c8cd3077a…，MIT（library.json、README）；PHP core 固定 8cafe4ddb3…，GPLv3（LICENSE.txt）；xAPI 1.0.3 固定 ca782a1129…，Apache 2.0（LICENSE）。查讀官方文件與源碼，未安裝、未運行 H5P/LRS、未發布互動、未收集真實學習者資料，未聲稱相容性或安全性實測。表格與自身介面契約是自主歸納，需在目標產品另行驗證。
