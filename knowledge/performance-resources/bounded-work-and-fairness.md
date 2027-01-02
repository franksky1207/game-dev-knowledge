# 有界工作排程：背壓、延遲、資源與公平進度

多個下載、資產解碼、AI研究子工作、即時互動及後端工作常有不同耗時及資源。目標不是固定所有工作者數量或永遠最大吞吐，而是避免 producer 速度超出可吸收負荷、互動被長工作卡住、低優先工作永遠未進展，並保持取消及結果權威安全。

## 一、先控制進入速度，再談佇列大小與同時執行數

- 真正需受限的是**尚未送入的生產、等待送入的 payload、佇列內、執行中、完成但尚未交付**等各自可能保留的物件；單一佇列長度或 concurrency limit 未必涵蓋上游建立的所有 tasks／promises。對圖像／檔案等變長項目另依 bytes 或實際記憶體成本估算，不只限制數量。
- 能停止的 producer 遵守背壓（等容量後才繼續讀取／產生）；不能停止的來源需有明確有限 admission、拒絕／逾時、合併或可恢復落盤策略。可合併、過期、丟棄的是具正式語義允許的工作，例如同一畫面過期預覽；正式交易、不可遺失輸入、合法進度不因過載就直接刪除。給可操作狀態與重試理由，勿宣稱等待無限就是可靠。
- 測量 queued/pending producer、in-flight work、尚未確認結果、age、排隊時間、失敗、過期、被拒或合併各層分母；看 queue empty 或已接受100%不表示真正完成。釋放唯一 writer 前須等待所有可能寫入者的合法停止邊界，詳[非同步生命週期](../data-reliability/async-lifecycle-and-replay.md)。完成及錯誤證據按 [可觀測診斷](observability-and-tail-latency.md)保留，而非只看 throughput。

成熟協定例：[Reactive Streams Subscription](https://www.reactive-streams.org/reactive-streams-1.0.0-javadoc/org/reactivestreams/Subscription.html)要求 subscriber 以 demand 指定允許傳送的數量；[WHATWG Streams standard](https://streams.spec.whatwg.org/)用 writable `desiredSize`/`ready` 協助 producer 控制流量。2027-01-03 定點讀本機並查固定來源：

- CPython3.12.16 [asyncio Queue.put/get](https://github.com/python/cpython/blob/v3.12.16/Lib/asyncio/queues.py#L110-L174)滿時阻塞 `put`，`get` 喚醒等待者；[put_nowait/task_done/join](https://github.com/python/cpython/blob/v3.12.16/Lib/asyncio/queues.py#L137-L147)、[L186–215](https://github.com/python/cpython/blob/v3.12.16/Lib/asyncio/queues.py#L186-L215)為每個加入工作增加未確認計數，由 `task_done` 扣除，join 等該數變零。這是項目數和 acknowledgment，非業務成功及所有外部 producer 已結束；[PSF license](https://github.com/python/cpython/blob/v3.12.16/LICENSE)。
- Node24.24.0 [internal/webstreams/writablestream.js L1174–1190](https://github.com/nodejs/node/blob/v24.24.0/lib/internal/webstreams/writablestream.js#L1174-L1190)先將 chunk 入列再更新 backpressure，[L1260–1267](https://github.com/nodejs/node/blob/v24.24.0/lib/internal/webstreams/writablestream.js#L1260-L1267)以 highWaterMark－queueTotalSize 計算 desiredSize，未遵守 `ready` 仍可能繼續積壓。[Node license](https://github.com/nodejs/node/blob/v24.24.0/LICENSE)。不是每一種 queue／stream 的 highWaterMark 都是強制硬上限，需查採用版本及實際協定。

[真 asyncio Queue 與有限排程模型](../../experiments/bounded-work-queues/bounded-backpressure.py)（`python experiments/bounded-work-queues/bounded-backpressure.py`、[結果](../../experiments/bounded-work-queues/bounded-backpressure-results.json)）與 [真 Node Web WritableStream](../../experiments/bounded-work-queues/stream-backpressure.cjs)（`node experiments/bounded-work-queues/stream-backpressure.cjs`、[結果](../../experiments/bounded-work-queues/stream-backpressure-results.json)），兩語言各兩次相同，原始碼 SHA 記於結果。20個64KiB payload、capacity/highWaterMark 4，用明確 gate 暫停 consumer：

| producer | 等待時 queue／desiredSize | 已配置尚未完成的 payload | 一個 worker 開始但未完成 |
|---|---|---:|---:|
| asyncio await put 後才產生下一個 | queue=4 | 5（327,680B） | 6（393,216B；queue4＋in-flight1＋等待put1） |
| asyncio 先啟動20個 put tasks | queue=4，16個 put tasks 尚未 done | 20（1,310,720B） | 20（1,310,720B） |
| Web stream 先 await writer.ready | desiredSize=0 | 4（262,144B） | — |
| Web stream 先呼叫20次 write | desiredSize=−16 | 20（1,310,720B） | — |

兩種機制最後20/20完成；另真 asyncio `get()` 已取出唯一工作時 qsize=0，但 join 仍等待，`task_done()` 後才醒。數字為明確 payload 分配／生產未完成計數，**不是** RSS、GC後記憶體、OS queue 或網路測量；等待主控的 `built` 引用及工作生命週期都受 fixture 控制。示範 actual bounded admission 對避免積壓的意義，非任意程式都可套固定4。允許低優先工作完成後仍需確認權威寫入／結果，不因佇列抽取便標記成功。

## 二、短而重要的互動需要延遲預算，長工作需要最低進度

| 策略 | 適用及限制 |
|---|---|
| FIFO | 簡單、無新工作插隊；一件大工作可能讓後面大量短工作卡住。 |
| 固定優先順序 | 存在短工作低延遲需求；持續的高優先流量可令低優先永遠沒有機會，且不可切割的大工作已開跑仍無法立即讓位。 |
| 以項目數輪替 | 每個類別得到工作選擇機會，但成本差很大時，工作數相等不代表服務時間、bytes 或 CPU 份額公平。 |
| 以成本加權／有界工作量 | 以服務時間、bytes、可實際量測的成本為配額；保留低優先最低服務、適當優先或 aging。若預估成本不準、單一工作不可安全切割，需要另外設最大可接受工作粒度或獨立 worker／資源池。 |

原始 [Shreedhar、Varghese 1994/1996 Deficit Round Robin](https://repository.library.washu.edu/cse_research/339/)研究不等長網路封包以服務額度維持吞吐公平。實讀 Linux v6.12 [sch_drr.c L332–404](https://github.com/torvalds/linux/blob/v6.12/net/sched/sch_drr.c#L332-L404)（單檔 GPL-2.0-only，2027-01-03，未安裝或執行）：新 active class 初始化 quantum，能容納該 packet 長度才送出並扣 deficit，否則追加下一額度及移到 active 隊尾；不可由其吞吐公平直接宣稱任何使用者任務的最壞延遲。DRR 是不可分割封包的成本配額，以下本庫簡易 cooperative 模型不是其實作。

上述 Python 實驗也用固定64 service ticks／1單位每tick的兩個合成場景比較，不含真實硬體、上下文切換費用、工作者異質性、動態 admission 或可靠估計成本。短高優先 H 每個 cost1；過載場景共64 H work、4件各8低優先 L，所以96work>64，不存在各類全完成的排程。正常間歇場景32 H work、4件各6 L work，所以56work<64。加權 cooperative 只在合法每單位可交接時輪3H/1L。

| 策略 | 持續過載：H/L 完成件數 | H 已完成 p95 / H 未完成 | L 未完成／最老未完成年齡 | 間歇未過載：H/L p95（全完成） |
|---|---|---|---|---|
| Strict | 64/0 | 1 / 0 | 4／64 | 1/14 |
| FIFO | 32/4 | 33 / 32 | 0／— | 7/7 |
| Count round robin | 32/4 | 33 / 32 | 0／— | 7/7 |
| Cooperative 3H1L | 48/2 | 16 / 16 | 2／64 | 4/14 |

這不是普遍推薦3:1：在過載模型中，strict 的 H 結果極漂亮但 L 0開始；cooperative 維持兩類進度，代價為 H 未完成16，低優先並不是立即清空；正常間歇 strict 可直接讓 H 快且所有 L 在空檔完成。依實際到達負荷、等待價值、是否可切割、資源及正式期限挑選。若到達速率長期大於容量，公平或提高優先級不能消除積壓，應調低來源、增加真正有效資源、合併或明確拒絕合法可延期工作。使用者互動、必要的儲存／清理、背景研究可分配最適當的資源和最低進度，不強制等比例，也不要只用測得的 p95（已完成樣本可能排除從未執行者）判所有工作順暢。

### 有界不等於無死鎖：禁止所有工作者持有同一資源等待自己子工作

原本可完成的任務圖，也可能因佇列／Semaphore 上限而形成資源等待環：每個 parent 都占用 permit 並等待需同一 permit 的 child；或每個 consumer 在執行 parent 時向同一已滿 queue 塞入子工作，無 worker 可回去取出子工作。這與資料消費速度不足不同，單純 retry 或等待更久不會解除結構性循環。[CPython3.12.16 semaphore acquire/release](https://github.com/python/cpython/blob/v3.12.16/Lib/asyncio/locks.py#L358-L406)在 permit 用盡時等待、釋放才喚醒；實讀原碼和本庫原創真 asyncio 延伸對照（同 `bounded-backpressure.py` 及結果）：

- 兩個 permit 全由兩個 parent 持有；二個 child 均已嘗試進入但0成功、2 parent 都待其 child。明確關閉等待環後 cancellation drain，permit 正常釋放。改為 parent 完成資源階段即放下 permit，之後再等待 child，2/2完成。
- 2 worker、輸入 queue 容量1，兩個已取出 parent 各嘗試塞2個 child；1 child入列後，2 worker 均卡在 put，0 parent 完成。這裡以明確 barrier 和已滿條件證明當前等待環，不是靠短 timeout 推測。隔離清理記兩個取消 parent、1個未執行的子工作（queue acknowledgment 不當成功）。改由 parent 回傳有限 descriptor 給外部 coordinator，釋放 parent 工作容量，再由 coordinator 在活躍消費者存在時有界送入，4/4完成；不是將所有不受限 fan-out 都堆在中介陣列。

採取可執行的 admission／依賴規約：資源持有期與工作生命週期不同，分階段取得、處理、釋放，再等待真正需同一資源的 child。必須保留原權威鎖的交易／連續操作則不能隨意釋放來避死鎖，需要重設依賴、在同權威 transaction 內處理、或用不需回搶該資源的受控工作；不可藉開第二套 writer 取巧。對合法但體積可能大的 fanout，也要限制 descriptor 及 payload 產生並避免跨 pool 的循環依賴。所有變體兩次結果相同；不代表一般死鎖的完整檢測器或正式跨服務驗收。
