# 非同步畫面 generation 防止舊結果污染（隔離）

- [正式知識](../../knowledge/data-reliability/async-lifecycle-and-replay.md)。
- 2027-01-02，原創 JS fixture；Node v24.24.0，無第三方依賴或正式程式。
- [程式](async-generation-fence.mjs)、[實測 JSON](async-generation-fence.results.json)。

## 重現

~~~sh
node experiments/async-generation-fence/async-generation-fence.mjs /tmp/async-generation.results.json
~~~

同版本 Node 與程式兩次執行 JSON 逐 byte 相同。測試明確安排合成 promise 完成時間，不用任意睡眠 simulating 順序。

## 實驗解讀

發出 abort signal 並不能保證不合作的工作停止。本實驗故意用不理會 AbortSignal 的合成 producer，讓舊結果仍可返回；比較 consumer 等待結果後不檢查、只比 key、核對 key＋generation。不同 key、重開相同 key 各兩種完成順序。應同時記錄接受過多少過期回覆與最終結果，不只看最後畫面。generation 策略在這4組均沒有過期覆寫；其他策略出現反例。

另以一個合成權威 ledger 正式扣20並生成收據，此後 UI 關閉使回覆過期，權威仍保持正確的既有提交；同ID重試讀回原結果。它不代表真實非同步服務、資料持久化、並行副作用或任何遊戲正式功能。本實驗沒有網路、真實瀏覽器、OS crash、Web Worker、真儲存或人類 UX 量測。正式產品應對照畫面 generation、權威交易、防重複、資源 owner 和實際取消規則再做定點試驗，不複製此 toy runtime 取代應用程式。

增補[真asyncio結構取消](structured-drain.py)/[結果](structured-drain-results.json)及[Promise清理](promise-drain.cjs)/[結果](promise-drain-results.json)，區分取消要求、所有登記生產者完成及未受控thread/子工作，非正式交易驗收。
