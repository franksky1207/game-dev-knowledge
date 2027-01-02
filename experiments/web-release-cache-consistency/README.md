# Web 更新的一致性：實際 localhost Chromium 隔離反例

原創重現案例，不使用任何正式遊戲、真實存檔、外部網頁、Workbox 安裝或 PWA 修改。測試環境 Chromium 151.0.7922.34、Playwright 1.62.1、Node 24.24.0。HTTP no-store 隔離 HTTP 快取；瀏覽器仍可以被程式要求寫入 Cache Storage。

重現（使用可信且已備妥的 Playwright 與 Chromium）：

```sh
CHROME_EXECUTABLE=/path/to/chromium node web-release-cache-consistency.cjs
```

也可省略環境變數，使用 Playwright 所配置的 Chromium。可在命令尾端指定結果 JSON 路徑，預設寫入當前目錄 `web-release-cache-consistency.results.json`。server 僅綁 127.0.0.1，所有 page/context/browser/server 於 finally 關閉。

## 結果及判讀

五個隔離 context：

| 方式 | 舊頁 v1 延遲資源 | 新頁 v2 | 離線舊頁 |
|---|---|---|---|
| 同名 URL＋跳過 waiting | 200、錯誤地回 v2 | v2 | v2（仍是錯版） |
| 版本化 URL＋立即清除舊資源 | 404 | v2 | 503 |
| 版本化 URL＋保留兩代快取 | v1 | v2 | v1 |
| 等舊客戶端關閉再啟用 | v1（新版 waiting） | 關閉舊頁後 v2 | 未測 |
| v2 安裝資源 404 | v1（新 Worker redundant） | 未測 | 未測 |

JSON 保存所有客戶端 shell / controller / chunk 版本與 HTTP 結果；程式對預期結果使用斷言。前兩種錯誤不是刻意把網路接斷：更新後正常網路亦可重現。後三個改善情境顯示窄條件下可防止特定混版，**不**保證任意真實應用完美相容。

啟用時應避免不斷向退役中的 Worker 發送探測訊息；fixture 先等待 controllerchange 生命週期事件，再詢問 controller。等待策略在舊頁關閉後再開新頁。使用時間上限避免測試無限卡住。初次以連續發訊探測時出現一次接管超時，改採生命週期事件後，正式重跑兩次結果 JSON 逐位元組一致。

此實驗不測 HTTP/CDN revalidation、瀏覽器空間不足淘汰、真機／Safari、複雜多入口、跨代資料遷移、發布平台的原子性與任意長時間斷網。不要將局部 fixture 的 cache-first 策略直接套入私人資料或正式遊戲。

對應知識：[Web 發布、離線快取與版本一致性](../../knowledge/performance-resources/web-release-cache-consistency.md)。

另有[資源閉包](resource-closure.cjs)與[結果](resource-closure-results.json)：真 Chromium local HTTP，初態觀察漏掉DPR及延遲模組依賴，驗證分支、query及每alias的MIME。非正式SW或產品發布。
