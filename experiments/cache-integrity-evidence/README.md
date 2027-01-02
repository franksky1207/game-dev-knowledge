# 快取內容完整性與持久收據的證據落差

原創 localhost Chromium fixture，48個256 KiB合成內容（12 MiB）、SHA-256命名、Cache API 儲存及 IDB strict transaction release 收據。兩個相同瀏覽器context的不同頁面共享；另一個新context不能讀第一個context。沒有外部服務、正式產品、使用者資料或依賴安裝。

重現方式：在已備可信 Playwright 與 Chromium 的環境內執行：

```sh
CHROME_EXECUTABLE=/path/to/chromium node cache-integrity-evidence.cjs
```

若 Playwright 不在 Node 預設搜尋路徑，另設 PLAYWRIGHT_MODULE 至已安裝的套件絕對路徑。第二參數可指定結果 JSON；預設寫目前目錄。啟動本機HTTP伺服器，finally關閉瀏覽器及伺服器。

本次 Chromium 151、Node 24、Playwright 1.62.1。結果見[全部記錄](cache-integrity-evidence.results.json)。

|控制情境|IDB已驗收據仍成立|Cache key 缺失|逐檔 bytes/hash 失敗|
|---|---|---:|---:|
|完整|是|0|0|
|同長度、同key、同Content-Length覆寫|是|0|1|
|上一個錯誤再刪除一檔|是|1|2|
|刪除整個資源Cache（保留IDB）|是|48|48|

另在獨立 staging Cache 存一個既有項目，再以 addAll 批量加入一個200與一個404；實際拒絕 TypeError、沒有加入部分新資源、原項仍在，其他命名Cache中的測試資料沒被改動。這只證明該單次批次失敗，而非跨 Cache/IDB 或兩個 addAll 的全域原子。

完整狀態這一輪 IDB read約4.9ms、鍵集合約2.2ms、順序讀body+SHA約184.3ms；不做吞吐外推。IDB收據及鍵集合極快，但不提供當次內容驗證。同長度錯誤時 storage estimate usage完全相同。清除Cache後估計尚未反映邏輯清除；可能有估算延遲或儲存實作成本，未追查物理磁碟回收。沒有實測硬體壞軌、瀏覽器真實儲存壓力、自動逐出、作業系統空間、實體手機或真實關機斷電。手動覆寫/刪除用來建立具體反例，不主張瀏覽器自然產生相同故障。

主題：[Web發布、離線快取及版本一致性](../../knowledge/performance-resources/web-release-cache-consistency.md)。
