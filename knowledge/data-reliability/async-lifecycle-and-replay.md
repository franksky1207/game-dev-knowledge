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
