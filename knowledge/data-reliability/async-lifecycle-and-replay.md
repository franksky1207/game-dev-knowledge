# 非同步生命週期、狀態機與可恢復工作流

**適用範圍：** 遊戲活動、資料編輯與發布介面、網頁非同步切換、跨頁工作、研究／AI長工作流、多階段服務。核心問題是「同時發生的事是否仍有明確擁有者、狀態與結局」，而不是所有程式都要改採圖形狀態機或遠端 workflow engine。

## 一、以狀態／事件取代互相打架的旗標

一般互動可以用顯式狀態、事件、guard 和副作用責任表，避免數個 isLoading/isPaused/isClosed/isDone 自由組合而出現不可能狀態。若讀取、操作、確認三個子流程確實可獨立進行，可用有限狀態的正交併行區域，不必將每個獨立布林值展開成龐大笛卡兒積。

[SCXML 2015 Recommendation](https://www.w3.org/TR/2015/REC-scxml-20150901/)採 run-to-completion 語義：外部事件觸發一組微步，處理退出、轉移、進入及相關內部事件直到穩定，才取下一外部事件。這不表示外部工作真的瞬間完成。狀態遷移應快速、可判定；長時間工作另有啟動、完成、失敗、逾時及取消事件。相依順序也不能僅仰賴模組呼叫副作用剛好先後。

自行整理的最小生命週期設計：

- 誰擁有活動與其資源：scope/session/view generation。畫面讀取、音訊、動畫、背景查詢、暫存工具各有清楚進入、退出及接管策略。
- 是否已完成不可逆的業務動作：不能用畫面離開、載入取消、工作停止去推定正式交易沒發生。結果不明需以[權威收據及同一意圖 ID](atomic-command-persistence.md)查回。
- 真正的取消意圖需要明確取消規則、可重試或無效狀態。切回同一頁也可能是新世代；不要只檢查 route 名稱或物件 ID 而允許上一輪回呼覆蓋現況。
- 轉移風險的 oracle 應至少有：非法事件不改權威、舊事件不污染當前世代、終止後資源不殘留、合法返回／續行不丟失正式成果。做[狀態模型測試](../ai-engineering/model-based-regression.md)及真實裝置操作；測試結果必須分別記錄畫面變化、權威結果及外部副作用。

## 二、XState 實際原始碼：取消生產者與拒絕舊結果是兩種保護

2027-01-02 查閱 XState 5.33.5 main [d584c2d](https://github.com/statelyai/xstate/tree/d584c2d0db52cb6ab7db4ecce86edb874b479835)，[MIT](https://github.com/statelyai/xstate/blob/d584c2d0db52cb6ab7db4ecce86edb874b479835/LICENSE)。未執行或安裝框架。

- [stateUtils.ts macrostep](https://github.com/statelyai/xstate/blob/d584c2d0db52cb6ab7db4ecce86edb874b479835/packages/core/src/stateUtils.ts#L1760-L1809)：在 active 狀態中先找無事件的轉移，有必要再取 internal queue；進行微步直到穩定，終止後停止 child actors。程式也有 maxIterations 上限相關檢查，**預設無限**（由選項控制），故不能因用了狀態機便以為自動消除所有無限轉移迴圈。
- [promise.ts](https://github.com/statelyai/xstate/blob/d584c2d0db52cb6ab7db4ecce86edb874b479835/packages/core/src/actors/promise.ts#L145-L220)：停止時呼叫 AbortController.abort 並改狀態；啟動時提供 signal 給 producer；promise resolve/reject 時仍檢查 controller 已 abort 或自身非 active 就直接忽略。雙層保護能讓合作的 producer 儘早停止，也避免未合作、已在途的 producer 遲到結果污染這個 actor。外部副作用如果已真正發生，這個忽略結果的機制不會自動撤銷它。
- [StateMachine.ts](https://github.com/statelyai/xstate/blob/d584c2d0db52cb6ab7db4ecce86edb874b479835/packages/core/src/StateMachine.ts#L550-L626)有 persist／restore 接口及依各 child actor logic 和 snapshot 建回的實作。這是機器內部狀態保存能力，並非保證瀏覽器已保存資料或任意執行中的 I/O 能從指令的下一個字續跑。[v5 persistence 文件](https://prod.stately.ai/docs/xstate/v5/persistence)對 action 不重執行、invoked actor 重新啟動／深層保存有特定承諾；採用者仍須驗證 checkpoint 可序列化、資料版本、恢復與副作用規則。官方[v5 invoke](https://stately.ai/docs/xstate/v5/invoke)亦區分 fire-and-forget action 與有生命週期的 invoked actor。

框架選擇：流程簡單時不必引入完整 runtime，單一 reducer + generation token + 獨立權威交易可能足夠。若巢狀、併行、監聽、長工作、回復及取消很多，再研究狀態圖與可視化、型別、工具驗收及實際維護成本。不能只憑模組數量比較。

## 三、長時間工作流的恢復策略

| 策略 | 可用方式 | 容易漏掉的問題 |
|---|---|---|
| 顯式狀態＋snapshot | 保存工作 ID、目前狀態、輸入版本、權威結果及必要的 child status，下次由合法狀態續行。適合本地／簡單工作流。 | checkpoint 兩次之間已執行的副作用可能不在 snapshot；每次恢復須以權威 receipt 對帳，不可盲目從頭重複。 |
| Durable workflow event history（Temporal） | 記錄事件及工作流命令，回放既有歷史重建執行邏輯，分離 nondeterministic I/O Activity；可由工作者故障續行。 | Activity 可能重試，外部服務副作用要冪等或查回。工作流原碼更新後必須相容於現有事件歷史；管理伺服器、部署相容性、資料保存成本。 |
| 有 checkpoint 的圖式任務（LangGraph） | 保存 graph state／thread ID，在節點、super-step 與 interrupt 邊界暫停或恢復。適合 AI 回合、人工確認、分階段任務。 | 官方指出恢復節點可能從節點起點重執行，interrupt 前的副作用必須處理重複；in-memory checkpointer 不能抵抗程序重啟；持久化模式及外部副作用另驗。不必要為每個簡單動作建立 LLM graph。 |

Temporal 2027-01-02 實查 TypeScript SDK 1.28.0 main [6f35fd2](https://github.com/temporalio/sdk-typescript/tree/6f35fd2af33a8fa074c16d9cac686a65fea48791)、[MIT](https://github.com/temporalio/sdk-typescript/blob/6f35fd2af33a8fa074c16d9cac686a65fea48791/LICENSE)：

- [workflow.ts](https://github.com/temporalio/sdk-typescript/blob/6f35fd2af33a8fa074c16d9cac686a65fea48791/packages/workflow/src/workflow.ts#L217-L279)不是直接在 Workflow 跑外部函式，而是送 scheduleActivity 命令、附 activityId／retry policy、heartbeat/timeouts、取消型態，把 promise resolution 依 seq 登記；取消時若仍未完成，送 requestCancelActivity 命令。這是「決策」與「實際外部副作用」分離的具體實作。
- [worker.ts](https://github.com/temporalio/sdk-typescript/blob/6f35fd2af33a8fa074c16d9cac686a65fea48791/packages/worker/src/worker.ts#L670-L704)提供工作流 history replay 的介面，可以在改版前執行既有歷史、辨識決策程式不相容；與一般從最新初始化執行新樣本不同。
- 官方[Event History](https://docs.temporal.io/encyclopedia/event-history)、[Workflow Tasks](https://docs.temporal.io/tasks)、[Versioning](https://docs.temporal.io/develop/python/workflows/versioning)說明回放、實際 Activity 重試和既有歷史的相容性。此輪未啟動服務或執行 SDK，不宣稱採用框架就保證業務交易只執行一次。
- LangGraph 官方 [持久化](https://docs.langchain.com/oss/javascript/langgraph/checkpointers)、[interrupt](https://docs.langchain.com/oss/javascript/langgraph/interrupts)（文件查閱 2027-01-02）比較 checkpoint／中斷恢復契約；只閱讀文檔，未安裝其框架。可借鑑持久 thread 與工作節點責任，不必引入模型或伺服器。

上述方法若涉及實際持久狀態，分離工作計畫 ID／輸入版本、階段完成結果、正式副作用收據和可取消呈現。時間、隨機數、外部模型回覆、工具回覆等不可重現項需存下必要結果；重新播放時若以新隨機或新模型替代，不能宣稱重現原結果。重要流程還可能需要 timeout、手動處理、明確終止、補償操作與資源回收，不能由「看到完成狀態」推定全都成功。

## 四、本庫隔離實驗：畫面重新進入同一個 key 仍可能出錯

[程式與重現](../../experiments/async-generation-fence/README.md)以自主控制完成順序的 Promise 和真 AbortController，故意令合成 producer 不理會 signal。兩種情境（切換不同 key、關閉再重開相同 key）各兩種完成順序，比較三種 consumer 責任。此為12組可重現的記憶體序列，並非實際瀏覽器、網路或正式產品。

| consumer 策略 | 最終正確畫面 / 4 | 已接受的過期畫面寫入 |
|---|---:|---:|
| 只發出 abort 不檢查結果 | 2 | 4 |
| 回覆 key 等於目前 key | 3 | 2 |
| key＋該次 generation 仍相同 | 4 | 0 |

只看最終畫面可能漏掉短暫 stale 閃動；key 相同也不能代表同一次 view 生命週期。另外獨立的合成權威 receipt 已扣20後返回關閉畫面，過期回覆被拒絕，但權威狀態仍正確餘80；同意圖重試讀回舊收據、不重扣。此處權威是簡化記憶體 ledger，真正交易原子性另有[實際 IndexedDB 實驗](../../experiments/idb-atomic-commands/README.md)。generation 僅保護 consumer 的畫面更新，不能當作外部交易已撤回的憑證。

適合前端導航、畫面或資料路徑的一般策略：配合合作的 producer abort、目前 generation 驗證、必要的資源 cleanup 與權威查回。正式延遲網路、同頁重整、畫面中斷、音訊 owner、frame worker、儲存失敗及真正的多執行者需另做代表測試。不預設現有任何遊戲有特定錯誤或需要整套框架。

**資料來源與證據界線：** SCXML 2015 標準；XState、Temporal 固定SHA/MIT精選原碼；官方 Temporal、LangGraph、Stately 文件，均 2027-01-02 查閱。未安裝或執行第三方程式。隔離實驗僅驗證原創 consumer fixture 與 synthetic 命令結果；不代表正式產品、實際工作服務或第三方框架已被實測。
### 取消請求、等待器結束、真正 producer 清理及釋放 ownership 的順序

畫面 generation fence 防遲到呈現，不代表可立即讓下一工作者接管儲存、下載、解碼或其他唯一資源。第一個子工作回報錯誤時，其餘仍可能在途：應將 `cancel requested`、await 結束、各已登記子工作 settle、外部 producer 最後可能寫入的邊界、owner release、正式交易結果分開。通常先停止接受新工作，向所有仍活動的 producer 發送合作式取消，等待所有可能寫入者確實 drain（含必要 cleanup、子工作與外部完成確認），再釋放唯一權限；若無法確認外部已停止，保留 fencing 或使舊操作不再能寫正式權威，不以逾時強制放行。取消等待不能推定外部交易未提交，正式結果不明仍按原 intent ID／收據查回。已落盤結果不是因取消而自動撤銷。

2027-01-03 實讀並執行本機 CPython 3.12.16（[PSF license](https://github.com/python/cpython/blob/v3.12.16/LICENSE)）。[taskgroups.py L82–140](https://github.com/python/cpython/blob/v3.12.16/Lib/asyncio/taskgroups.py#L82-L140)離開 scope 時必須等 `_tasks` 空，[L211–268](https://github.com/python/cpython/blob/v3.12.16/Lib/asyncio/taskgroups.py#L211-L268)取消所有未完成的 group tasks，task done 才移除並喚醒父層。[tasks.py gather L731–820](https://github.com/python/cpython/blob/v3.12.16/Lib/asyncio/tasks.py#L731-L820)預設可在第一個例外就將 aggregate future 標記錯誤、此時其他工作不一定終止；對已結束的 aggregate 再取消不能當作所有 sibling 已停止。[threads.py](https://github.com/python/cpython/blob/v3.12.16/Lib/asyncio/threads.py#L12-L25)的 `to_thread` 以 executor 執行函式，[concurrent.futures.Future.cancel](https://github.com/python/cpython/blob/v3.12.16/Lib/concurrent/futures/_base.py#L364-L382)對已運行的工作回 false，因此連 TaskGroup 的 coroutine join 都不等於原生執行緒已停止執行。另 [CPython 官方文件](https://docs.python.org/3.12/library/asyncio-task.html)明確區分 gather、TaskGroup、shield 與 timeout 行為；[ECMAScript 2026 §Promise.all/allSettled](https://tc39.es/ecma262/2026/multipage/control-abstraction-objects.html#sec-promise.all)同樣區分 first rejection 與 await all settled。兩語言皆非任意未受管背景工作的自動清除器。

[定點實驗一](../../experiments/async-generation-fence/structured-drain.py)（`python experiments/async-generation-fence/structured-drain.py`，[結果含已裝模組SHA](../../experiments/async-generation-fence/structured-drain-results.json)）以顯式 barriers、真 asyncio tasks、lock、thread 及暫存檔案：

- `gather` 第一個錯誤傳回時 slow sibling 未完成，對已錯誤 aggregate 再 cancel 回 false；owner 解鎖後 slow 仍能執行寫入（此例是事件紀錄）。
- TaskGroup sibling failure 後，受控工作實際遇取消並進入 cleanup，cleanup 未結束時父工作仍未 done、owner lock 仍持有；cleanup 完成才收到 ExceptionGroup 並解鎖，沒有原寫入。這是按契約登記的 coroutine 工作。
- **關鍵反例**：同一 TaskGroup 包住 `await asyncio.to_thread(...)`，取消時 awaiter 結束，group 解鎖時真正 producer 仍在等待，之後才寫出真暫存檔案並可讀回 `late-example-body`。將 stop signal 和 producer 自己的最後操作完成標記納入 drain，producer 停止、已確認無後續寫檔的邊界才解鎖。標記代表此受控 producer 已經過最後可能寫入點，非證明 OS 執行緒已被殺死或檔案經 fsync 可抵抗掉電。
- `asyncio.timeout` 包住 shielded task，期限觸發後 caller 已 TimeoutError，而保留的 producer 未完成、未被取消；顯式完成 gate 後仍回 done。

[定點實驗二](../../experiments/async-generation-fence/promise-drain.cjs)（`node experiments/async-generation-fence/promise-drain.cjs`，[結果](../../experiments/async-generation-fence/promise-drain-results.json)，Node 24.24.0）真 Promise.all 第一個拒絕後 siblings 可在 owner release 後繼續；發送 AbortController signal、等待所有已登記工作 Promise.allSettled 可在合作式 cleanup 完成後再釋放；但若 wrapper 自行啟動未登記的 child，allSettled wrapper fulfilled 後仍可能 late write。兩語言各兩次執行皆 byte 相同，刻意結束所有測試工作。沒有真瀏覽器資源釋放、資料庫、HTTP、程序斷電或正式產品；遠端操作若無法確定提交結果，見[真交易切點與收據](atomic-command-persistence.md)。

對平行工作應明確區分成功、失敗、被要求取消、已 drain、可能已提交但結果不明；非所有工作都必須在 sibling 失敗時取消（可獨立產生有價值結果者可繼續），但 scope owner 若要交接，其所有可能變更共用權威者都需被追蹤。可將 receiver generation、writer fence、producer drain 分成三層，避免以 UI 或外層 promise 的單一 `done` 代表整體安全。對無法合作的外部 I/O，依權威交易與可查證結果隔離，不因等待時間長而任意啟用兩個 writer。
