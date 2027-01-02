# Web 發布、離線快取與版本一致性

適用於網頁遊戲、PWA、圖文編輯器、資料工具及會長時間開啟的互動產品。**核心要求：某個開啟中的客戶端只能依賴與自身相容的資源、程式與資料契約；發布成功不等於使用者已取得一致版本。**

網路傳輸的封包、byte-range 與內容驗證另見[資源封包與傳輸](resource-pack-transport.md)。

## 分清三種快取

- HTTP 快取依 URL、Vary、有效期限與驗證機制重用回應。RFC 9111 的回應 `no-cache` 可以儲存，但重用前須成功驗證；`no-store` 要求 HTTP 快取不儲存。兩者不代表開啟中的頁面會被重新載入。ETag/Last-Modified 可支援節省傳輸的條件式請求。
- Cache Storage 是應用程式主動管理的 Request/Response 儲存區；Service Worker 可回應 HTTP 快取之外的內容。已寫入的應用快取不會因伺服器改 HTTP 標頭自動消失。不得依賴 HTTP 的 `no-store` 代替應用層敏感資料停快取政策。
- 已執行的頁面本身還保有模組、狀態與資料結構；瀏覽器重新整理、新 Worker 控制權、快取下載完成是不同事件，不能互相冒充。

## 不以 cache-first 當通用解答

|內容|常見策略|適用與限制|
|---|---|---|
|內容尋址的公開靜態資源（同 URL 永不改內容）|長有效期，可使用 immutable；離線已驗證後重用|帶雜湊的路徑不代表舊資源仍存在。發布清理須配合使用期限。|
|入口 HTML、現行版本清單、可變發布指標|依需要重新驗證或網路優先，離線則提供明確的完整舊版|不能拿新版 manifest 配舊版入口；離線不可假裝是最新版。|
|可變公用資料|按業務允許的陳舊程度選 cache-first/network-first 等|資料有效期及錯誤語意取決於用途，不能一律接受舊資料。|
|私人狀態、授權資料、交易結果|由正式資料權威管理，必要時禁止快取、分帳號及會話|不可只用 HTTP 快取或 SW 命中聲稱交易完成。|

RFC 8246 的 immutable 表示回應在其新鮮期限內不會更新，是減少重驗證的聲明，不是永久保存、授權、完整性或離線可用的保證。

## 更新是一個有邊界的流程

1. 每個 release 產生識別碼、必要資源清單及可追溯雜湊。先上傳並核對必要資源，再切換入口指標；避免先發布 HTML、後補缺失模組。
2. 新 Worker 安裝階段準備必要新資源，不能先刪目前仍在使用的舊版。安裝失敗不切換現行入口/控制權；未完整的暫存 cache 可在安全時清除，而非聲稱儲存區整體原子。
3. 依產品性質選擇：預設等舊受控客戶端離開後再生效；或給玩家/使用者在安全點重新載入；或有能力維持相容資源與 writer fence 才提早接管。強制 `skipWaiting` 加 `clients.claim` 可能讓舊 HTML 的後續請求由新 Worker 處理。
4. 舊版不可立即 purge：未關閉的頁面可能在稍後才載入新區域、語言或素材；不只啟動資源需要可用。保留必要舊資源可按受控客戶端、相容支援窗口與儲存壓力清理。不能無限制保留所有版本，也不能只憑當下 tabs 統計保證之後還原的舊頁面。
5. 資料格式演進與資源更新分開驗證：[語義遷移及可攜資料](../data-reliability/schema-evolution-and-migration.md) 的 writer/schema fence 可避免舊版繼續寫新格式。可部署舊程式不代表資料已可安全降版。

## 原始碼證據：Workbox

已唯讀核對 `workbox-precaching@7.4.1`、MIT、固定 Git SHA `4ea3138a120fd2c87389b54130e25f47e0fd7089`（查閱 2027-01-02）：

- [createCacheKey.ts](https://github.com/GoogleChrome/workbox/blob/4ea3138a120fd2c87389b54130e25f47e0fd7089/packages/workbox-precaching/src/utils/createCacheKey.ts)：有 revision 的 manifest 項目以額外查詢參數分隔快取鍵；無 revision 項目假設 URL 本身已版本化。這是快取索引語義，不能由 revision 字串直接推論網路回應真實完整性。
- [PrecacheController.ts](https://github.com/GoogleChrome/workbox/blob/4ea3138a120fd2c87389b54130e25f47e0fd7089/packages/workbox-precaching/src/PrecacheController.ts)：記錄 revision、integrity、request cache mode；逐項於安裝生命週期等待，啟用時比對 manifest 清理不再需要的 cache key。
- [PrecacheStrategy.ts](https://github.com/GoogleChrome/workbox/blob/4ea3138a120fd2c87389b54130e25f47e0fd7089/packages/workbox-precaching/src/PrecacheStrategy.ts)：有 cache miss 的網路 fallback 與 integrity 條件、成功存入判定。這不證明所有舊客戶端都能取得原本的延遲載入資源。

Workbox 能降低重複實作成本，但是否等候啟用、何時清理、如何跨版本兼容及敏感資料策略仍是應用責任；不建議為不需要離線的產品強制引入 Worker。

## 隔離實測：版本名稱仍可能不足

[重現資料](../../experiments/web-release-cache-consistency/README.md)：實際 Chromium 在 localhost、兩代自建頁面與 Worker，舊頁保留開啟。HTTP 標頭 no-store，排除 HTTP 快取干擾；測量的不是 HTTP/CDN 行為。

- 原 URL 重用＋立即接管：舊 HTML v1 取得 v2 資源（HTTP 200），成功載入卻語義錯誤。
- 不可變舊 URL＋立即清除舊 cache 和伺服器舊檔：舊 HTML v1 延遲載入回 404，離線 503。
- 不可變 URL、暫保留兩代快取：舊頁仍讀 v1，新頁 v2，兩者在本次隔離離線情境皆成功。
- 不提早接管：等待中的新 Worker 不破壞舊頁，關閉舊頁才啟用。
- 新版必要資源 404：安裝失敗，舊版仍提供一致內容；不代表失敗暫存 cache 自動清除。

這是實際瀏覽器的受控最小反例，不是正式產品、CDN、桌面 Safari/iPhone、真實 PWA 或持久儲存可靠性的全面驗收。保留舊 cache 的做法也不保證新版 Worker 的所有 API 與舊資料結構相容。

## 同源跨頁內容尋址與資源管理隔離（工程衍生證據）

相鄰應用入口在同一個 origin 及儲存分區時，應共同採用內容 SHA-256 身份，而不是僅共用下載程式或URL。清冊將 canonical path／來源版本／大小／MIME 映射至內容hash；已驗證hash只保存一份，多路徑與release皆可引用。發布清冊須由真正可達程式、動態引用與資產索引自動展開，未知路徑或缺必要資源fail closed；區分目前實際發布overlay、來源raw alias與完整必要包，不以整個資產目錄或副檔名估算。跨域opaque response不能校驗內容，取可讀CORS bytes後verify；投影索引與raw同名不同hash不可互相覆蓋。若project位於共用host的子目錄，將Worker放在該project根、scope不超出project，_Storage與Cache命名也要project-specific_；全量清除下載時不能清整個origin或玩家/用戶的正式資料。資源已儲存不等同已解碼。

[工程衍生真Chromium及可重現原型](https://github.com/franksky1207/wandao-stories/tree/6d1153b3fd8d3b30a7e47f19c910364072cdbb4e/research/u3/supplement/b-engine)：真實5檔、兩個入口與兩代版本，18/18定點含暫停/重載續傳、跨頁未變hash零重抓、兩分頁增量只抓一次、損壞修復、舊版pin、離線重載及clear保護其他project/cache及獨立存檔；獨立複核重新實跑18/18。另[資產稽核](https://github.com/franksky1207/wandao-stories/tree/6d1153b3fd8d3b30a7e47f19c910364072cdbb4e/research/u3/supplement/b-audit)由實際發布清冊、閉包與資產hash識別5,290邏輯檔；同名不同內容raw索引需另列alias。這是全量靜態分類＋小型實際瀏覽器機制測試，非全量下載或實體Safari/PWA驗收；原型重hash有較高成本、Range與ESM、冷啟、quota/fence及GC仍需正式驗收。小檔封包只在量測RTT/請求成本有實益時引入，逐成員verify且不得額外保存整包重複bytes。參考成熟前作[固定程式版本](https://github.com/franksky1207/teacher-hell/tree/77a9536b39fbf266333ff30e2ce9739e15fa4f6c)的cache hash、release marker與pin（原始碼/23定點驗證，非本產品直接套用）；[Service Workers](https://w3c.github.io/ServiceWorker/)、[WebKit Storage](https://webkit.org/blog/14403/updates-to-storage-policy/)、[WHATWG Storage](https://storage.spec.whatwg.org/)。持久許可和quota上限不保證永不被逐出，不同瀏覽器、安裝PWA或private容器不承諾跨分區共用。

### 大規模驗證、清除世代與實際離線傳輸

- 內容驗證應以去重hash為單位，每個未驗/損壞body實際驗SHA及長度；已驗證的同內容不重新傳輸。不以存在cache key當成完整性。避免每次新增檔案重掃全部清冊；單次鍵集合比對、current/active/previous清冊中SHA→大小可計算已儲存內容量，僅未知hash讀metadata。實際browser storage estimate包含其他額外成本，不能與payload大小或解碼記憶體混為一談。完整cold rehash可分4～6等有界工作（依裝置實測而非固定公式），每個工作一次body，取消時等全部工作settle才釋放writer；壞body不能標記已驗。實際IPC與快取讀取成本可能比SHA本身更重要。
- **Cache handle不是名稱本身。** Chromium實測：開啟名為X的Cache物件、刪除X、重新開啟同名X，舊handle仍可寫入其已脫離的舊Cache，新Cache不會看到該內容。跨分頁clear/update後每次writer操作與進場需重新開啟正式名稱、確認active/pending，不能只持有跨世代物件。fallback租約續期須只允許未過期本owner續期，失效的舊owner不能在後繼寫入者離開後重獲續期；每次持久狀態切換前重新驗fence。保留活躍版本pin及最近可回復版本，回收已離開客戶端的pin與無引用內容。
- 離線測試不只切DevTools/Playwright offline開關：Worker請求可能仍到測試HTTP伺服器；讓真傳輸層拒絕連線並量測成功response bytes不增加，再關閉及重開browser、啟動既有安裝、驗證整體流程。另做同長度壞內容、部分下載取消、寫入QuotaExceededError注入、活躍舊頁及實際存檔隔離。故障注入是可重現反例，非真OS配額／Safari驅逐測試。

[正式工程衍生來源與可重現驗證](https://github.com/franksky1207/wandao-stories/tree/953ad37af3cb31ab547993a142b7623ab9972075/tests/resources)：正式清冊5304邏輯/5303 unique hash、約627.962MB，確實逐檔驗證。先前全hash串行實測約42.667秒，同一完整已下載Chromium profile 4有界工作隔離計算15.190秒、5303/5303、0壞hash，觀察in-flight body大小峰值4,052,604B；這不是端到端總延遲、RSS或真機效能。正式gate另須量測版控、UI、實際進場。原本5檔小型隔離例仍保留為反例，不以此替代正式大規模測試。來源為使用者自有程式，未複製第三方實作或遊戲規格。


### 儲存估算、持久收據與完整性的證據階梯

依 [WHATWG Storage Standard §4–8](https://storage.spec.whatwg.org/)（2027-01-03查閱），預設 local storage bucket 為 best-effort；persistent-storage 許可可改變清除政策，不是磁碟容許量或內容完整性承諾。estimate usage/quota 是實作估計，受去重、壓縮、反指紋處理及實作影響。不要把 quota − usage 當已保留的磁碟空間。[WebKit 官方 Safari 17 起的政策](https://webkit.org/blog/14403/updates-to-storage-policy/)（2023-08-10）：瀏覽器App的origin quota最高約總磁碟60%，整體80%；非瀏覽器App分別15%、20%；home-screen standalone採與瀏覽器相同的上限類別。這些是該政策的最高上限，不保證實際可寫，不能由相同配額推論Safari與PWA資料一定共享。WebKit資料淘汰通常按origin，故適合以專案命名隔離主動清除，但同origin其他專案仍可能因瀏覽器淘汰共同失去資料；命名不是不可信腳本間的安全界線。重要使用者資料應提供獨立匯出/復原管道。

比對 [Service Worker 1 Cache Batch Operations](https://w3c.github.io/ServiceWorker/v1/#batch-cache-operations) 及 [IndexedDB 3.0 §2.7](https://www.w3.org/TR/2026/WD-IndexedDB-3-20261029/)：Cache批次操作失敗可還原該批次，但數次獨立Cache操作、IDB資料交易和Cache內容沒有共同transaction。IDB strict durability是更保守的commit提示，不保護另一個Cache、更不等同跨儲存媒介備份。故先寫並驗證所有body、最後以release receipt發布指標；崩潰於切換前可回復既有release、掃描未引用body，在安全writer fence下續傳/回收。清除及修復要單獨處理世代／pin，避免拆開的指標和資料被當成同時成功。

**已驗證收據只能證明過去。** 實際 [localhost Chromium 隔離反例](../../experiments/cache-integrity-evidence/README.md) 使用48個256KiB內容及strict IDB書記：同key、同長度位元覆寫後，收據成立、鍵集合完整、storage estimate相同，只有逐body SHA發現錯誤；刪除一檔或清除全部資源cache後，舊IDB仍稱完成。本次鍵比對快於全hash，但答案強度不同。若要求「每次啟動所有必要內容皆實際驗證」就不可用歷史receipt或鍵存在取代；若產品另有裁決採快速入口＋延遲驗證，應明確只表示已安裝且鍵可見，載入未驗內容之前用同一份已校驗bytes提供使用、遇失敗停止並修復、不可先執行未驗程式，亦不可稱已全量驗證。必要模組及高風險可執行資源可獨立優先檢查，但不是放寬既有安全規格的通用理由。抽樣只能偵測部分故障；若N檔中恰有k壞檔、不放回抽m檔，漏檢率為 C(N−k,m)/C(N,m)；若只壞一檔，抽10%仍漏90%，且真實故障不必均勻隨機。

**可操作的UX判斷**：用清冊去重缺失bytes與必要保留release的增量高峰預估空間，加上可量測metadata／暫存更新成本；不要顯示假精準或承諾容量。分開「已驗下載量」「實際應用命名Cache估計」「瀏覽器origin估算」（可能包含存檔與同origin他品）。每批寫入捕捉quota error、停在可續傳點並尊重活躍舊版，不以吞掉例外或刪除所有local data換取成功。若使用者拒絕/UA不授予persistent，提示可復原及備份，不阻擋合法線上使用，除非產品明確要求離線契約。對 cache 清除後估算尚未下降，不自動宣稱清除失敗或誘導刪除其他專案，依邏輯鍵與實際下一步寫入結果判斷。

## 發布前後如何收集證據

- 區分建置來源 commit、產物 manifest、部署版本、實際公開頁與客戶端控制的 Worker；診斷可記錄 release ID、cache/manifest 版本、實際回應資源 hash、失敗原因（不收集私人狀態），與[可觀測性與長尾診斷](observability-and-tail-latency.md)互補。
- 驗證新開頁與長時間舊頁、跨頁接管、延遲載入、更新中網路中斷與必要資源缺失、已快取離線與尚未快取離線、舊寫入者拒絕、重新載入及安全點退出。
- 將使用者視角的完整播放／遊玩／資料操作和內容正確性納入驗收，不能只看 HTTP 200、發版工作綠燈或 DOM 已載入。
- 除非有明確使用情境，避免大量資產預快取；量測首入下載、Cache Storage 相對增量、離線必要性、淘汰後恢復，以及跨版本保留成本。瀏覽器可因儲存壓力淘汰資料，重要資料須另有匯出/備份。

## 來源

- [RFC 9111 HTTP Caching](https://www.rfc-editor.org/rfc/rfc9111.html)，2022，§5.2.2.4–5.2.2.5。
- [RFC 8246 HTTP Immutable Responses](https://www.rfc-editor.org/info/rfc8246/)，2017。
- [Service Worker lifecycle](https://web.dev/articles/service-worker-lifecycle)，安裝、等待與接管說明。
- [Workbox 原始碼及授權](https://github.com/GoogleChrome/workbox/tree/4ea3138a120fd2c87389b54130e25f47e0fd7089)，上述版本 MIT（僅閱讀，未執行或引入）；官方 [PWA Update](https://web.dev/learn/pwa/update)。
### 資源閉包是實際可達性＋回應契約，不是一次成功開頁的請求清單

離線下載、可延遲載入的遊戲／應用、內容擴充及跨入口共用，應分清「邏輯用途及解析來源」「完整 URL/representation/MIME」「已驗證body hash」。資源 ID 可別名共用同一內容，但每個合法路徑／請求仍須回應該用途的類型和契約；相同 pathname 的不同 query 也可能是不同內容，除非正式規則能證明某個 query 只作 cache buster 且語義相同，不可任意去除。CSS 外部樣式相對 URL 以 stylesheet 為基準，JS `import.meta.url` 以模組為基準；[CSS Values 4](https://www.w3.org/TR/css-values/)、[WHATWG URL](https://url.spec.whatwg.org/)及[HTML module script](https://html.spec.whatwg.org/multipage/webappapis.html)分別規範解析及模組載入，模組的 MIME 檢查會使錯誤 Content-Type 直接無法使用，即使 bytes 完整。

成熟工具例：Vite main [744c1c3c](https://github.com/vitejs/vite/tree/744c1c3c6a98234674b51a081467c4c17e16337f)，`packages/vite/package.json` 8.5.0-beta.0（開發快照、非採用建議、[MIT](https://github.com/vitejs/vite/blob/744c1c3c6a98234674b51a081467c4c17e16337f/LICENSE)）。[manifest.ts L18–68、L123–166](https://github.com/vitejs/vite/blob/744c1c3c6a98234674b51a081467c4c17e16337f/packages/vite/src/node/plugins/manifest.ts#L18-L68)清楚分開 static/dynamic imports、CSS、asset、worker，後段依 emitted bundle metadata 補充。[assetImportMetaUrl.ts L82–117、L140–167](https://github.com/vitejs/vite/blob/744c1c3c6a98234674b51a081467c4c17e16337f/packages/vite/src/node/plugins/assetImportMetaUrl.ts#L82-L117)把可分析的組合字串轉 finite glob，找不到時保留 runtime URL 並警示（[後段](https://github.com/vitejs/vite/blob/744c1c3c6a98234674b51a081467c4c17e16337f/packages/vite/src/node/plugins/assetImportMetaUrl.ts#L140-L167)）；[workerImportMetaUrl.ts L203–246](https://github.com/vitejs/vite/blob/744c1c3c6a98234674b51a081467c4c17e16337f/packages/vite/src/node/plugins/workerImportMetaUrl.ts#L203-L246)只對特定 `new Worker(new URL(...))` 形式處理，動態 template 路徑會報錯。[官方 backend manifest](https://vite.dev/guide/backend-integration)、[asset](https://vite.dev/guide/assets)、[feature](https://vite.dev/guide/features)說明 lazy imports 和不納入同一 hashing 流程的 public 目錄等。這些是實碼查閱，未裝／執行 Vite；生成 manifest 有工具支援範圍，不等於任意資料內 URL、遠端配置或執行期字符串皆會被自動完整收錄。

本庫[資源閉包隔離實驗](../../experiments/web-release-cache-consistency/resource-closure.cjs)（Node24.24.0、Playwright1.62.1、真 Chromium151.0.7922.34，本機 HTTP，`CHROME_PATH=自有Chromium路徑 node experiments/web-release-cache-consistency/resource-closure.cjs`；[原始結果](../../experiments/web-release-cache-consistency/resource-closure-results.json)），手工宣告同一 fixture 的有限 graph 及合法變體，不宣稱通用 JS 靜態分析或真正 SW／離線：

- entry→ESM常規及延遲依賴、CSS `@import` / `url`、srcset 1x／2x、worker 模組及其 fetch、兩個具不同語義的 query、兩個相同 bytes 但不同 MIME 的別名，共15 logical path/14 unique hash，2,386/2,354 bytes；有一份原始開發資料不在閉包；未宣告的必要路徑直接拒絕生成完整清冊。
- DPR1首次開頁成功，只觀察到9個 URL；依這份清單允許請求，在 DPR2＋執行 Advanced 時兩個404（高解析圖片、延遲模組），圖實際解碼失敗、活動不能進入。其餘四個延遲依賴未到達，不是已驗。用完整聲明閉包，DPR2圖成功、worker 及14次必要請求全200，合法結果 `SHARED:rich`；此輪不需DPR1圖，先前與本輪合計才觸及15 logical URLs。
- 錯誤把單一 hash body 的第一個 MIME 當共用 Response header，後續同 hash 的 `.mjs` 回 `text/plain`，全部 HTTP 200 卻無法啟動；按別名回各自合法 MIME 時才成功。另一錯誤把 query 直接移除，請求 `variant=rich` 得同一路徑的 `lite` 內容，全部200且可以運行，但結果 `SHARED:lite` 不正確。兩次執行記錄逐 bytes 相同。

有價值的實作模式：公開唯一 release 由「建置工具明確輸出圖＋資料 schema 可枚舉的合法路徑／變體擴充＋必要 raw alias」生成；保留起始入口、引用基準、輸出路徑、hash/size、用途適當的 media metadata。內容地址層只去重body，URL→representation→hash及必要回應欄位保持獨立；記錄禁止不明執行期引用與有效外部明確例外。再以實際多情境瀏覽器／服務器請求與合法最終結果核對，發現未知請求應定位來源或正確分類，不能默默回最新版網路資源；也不能因一輪沒有請求某資產就刪除它。對使用者內容、自訂模組或真正無限動態來源，須另有明確允許範圍與依賴契約，不能保證全量下載所有未知未來資源。與[下載封包及表示](resource-pack-transport.md)、[資源準備和解碼](asset-readiness-prefetch.md)、[產物來源及真實 hash](../ai-engineering/artifact-provenance.md)相互補足。
