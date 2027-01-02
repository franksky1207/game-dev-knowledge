# 真 loopback HTTP 介面契約與業務權威對照

通用主題：[雙向版本相容](../../knowledge/ai-engineering/consumer-contract-versions.md)。Python 標準函式庫，沒有第三方依賴、外部服務或正式資料；臨時 loopback HTTPServer 每情境自行關閉。

```sh
python run.py > results.json
```

五個手工 provider 變體、每個兩個單次測例與三步序列，初輪共25次真 HTTP POST。consumer 預期依人工契約寫定，不由現行 provider 產生。對比 exact-old、shape-old、old、新契約四種判定，另查 in-memory provider ledger 中餘額和收據。單次互動獨立重建 provider state；跨操作序列是另加的功能驗證，不混為單次契約。收到同 ID 但不同金額必須拒絕，且保持原收據。 [結果](results.json)包含各版本／狀態的實際回傳與權威比較。

沒有執行 Pact、完整真實前端或資料持久化；Python http.client 只是原創測試傳輸，未宣稱驗證真正 consumer 的序列化程式。對正式服務還需權限、真消費者、真存檔、未知狀態及異常流程。刻意變體非產品缺陷；不以表格數量或通過率估計普遍相容程度。

另5個 setup 負對照（總30次）：空間或初始10餘額可能碰巧正確使 response 通過，舊收據仍在或沒 setup 也可通過；只有實際起始狀態、當次 setup completion witness 及 response 共同正確才接受。模型可直接觀測 fixture 傳入參數，正式產品須獨立從 store 查回，不把此模型的布林值當真正執行證據。
