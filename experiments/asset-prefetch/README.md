# 資源預取策略隔離模型

[正式知識](../../knowledge/performance-resources/asset-readiness-prefetch.md)｜[本庫自創程式](asset-prefetch.mjs)｜[結果 JSON](asset-prefetch.results.json)

2027-01-02；Node v24.24.0，無第三方依賴、網路或既有遊戲資料。重現：

```sh
node asset-prefetch.mjs /tmp/asset-prefetch-check.json
cmp asset-prefetch.results.json /tmp/asset-prefetch-check.json
```

固定 8 個合成資源、56 MiB decoded resident cache、理想不淘汰的 encoded wire cache、單一不可中止 transfer/decode 模型，三個指令軌跡及三種政策。三組路徑事先固定，預測只查當前畫面之 successor，不偷看下一筆真正指令。模型檢查已顯示 request ID 嚴格遞增、每筆 request 已明確取消或完成、resident cap 沒破。（完成的是語意模型測試，非實際瀏覽器異步、共享引用、記憶體洩漏、效能或正式產品測試。）

p50/p95 是已顯示的 request latency，另記取消數；未曾請求的 speculative wire KiB 可能少計曾請求但未使用的資源浪費。BlockedBySpeculativeMs 是每筆請求看見的未完成背景工作延遲曝險，重疊會重算，不是全 session 卡頓總量。residentPeakMiB 不含 in-flight/工作 buffer、GPU、active asset 以外的遊戲記憶體。網路、解碼時間、資料量及 trace 都是合成設定，非實際設備或流量。不要將任何策略的數值用作真實採納或效能通過的結論。
