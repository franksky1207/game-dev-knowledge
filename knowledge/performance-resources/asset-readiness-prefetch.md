# 資源載入的可用性契約：優先度、預取、快取與世代安全

> 證據：PixiJS v8.14.0 固定原始碼、Web API 規範／官方平台文件，及獨立合成排程模型。非實際網路、瀏覽器或正式產品效能基準。

## 一、拆解「畫面已準備好」

下載完成不一定可以立即呈現。依 UI、遊戲與互動工具，資源生命周期可能為 URL/版本解析→HTTP bytes→解碼／轉碼→GPU upload／字體與 layout→首張正確顯示。同一資源可能有網路快取、已解碼 CPU cache、GPU cache；三者分離，不以一個 loaded 布林代表全部。測量快取命中與每段時間，才知道真正要改善哪一段。

整個產品是一張**資源需求圖**，不是一份啟動時全部先載的清單。按「真正影響使用者當前行動的需求」劃分：

- 最小可互動／可正確辨識資源：核心邏輯狀態、可操作控制、必要字體／圖面，必須先到達可呈現品質；若缺圖會破壞任務辨識或互動，不可用錯背景、假文字或空白畫面冒充完成。
- 共用核心與當前頁場景：留存共用、常駐且界線明確；在同頁逐步載入較少使用的內容或高品質版，保留原錨點及穩定布局。
- 下一步高機率候選：從玩家已選意圖、實際行為、局部路徑／可能下一頁推測；有限度預取，不先載完整知識館、角色全部裝備或任意遠期場景。
- 非本次使用／裝飾性內容：一開始不預取，或在有實證的空閒／省電條件符合時才啟用。低速網路、低記憶體、使用者省流量偏好或負載高時應可停用推測性工作。

最基本的 UX 對比「首次可操作」、「每次切換的可用延遲」、「最差卡頓」、「浪費流量」、「可以取消」，不以假轉圈等待時間、人為延遲或單純把 assets 提早放入 fetch queue 作為成功。

## 二、成熟引擎的原則及限制

PixiJS 的 Assets/Resolver/Loader 將 alias與實際 URL/格式/解析度選擇分開，manifest bundle 宣告場景需求。Loader 按絕對 URL 的 in-flight promise cache 去重，失敗會清 cache 並依指定策略重試或拋錯；卸載會等待 promise，刪 cache 再交 parser 釋放。須提防：同 URL 不代表所有參數、授權或版本都相容，cache key 及所有權需設計；bundle ID 不是天然引用計數。

BackgroundLoader（固定 v8.14.0）_maxConcurrent=1，add 將工作放入 _assetList，_next 用 pop 取工作；active=false 停止排下一個、**不取消已在執行的 load**。Assets._mapLoadToResolve 暫時停 background queue，foreground await 回來再恢復。因此「高優先度」不能承諾瞬停目前的背景大檔。該版 source 有值得檢查的負向路徑：await foreground load 前關閉 active，後續恢復不在 finally；若拋錯，從這個函式單獨看會跳過恢復。BackgroundLoader._next 的 await 後旗標復位也不在 finally。這是固定原始碼控制流程觀察，未執行錯誤注入、不宣稱最新產品有該缺陷；採納時應驗證前景錯誤、並行前景、重試後背景是否能恢復，以及避免 stale release。

對 Web 平台的對應：fetchpriority 只是相對優先提示而非嚴格排程；load completion、HTMLImageElement.decode()、首次 GPU upload 各不同；AbortController 可請求取消 fetch/response body，不表示已提交的非同步解碼、worker 或 GPU 資源通通取消成功。ArrayBuffer/ImageBitmap 可移交 owner 至 worker 或 main；transfer 之後原 owner 不再能存取同一份，已失效的獨占 ImageBitmap 可 close，必要時讓底層 renderer 正確 dispose，而不是只清 JS 查詢表。

## 三、資源世代與多所有者安全

適用「快速換頁、返回、長列表、場景重訪、多個 UI 同時共享圖庫」的通用小型設計模式：

1. 變更先產生新 generation/requestId，列出當前有效目標所需的 asset keys。舊畫面可以在安全邊界自然留到新畫面必要資源可用，或呈現可取消提示，不需要早退場造成閃白、舊任務繼續播音或錯畫。
2. 實際下載／解碼對相同安全 key 共用 promise；每個消費者保持獨立令牌、引用與取消權限。一個 consumer 離場不得直接 abort 另一個仍需要的資源。同 URL+資產 revision/variant+解碼選項若會改結果，就不能當一份資料。
3. 每個 await 回來後重新檢查場景世代、需求與 owner；失效的完成可作合法全域 cache，但**不可綁回舊畫面、替新場景開始播放音訊／特效或改動權威狀態**。失效的獨占資源沒有 cache 價值時立刻釋放。
4. 前景 pin 住當前資源，準備下一個必要資源時預留兩畫面共存及 decoder 暫存的記憶體；ready 再原子切換 owner。卸載前確認所有有效引用已解除，寫入 generation-aware release，避免舊 request 釋放新 request 同 key 的資源。
5. 背景推測性工作有硬限制（數量、bytes/resident 風險、同時 decode、任務時間、最近意圖）；前景工作 arrival 即提高優先級，必要時允許低成本可中止下載。不能中斷的 CPU decode 仍要限制排隊和工作量。
6. 失敗時清 in-flight cache、釋放暫存、可從安全邊界重新試行；狀態復原宜使用 finally 與持有令牌檢查或 counter。查清錯誤才 retry，有限度退避，不讓背景預取的錯誤阻塞使用者必要資源。

這是可自行實作及比較的設計模式，不能把渲染資源是否 ready、呈現中斷或 asset cache miss 當成平台交易是否成功的權威。參考 [領域事件與視覺代理](../game-systems/authoritative-events.md)；資源狀態與領域存檔是不同生命週期。

## 四、三種預取策略的可重現合成模型

[獨立排程實驗](../../experiments/asset-prefetch/README.md) 對8組合成場景資源、56MiB resident cache、可重用的理想傳輸快取、單一無法中止的串行 transfer+decode 服務器，施加三組固定使用路徑（可預測、偏離預測、快速中斷）。比較按需、空閒先載全目錄、只預測下一候選且不預先淘汰 resident 的限制預取。預測只看當前畫面，不讀取未來實際路徑。

| 路徑／策略 | 切換延遲 p50/p95 ms | 顯示／取消數 | 未曾請求之推測網路 KiB | resident eviction |
|---|---|---|---:|---:|
| 可預測／按需 | 313/703 | 10/0 | 0 | 3 |
| 可預測／全目錄 | 24/512 | 10/0 | 1560 | 10 |
| 可預測／限定下一項 | 0/703 | 10/0 | 0 | 3 |
| 偏離預測／按需 | 386/795 | 10/0 | 0 | 8 |
| 偏離預測／全目錄 | 57/872 | 10/0 | 0 | 12 |
| 偏離預測／限定下一項 | 313/795 | 10/0 | 0 | 9 |
| 快速中斷／按需 | 386/1337 | 6/5 | 0 | 6 |
| 快速中斷／全目錄 | 42/1067 | 9/2 | 360 | 10 |
| 快速中斷／限定下一項 | 145/1067 | 7/4 | 0 | 6 |

**觀察與教訓**：全目錄預取可能在小可預測目錄的尾延遲或快速切換中優於受限策略，不可武斷拒絕；但可預測路徑中浪費 1560 KiB、淘汰更多，偏離預測的 p95 反而劣於按需。限制下一項對可預測路徑可降低典型延遲不增加傳輸 bytes，對偏離路徑價值下降。三策略因首場都只先載必要第一場，初始可用延遲都是459ms。前景被背景工作阻擋是模型中觀察到的負擔，且所有策略快速中斷都需世代正確性檢查。策略選擇是應用場景、真實路徑、網路和記憶體價格的實證問題，不該以「預取命中率高」作唯一目標。

限制：每個場景在本模型視為一組必要 bundle，真實系統可平行載入及漸進顯示；in-flight decode/transport 記憶體未計（resident峰值上限不是裝置峰值），encoded cache 理想無上限，沒測真實 CORS/CDN/瀏覽器、UI、GPU 或耗電。p50/p95 只算顯示完成之請求，必須同時看取消數，不能單比延遲。未曾請求 bytes 不含曾點擊但取消的浪費；blockedBySpeculativeMs 是每次請求曝露於未完成 speculative 工作的加總，重疊可能重算。程式檢查無舊世代顯示逆序、全部 request 已完成或取消、resident cap 未破；並不證明任何現成引擎的並行安全。這些模型參數與工作數不是產品固定規格。

### 限時互動的原子可見門檻（工程衍生隔離實證）

限時問答、操作評量等產品，準備階段不能洩露題面再延後倒數，也不能在圖片慢載或字型重排期間開始扣時。將當前必要內容以不可見、不可互動狀態準備，同一世代核對圖像解碼、字型及完整配置、所有作答控制，再原子揭露並啟動唯一權威時鐘；載入／幾何不足安全取消且不記成功／失敗成績，不能靜默縮字、提供錯圖或在旋轉後重給一次作答時間。雙rAF只證明已跨過渲染機會，非實體像素或人類理解證據。從[W3C CSS Font Loading ready](https://www.w3.org/TR/css-font-loading-3/#font-face-set-ready)與[HTML圖像解碼](https://html.spec.whatwg.org/multipage/embedded-content.html#dom-img-decode)核對字型及圖像就緒語意。

工程隔離案例以六種Chromium視口×7種圖文類型真操作，第一輪窄屏7/42拒載、修整布局後42/42；注入850ms必要圖片延遲時保持原完整10秒且題面未曝光、實際逾時約10.024秒，錯圖與取消不結算。刻意過長題面仍有四個窄視口拒載，故作者端須有長內容反例與裝置覆蓋。這不是正式產品或真人學習成效、Safari或全部內容可讀證明。[固定研究來源及可重現腳本](https://github.com/franksky1207/wandao-stories/tree/d2b1b6f4c2d4d03c4cdd638932af97f52e407a9a/research/u3/c)。

## 五、實際驗收方法

- 每次 operation 用單調時計標注 intent、request start、response end、decode／transcode、upload、合法 ready、首張正確可操作的呈現及取消；用實際畫面查白屏、舊 scene、幽靈動畫與布局位移，不能僅用 Promise resolve 判可用。
- ResourceTiming 的 transferSize 是網路傳輸與頭欄近似值，encodedBodySize/decodedBodySize 描述 HTTP content-encoding（gzip/br 等）前後，**decodedBodySize 不是解碼後的圖像像素 bytes**；跨來源缺適當 header/T-A-O 時可能為0，不可因此斷言 cache hit。HTTP disk/cache 命中與已解碼命中分開。
- 冷快取、熱快取、離線或不穩網路、快速切換、長 client session、取消後再回原頁、資源錯誤後恢復、不同解析度/裝置，測真實首張可用延遲 p50/p95、失敗及取消率、資源浪費、峰值、畫面品質。Chrome Long Animation Frames 可提供 >50ms frame 工作細節，但不是所有瀏覽器統一能力，需以 rAF frame timing 等搭配實測。不到50ms也可能明顯破壞120Hz或低階手機。
- 若不能量實際 GPU 記憶體，標示估算與工具所見的 JS/CPU/GPU 範圍，不能把 JS heap 當總記憶體。

## 來源與版本

2027-01-02 查閱。未執行外部程式；本庫合成實驗獨立撰寫。

- PixiJS v8.14.0 固定 [4cfcbc08446c1cc2480f00124474e892dd6a4e4b](https://github.com/pixijs/pixijs/tree/4cfcbc08446c1cc2480f00124474e892dd6a4e4b)，[MIT license](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/LICENSE)，實讀 [Assets.ts](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/assets/Assets.ts)、[BackgroundLoader.ts](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/assets/BackgroundLoader.ts)、[Loader.ts](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/assets/loader/Loader.ts)、[Resolver.ts](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/assets/resolver/Resolver.ts)。官方 8.x [Manifests and bundles](https://pixijs.com/8.x/guides/components/assets/manifest)、[Background loader](https://pixijs.com/8.x/guides/components/assets/background-loader) 及 [Resolver](https://pixijs.com/8.x/guides/components/assets/resolver)，新版實作不由舊版推定。
- Web API [AbortController](https://developer.mozilla.org/en-US/docs/Web/API/AbortController)、[HTMLImageElement.decode](https://developer.mozilla.org/en-US/docs/Web/API/HTMLImageElement/decode)、[fetchPriority](https://developer.mozilla.org/en-US/docs/Web/API/HTMLImageElement/fetchPriority)、[Transferable objects](https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API/Transferable_objects)、[ImageBitmap.close](https://developer.mozilla.org/en-US/docs/Web/API/ImageBitmap/close)、[Resource Timing](https://developer.mozilla.org/en-US/docs/Web/API/Performance_API/Resource_timing)；[Chrome Long Animation Frames](https://developer.chrome.com/docs/web-platform/long-animation-frames)。持續演進的規格／文件，按採用版本核對；API 本身不證明實際效能。
