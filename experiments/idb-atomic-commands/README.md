# IndexedDB 原子命令、收據、跨頁競爭隔離實驗

- 對應正式知識：[可靠命令及存檔](../../knowledge/data-reliability/atomic-command-persistence.md)、[離線同步與約束](../../knowledge/data-reliability/local-first-and-convergence.md)。
- 2027-01-02，本庫原創 JS fixture；Node v24.24.0、Playwright 1.62.1、Chromium 151.0.7922.34 headless。使用已存在執行環境，沒有安裝新依賴、讀取外部資產或呼叫任何正式服務。
- 真實 IndexedDB（localhost 隨機 port、同一 browser context 的兩頁、durability hint = strict）；合成100點額度，無真人、真機或正式遊戲存檔。
- [程式](idb-atomic-commands.cjs) 無外部網路請求，建立短命本機 HTTP server、臨時 browser context；結束時關閉全部 context／browser／server。

## 重現

已備妥 Node、Playwright 和可執行 Chromium 的隔離環境：

~~~sh
CHROME_EXECUTABLE=/path/to/chrome-headless-shell node experiments/idb-atomic-commands/idb-atomic-commands.cjs /tmp/idb-atomic.results.json
~~~

若現有 Playwright 環境有預設 Chromium，可不設定 CHROME_EXECUTABLE。沒有要求下載或安裝外部程式；需自行評估既有可信工具及版本。

輸出 JSON 並以 assertion 檢查固定期待條件；並行結果按 status 排序，不假定哪一分頁先提交。[實際執行 JSON](idb-atomic-commands.results.json)保留版本、兩反例、正確交易、故障代理、接管及頁面錯誤。實驗中負向樣本不通過業務守恆正是預期，以證明測法能抓到失敗模式。

## 解讀與邊界

- 負向控制其一讓兩頁早先讀共同快照，之後才原子寫（餘20但兩張80收據）；其二將狀態與收據分開，故障後重試導致扣兩次卻只有一張收據。
- 正向樣本在同 readwrite transaction 內讀取餘額和收據、檢驗 ID 參數及 epoch、提交狀態與收據，測得兩次80競爭只一次成功、同 ID 重試不重扣；兩個 abort 時點均無部分交易；已提交但忽略回覆後關頁再開可讀回；舊 epoch 被拒絕。 Web Locks 同源主頁關閉釋放之測試和交易內 fencing 是分開的兩種驗證。
- 故障代理使用明確 tx.abort、主動放棄回覆及關頁；**沒有真的殺掉瀏覽器程序或模擬斷電、儲存空間耗盡、OS crash、瀏覽器 profile 清除、跨裝置或網路副作用**。不要用結果概括所有平台或所有應用。
- 程式不是可直接部署的交易服務：只驗證單一合成 positive integer 命令、受控 epoch、單一資料庫和簡單 ID 範圍，沒有正式產品授權、業務錯誤收據、schema migration、外部 outbox、備份、攻擊輸入及長期歷史清理。實際方案須補必要契約與定點驗收。

正式標準來源及適用條件詳對應[知識文件](../../knowledge/data-reliability/atomic-command-persistence.md#主要來源2027-01-02-查閱)。
