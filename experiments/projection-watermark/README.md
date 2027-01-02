# 真 SQLite 投影水位與 reducer 版本反例

通用主題：[事件投影](../../knowledge/data-reliability/ordered-projection-replay.md)。Python 標準庫，SQLite 3.55.0。臨時目錄內真 DB，每訊息重開，無正式產品或 Kafka 操作。

```sh
python run.py > results.json
```

4事件無缺口 seq，全部24種順序，每個事件重複送，最後再送 sequence/ID 相同但 payload不同，必須拒絕且無變動。持久事件與 cursor/body 更新的正確方案24/24；最大到達seq只1/24。另缺初始序號、拆開 body/cursor 的注入故障、舊 v1 快照接 v2 reducer 的具體反例。 [結果](results.json)含每步真 DB 讀回、最終狀態與明確版本/前綴 SHA。不是 Kafka offset 測試：已 compaction 的 Kafka offset 可以跳數字，本例是正式明定無缺口、具同序號唯一 payload 的合成應用 stream。未測 OS crash、網路、無界等待、真產品所有版本或事件歷史隱私。
