# Context、尾延遲、抽樣的診斷反例（隔離）

- [正式知識](../../knowledge/performance-resources/observability-and-tail-latency.md)。
- 2027-01-02，Node v24.24.0，原創 JS、內建 AsyncLocalStorage／crypto。無第三方依賴、網路、正式產品資料或部署。
- [程式](trace-and-latency-diagnostics.mjs)、[結果](trace-and-latency-diagnostics.results.json)。

## 重現

~~~sh
node experiments/trace-and-latency-diagnostics/trace-and-latency-diagnostics.mjs /tmp/trace-diagnostics.results.json
~~~

同版本 Node 兩次執行 JSON 逐 byte 相同。

## 實驗目的

1. 真 Node Promise context：兩個重疊工作，兩種完成順序。查 global ID vs scope 隔離的 ID，避免把 A 的錯誤記成 B。每組 global 錯1、scope錯0；不是跨程序或完整 OTel 測試。
2. 合成兩個不同大小的時間分布，直接排序計算 nearest-rank p95。全體正確分位不是子群組 p95 的普通或依樣本數加權平均。
3. 合成服務於指定期間不可用，測固定到達與 closed-loop arrival 的差別；純 service、排隊及端到端分別輸出。受不同負載影響，不能把兩組當同一產品效能比較；目的在示範漏掉等待對診斷的影響。
4. 固定1000個合成 trace IDs、10個錯誤，雜湊閥值1% head sampling 比較「保留全部錯誤＋原先取樣其他事件」的合成 tail policy，並計理想獨立機率下完全漏掉錯誤的可能性、真實與樣本錯誤率。尾選擇具有偏差，不能直接當全體分母。雜湊的輸入皆合成ID，非實際追蹤或個資。

## 限制

這些結果是可重用的診斷反例及方法驗證，不是正式服務 SLO、真網路壓力、真機效能、抽樣 collector 吞吐、遊戲畫面或私密資料測試。正式導入依實際工作量及故障／資源條件設定合理的負載模型、採樣、桶邊界與資料預算，不直接套用此合成數字。
