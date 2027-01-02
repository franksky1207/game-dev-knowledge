# 可觀測診斷：關聯事件、長尾延遲與負責任抽樣

適用於遊戲跨系統操作、網站／App、資料處理、AI工作流與後端服務。目標是以少量有意義證據定位實際失敗與延遲，而不是多跑一萬個無關測試、紀錄所有原文，或只以平均 FPS／時間宣稱整體品質。

## 一、診斷應連接操作與權威結果

| 觀測訊號 | 用途 | 不能取代 |
|---|---|---|
| Metrics（計數／時間分布／資源） | 趨勢、成功失敗率、SLO、記憶體或長尾，低頻長期觀察。 | 一筆操作的具體因果及資料安全證明；毫無語義的高分辨率不等於有效診斷。 |
| Trace（一次操作的因果／階段） | 串起開始、等待、資料讀取、計算、權威交易、視覺更新、資源載入，查哪一階段出現瓶頸。 | 真正業務收據、不可重複性、正式存檔或合法授權。 |
| Log／事件（結構化結果與錯誤） | 明確事件 ID、結果、原因類型、版本、必要幾何／狀態等重現條件。 | 未涵蓋的錯誤、真實體驗與「資料已保存」等承諾。 |

自行整合：一個使用者意圖可分成獨立的 **operationId（正式意圖）**、**traceId/spanId（一次流程診斷及階段）**、**viewGeneration（呈現／資源擁有者）**。operation 重試可有相同業務 ID 但不同 trace；trace 僅用於確認因果關聯，不讓觀測 id 充當業務去重、授權或身份驗證。每個 span 保存開始、結束、結果、來源版本、合法簡化情境與必要關聯，不直接放完整輸入、密碼、個資、文件正文、存檔；用受控資料權威引用或合成資料重現。實際交易查回見[原子命令](../data-reliability/atomic-command-persistence.md)，視覺世代分離見[非同步生命週期](../data-reliability/async-lifecycle-and-replay.md)。

單次異常的除錯順序：先固定可比較的版本／情境與合法操作 → 找出 trace 中最長或錯誤階段（包括排隊、外部等待、背景／前景、取消及分頁接管）→ 查正式結果是否提交 → 用同一最小重現再比較。若無跨服務場景，不必直接佈署大型 OpenTelemetry/Collector 系統；簡單明確的本機結構化事件及少量統計即可開始，具體採納才需要評估效能和維護成本。也不強制為所有業務事件建立 trace。

## 二、因果上下文與跨程序傳遞

[W3C Trace Context Recommendation](https://www.w3.org/TR/trace-context/)規範 traceparent / tracestate 等跨服務資訊。可把父子 span 連結到同一 trace；其入口 header 由外部輸入，須驗證及限制，不能信任它當使用者身份、權限、完整資料真相或強迫昂貴抽樣。IDs 應隨機且與個資無關。跨 origin／外部廠商不必要的追蹤資料不自動外送；[OpenTelemetry Baggage](https://opentelemetry.io/docs/concepts/signals/baggage/)能跨服務傳送補充 key-value，這也會放大隱私和資料洩漏風險。權威收據、使用者身份、權限與跨域資料用途要另行控制。

**實際查閱：** OpenTelemetry JS main [a1964c4](https://github.com/open-telemetry/opentelemetry-js/tree/a1964c49a33c94bad4b89a8639a805c1a8849e7f)，context-async-hooks 3.2.0，[Apache-2.0](https://github.com/open-telemetry/opentelemetry-js/blob/a1964c49a33c94bad4b89a8639a805c1a8849e7f/LICENSE)，2027-01-02。

- [AsyncLocalStorageContextManager.ts](https://github.com/open-telemetry/opentelemetry-js/blob/a1964c49a33c94bad4b89a8639a805c1a8849e7f/packages/opentelemetry-context-async-hooks/src/AsyncLocalStorageContextManager.ts#L60-L95)使用 AsyncLocalStorage.getStore 取得當前 context，再以 run 封裝指定 context 內執行的函式；另外對 function/event emitter 有綁定責任。這是將非同步重疊工作隔離的方法，不是用一個 process-global currentTrace。
- [W3CTraceContextPropagator.ts](https://github.com/open-telemetry/opentelemetry-js/blob/a1964c49a33c94bad4b89a8639a805c1a8849e7f/packages/opentelemetry-core/src/trace/W3CTraceContextPropagator.ts#L40-L110)實際有 header 長度與格式解析、有效性檢查、inject suppression 及 extract remote context。此為傳播與解析，不代替安全授權或所有跨 worker 資料傳遞。

本庫[非同步及延遲診斷實驗](../../experiments/trace-and-latency-diagnostics/README.md)實際用 Node 內建 AsyncLocalStorage，控制兩個 Promise 的完成順序。套兩種完成順序各2操作，全域 currentTrace 每組均串錯1件，隔離 context 每組皆0。未執行 OTel 套件，未測實際分散式 Trace、worker propagation 或正式產品。

## 三、長尾、排隊及失真：不能把平均分位數當全體分位數

p95 是某分布在指定期間和樣本域中的95%分位，不是最大值、合格率或每個子群體 p95 的平均。使用者等待時間從其意圖發生到可信任結果可用，通常包括**實際等待／排隊**、計算／I/O、頁面呈現，不應只測裡面最方便計時的純函式。對跨流程應記生成、啟動、完成及取消／逾時等，計時使用適當單調時鐘（wall clock 可用於事件日期，但裝置時鐘變動不能扭曲流程耗時）。

[Prometheus Histograms and summaries](https://prometheus.io/docs/practices/histograms/)區分 client 端 streaming quantiles 與 bucket counts。若多服務要合併全體 quantile，不能將群體 quantile 直接平均，即使依樣本量加權也不行；可保留合併分布／相容的 histogram counts，再依相同單位及桶邊界估計總分位，且分桶有插值誤差。小型實驗可存原始測量、直接計算排序的真分位。對重要稀有錯誤或傷害極大的尾事件，不只報 p95，亦報分布、最大值、錯誤數、超標機率及不同情境。如 histogram 桶過粗，SLO 附近的估計也會變得不可靠。

**Coordinated omission（協調遺漏）：** 當負載產生器等上一個回覆才發下一個，而真實工作有固定到達機會，故障繁重時反而漏掉原本應等候的請求。此非測量隨機誤差；錯誤的負載機制系統性地少測最糟的等待。[HdrHistogram 文件](https://hdrhistogram.github.io/HdrHistogram/)提供紀錄延遲分布與 expected interval 補償方法。實際查閱 HdrHistogram main [de84b0a](https://github.com/HdrHistogram/HdrHistogram/tree/de84b0a7de2378abfc405da503bf4898e84ea98e)（pom 2.2.3-SNAPSHOT；[CC0／BSD-2-Clause 雙授權](https://github.com/HdrHistogram/HdrHistogram/blob/de84b0a7de2378abfc405da503bf4898e84ea98e/LICENSE.txt)），[AbstractHistogram.java](https://github.com/HdrHistogram/HdrHistogram/blob/de84b0a7de2378abfc405da503bf4898e84ea98e/src/main/java/org/HdrHistogram/AbstractHistogram.java#L579-L589)依已知預期採樣間隔補上遺漏的遞減值。此是對已知負載模型的估計，不能將補出來的樣本冒充實測。若真實使用情境本就只能等上一動作完成才下一動作，closed-loop 是可能合法的工作負載，需依使用目的選，不能一律要求 open-loop。

小型合成實驗（非真效能測試）：

- 940筆10ms＋60筆1000ms，兩群 p95=10/1000；算術平均505ms、樣本數加權平均69.4ms，**合併全體 p95 實算1000ms**。
- 同一虛構服務每筆10ms，在600～1000ms暫不可用；固定20ms到達（100次）與單客戶等回應再想10ms（80次）。兩種純 service p95 都10ms；固定到達端到端 p95 360ms，closed-loop 10ms（但 p99 410ms）。模型顯示 queue 與漏發如何掩蓋尾部，不代表兩種負載模式是同一公平 benchmark，也不代表任何正式產品有400ms卡頓。

## 四、抽樣與隱私：保留最有價值的錯誤，不扭曲分母

OpenTelemetry 官方 [Sampling](https://opentelemetry.io/docs/concepts/sampling/)描述 head sampling 與 tail sampling。前者早期決定留不留 trace，成本較低但可能在知道錯誤之前就丟掉；後者可利用完成後的錯誤／延遲條件選擇保留，但需要彙整、緩衝、傳播及記憶成本。兩者皆可合理，有條件結合，但錯誤及長尾被抽樣偏好後不能把已選 traces 直接計算成全體錯誤率。

本庫測定 1000 個合成事件、10個錯誤，固定雜湊 1% head threshold 實際留13且0錯誤（理想獨立 Bernoulli 1% 採樣時漏掉10個錯誤的機率為約90.4%）；採「全部錯誤＋其餘按原門檻」的尾抽樣留23筆、10錯誤。真正錯誤率1%，尾抽樣中的錯誤佔比43.5%，不能混報。此為理想合成分布與簡化選擇方法，非實際 OTel collector 效能或抽樣品質評級。

通用做法：低成本整體計數／直方圖保留必要分母與所有錯誤碼，trace 另保留有解釋價值的慢請求、失敗、邊界及少量平常成功樣本；設定單筆／期間容量、資料留存和可見性，對過載時的 dropped spans/records 另有可靠統計。Trace 隨機 ID 不宜直接變成每使用者高基數的 metric label；避免不必要的敏感 baggage、完整輸入、環境路徑、query 參數、原始錯誤正文。跨應用匯出依[用途最小化](../security-privacy/bounded-import-and-data-minimization.md)投影及權限，能本機診斷則不無故外送。

**主要來源與證據：** 2027-01-02 查 W3C Trace Context、OpenTelemetry Signals／Sampling／Baggage 官方資料、Prometheus Histograms and summaries、HdrHistogram 及 OpenTelemetry JS 記載之固定SHA實碼與授權。均未執行外部框架；本庫兩次可重現的合成分布及 Node 真非同步 context 實測，不代表網路、真機、真遊戲、instrumentation overhead 或人類使用品質已驗收。

工作量、佇列與較長任務的優先調度機制另見[有界工作及公平性](bounded-work-and-fairness.md)。
