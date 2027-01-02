# 真 SQLite 子程序中止、重試與 WAL 備份反例

通用主題：[原子命令](../../knowledge/data-reliability/atomic-command-persistence.md)。自編業務資料、Python 標準庫 SQLite，Linux 環境。請只執行於隔離測試目錄，程式建立自己的 TemporaryDirectory、自己啟動子程序並只終止該 subprocess，不接觸外部或正式資料庫。

```sh
python run.py > results.json
```

16組切點：WAL FULL／WAL NORMAL／DELETE FULL 的正確原子業務交易，各四個切點；WAL FULL 另四個故意拆交易的反例。父程序從 stdout 確認真實子程序到達切點才 SIGKILL，不靠延遲猜測。重開實際 SQLite DB 後讀餘額、收據、integrity_check，再送同 ID 原內容及不同內容；記錄所有切點與 readback。另在活著但未 checkpoint 的 WAL writer 真實對照直接複製 db 與 backup API，來源、備份及反例均用新連線讀取。

[結果](results.json)12個原子設計案例正確重試只扣一次；拆交易中途死亡兩例重扣，但 SQLite 完整性檢查仍通過。直接複製主 DB 在該條件遺漏已提交內容，backup API 正確。真 kill 應用程序，不測作業系統／電源故障、不在 SQLite COMMIT 內部任意中斷重排序、不推導物理磁碟耐久，不驗真實產品。三種耐久設定這些 process crash 均通過不表示三者電源故障風險相同。

追加3個真兩進程爭鎖：第二進程先真 SQLITE_BUSY，然後第一提交／死亡，再重新以同 ID 請求；正確都80／1收據，錯誤在 writer lock 外先查收據＋INSERT OR IGNORE 得60／1收據、DB integrity仍ok。所有程序皆自建且有明確終止工作。
