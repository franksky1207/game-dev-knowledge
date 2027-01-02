# 有界工作與成本公平實驗

知識及解釋：[有界工作排程](../../knowledge/performance-resources/bounded-work-and-fairness.md)。

- `python experiments/bounded-work-queues/bounded-backpressure.py`：Python 3.12.16 真 asyncio Queue／join 及兩個自行推導的離散整數服務模型，輸出 `bounded-backpressure-results.json`。
- `node experiments/bounded-work-queues/stream-backpressure.cjs`：Node 24.24.0 真 Web WritableStream，輸出 `stream-backpressure-results.json`。

無新增依賴、真網路或正式產品。兩次對照輸出相同；容量數字是 payload 計數非RSS；排程模型非 CPU benchmark 或 DRR 實作。外部協定、原始論文與實碼來源及限制集中於知識正文。
