# 資源封包的更新放大與 Range 續傳反例

兩部分均是自己撰寫，無正式產品或外部依賴安裝。

1. [resource-packs.mjs](resource-packs.mjs)：Node產生1,024個固定檔案metadata，大小1–9KiB，9個內容改變；比較每4/16/64個成包、依序號重分組及穩定組ID，並額外測插入新檔。執行 `node resource-packs.mjs`。[結果](resource-packs.results.json)為確定性計數，不是實際壓縮或網路效能。
2. [range-responses.cjs](range-responses.cjs)：使用既有Playwright與Chromium 151，真localhost HTTP server依測試fixture提供兩代8byte內容、Range/If-Range。執行 `CHROME_EXECUTABLE=/path/to/chromium node range-responses.cjs`；可用PLAYWRIGHT_MODULE環境變數指定既有模組路徑。[結果](range-responses.results.json)，瀏覽器與伺服器均關閉。

### 封包模型

原始1,024個檔案合計約5.24MB。9檔更新只需71,980 bytes。每4檔一包，首次256請求，依需下載的整包200,062 bytes；每16檔一包，首次64請求，更新731,352 bytes；每64檔一包，首次16請求，更新2,941,280 bytes。增加一新檔並重新依序號編組，使所有封包hash改變；若只認整包hash，更新量5,239,724 bytes。若仍跟蹤每個member hash，只下載確實缺member的整包，可避免整庫重下載（16檔組742,145 bytes）；穩定組ID使16檔組的更新量734,852 bytes。沒有壓縮、metadata/index成本及實際HTTP/QUIC並行，不能從計數推論實際首下載速度。不同大小、更新頻率及分群方式會改變結果。

### HTTP實測

先讀v1 0–3，接續同ETag 4–7成功206。升級v2後，相同If-Range舊ETag的回應是完整200且非續傳；若不比對validator，錯誤拼接會得到ABCDefgh、長度正確但內容錯。超出總長80–取得416與 bytes */8。Cache.put直接存HTTP 206被Chromium拒絕TypeError，Cache無此項；不等於Cache不能從自己已驗證的200回應產生部分回應。此為自建server正反例，並非所有CDN、跨域、Content-Encoding、Safari、Service Worker或大檔網路測試。

正式知識：[資源封包、Range及增量傳輸](../../knowledge/performance-resources/resource-pack-transport.md)。
