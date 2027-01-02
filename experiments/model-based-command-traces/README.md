# 狀態模型、操作生成器、反例縮減（記憶體隔離）

- 對應正式知識：[從範例測試到可重播的狀態模型驗收](../../knowledge/ai-engineering/model-based-regression.md)。
- 2027-01-02 本庫原創 Node 小型實驗。Node v24.24.0；不依賴第三方套件，不讀寫正式遊戲或外部服務。
- [程式](model-based-command-traces.mjs)、[完整結果與縮減 trace](model-based-command-traces.results.json)。

## 重現

~~~sh
node experiments/model-based-command-traces/model-based-command-traces.mjs /tmp/command-traces.results.json
~~~

直接比較資料檔（同版本 Node、相同程式）；固定 seed 範圍1–100，同一 trace 長度32，現有環境兩次執行結果逐 byte 一致。

## 方法

- Oracle：100點資源，以 append-only receipt ledger 重算餘額，檢查命令身分、重播、拒絕、過期 epoch、故障前未提交與已提交但回覆未知；每步可觀察狀態獨立於 Candidate 的 mutable balance / receipt Map。
- Ordinary generator 永遠唯一 ID、當前 writer、正常執行，金額有變化；Interaction generator 增入重試、同 ID 異參數、接管、舊 writer、各金額邊界、abort、遺失回覆；沒有上一世代時跳過過期 writer 命令。
- 正確 Candidate 先跑全部 traces，並計算實際狀態覆蓋；每個 mutant 單獨置入指定錯誤，再比較兩種生成器的 failedTrace 數。6個手寫針對反例同樣可辨識6種錯誤；普通2範例未覆蓋這些行為。此為刻意示範測法靈敏度，不是產品缺陷清單或框架效能競賽。
- 第一次失敗保留原始前綴、seed、最終反例及雙模型完整狀態；刪掉連續操作後重放，保持相同失敗分類，最後任意單步刪除皆不再觸發該分類。沒有承諾全域最短反例，沒有縮減欄位數值。

## 限制

模型是合成同步記憶體 fixture；故障及遺失回覆均為程式化代理，**沒有任何正式產品測試、資料庫鎖或實際非同步故障**。參照與候選共用相同命令規格但使用不同狀態表示，不排除共同誤解該規格。數字不可外推至任何專案通過率，不需要把這套簡化 fixture 本身直接當正式產品測試器；既有可信框架可提供更成熟的 generator、shrinker 與 scheduler。

另有[受控排程重播](schedule-replay.py)及[結果](schedule-replay-results.json)：真 asyncio 6/30個可達交錯，固定seed不能取代當下ready-set及操作身分。只測小型模型，不聲稱整體交錯全覆蓋或執行Coyote。

另有[受限組合覆蓋](constrained-coverage.py)及[結果](constrained-coverage-results.json)，比較合法配置分母、不同t-way及明確風險錨點；不把合成覆蓋當正式玩法驗收。

另有[並行歷史一致性](history-linearization.py)及[結果](history-linearization-results.json)：區分重疊順序、未完成請求、實際觀測及最終狀態，另實際查 SQLite WAL 兩連線讀取快照語意及拒絕過期寫入；不以單一讀值宣稱任意 DB 線性化。

另有[良性結構式模糊生成](structured-fuzz-feedback.py)及[結果](structured-fuzz-feedback-results.json)，比較語法、覆蓋與獨立語意oracle，僅原創資料及刻意遺漏規則。
