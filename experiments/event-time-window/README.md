# 明確 event-time watermark、遲到修訂與重播

通用主題：[事件投影及窗口水位](../../knowledge/data-reliability/ordered-projection-replay.md)。Python 標準庫、合成雙來源與明確水位／idle 訊號，不使用 Beam/Flink 或真實網路。有意區分事件時間、到達時間、全域水位及上游業務序列，不使用實時 clock、無隨機。

```sh
python run.py > results.json
```

規則為 [start,end)、長10、cleanup條件 wm>=end+5。一源 idle 可不擋最小水位，恢復時全域水位不倒退。保留 cumulative pane revision 及 final marker、逾期 side output、相同ID重送去重、不同內容衝突。比較全歷史事件/到達時間聚合、逐 revision upsert（倒序重送）及盲目加總、JSON roundtrip snapshot完整與缺去重資訊、B idle與不idle。原始[結果](results.json)保存實際所有 ops及 state；模型輸入同一順序可重現，並不宣稱任意到達順序產生相同暫時輸出。模型仍保留全數 seen 和已關窗口狀態；沒有證明串流上限與安全刪除身份，也不模擬真實磁碟交易、分散式 checkpoint 或真實日期／真機。
