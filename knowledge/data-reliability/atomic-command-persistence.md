# 命令、收據與可靠本機存檔

**適用範圍：** 單人遊戲存檔、個人創作工具、教育紀錄、可離線使用的 Web／桌面 App、具有限額之產品。核心是可辨識的一次操作及其權威結果，而非每次按鈕點擊都盲目寫整份資料。

## 結果承諾的完整邊界

「已點擊、資料庫請求成功、交易已提交、硬體已保存、跨裝置有副本」是五個不同狀態。尤其在同一來源多分頁、重複點擊、網路重試或延遲工作，僅 UI 灰掉按鈕不是權威防重複。本機交易可保證單一資料庫交易的原子性，不等於不存在備份、儲存 eviction 或跨裝置衝突；跨裝置模型先看[離線同步與不變條件](local-first-and-convergence.md)。

### 推薦的命令路徑（自行整合）

- 啟動可重試的意圖前生成唯一 operationId 並保留；同一意圖所有重試使用**同一 ID ＋正規化參數**，不能把每次重試做成不同命令。識別範圍至少含使用者、帳本／文件、命令類型；不同參數碰到同一 ID 應拒絕而非拿舊結果當新結果。
- 同一權威交易內先讀取既有收據、目前狀態、必要的 owner/epoch 或 revision，檢驗身份、合法性及額度，再寫入狀態變更與不可重複的收據。若有隨機或時間依賴的正式結果，應鎖定並保存該次結果，不能在恢復時重抽。收據本身有必要結果及已提交版本，供重載或結果遺失時讀回；不需要把所有動畫、導覽、快取當成權威事件。
- 成功以交易完成／資料庫提交回覆為準，而不是個別寫入請求成功。之後再觸發純呈現事件。若跨外部服務有不可逆副作用，不能假設本機交易能橫跨網路；另設可靠送出佇列（outbox）、外部去重 ID 和處理紀錄，並分清內部成功、外部待送與外部確認。分散式 exactly-once 宣稱需說明實際涵蓋邊界，不把重試回覆當成線上所有副作用只執行一次的證明。
- 重要副作用若來自已退出或被接管的執行者，須在**當下交易**檢查 fencing token/epoch；舊執行者攜帶的過期權限不能因 JS 仍回呼而寫入新狀態。相同已提交意圖可回傳既有結果（仍須檢查授權與意圖參數），不再執行副作用。
- 保留清楚的生命週期：準備 → 確認／鎖定選擇 → 提交／回覆；意外中斷的政策需事先定義。安全的恢復應區分未提交、已提交但回覆不明、以及正式待處理工作，不能把儲存失敗解讀為「沒消耗、可以重抽」。
- 收據歷史不能無條件刪除；依可重試期限、永久業務 ID、恢復契約和快照邊界設計清理。否則過期佇列重新出現可重複執行。也不必無限保存所有衍生 UI 事件。

## Web：IndexedDB、Web Locks 與瀏覽器資料壽命

IndexedDB 的 readwrite 交易若作用域重疊，同一資料庫內按規範有順序限制。必須在交易**內部讀取狀態**，原子寫入不能補救交易外早讀的舊快照。作用域涵蓋狀態與收據等全部要一起提交的 object stores；不要先清空一筆交易、再用另一筆重寫。交易內不能隨意等待外部網路或計時器，交易活動期外存取可能被拒絕；可在外部準備非權威資料，進入 transaction 再驗證，提交後才通知呈現。

W3C IndexedDB 3.0 的 durability 選項區分預設、relaxed、strict。strict 是較強保存要求，不能保證無限壽命、備份或抵抗任何硬體損壞；讀取個別 request 成功也不代表交易已 durable。臨時衍生快取可不使用高成本 durable 設定，重要不可重建交易需依裝置及效能選擇並驗證。

同源 Web Locks 可以協調視窗或 worker 的唯一主控、同步、清理工作，排隊並於舊頁關閉時釋放。它不是跨裝置鎖，也不能讓不遵守鎖協定的程式停止寫入。要讓舊回呼失效仍需資料庫裡的 writer generation／revision 驗證；發生接管不能只改記憶體中的旗標。不同 origin、瀏覽器 profile 或可能不同 storage partition 不以同一 namespace 假定可互斥。

WHATWG Storage Standard 區分 best-effort 與 persistent storage bucket，後者也受使用者保存授權及自身清除動作限制。不能假設瀏覽器一定允許持久化；應有可查狀態及可靠匯出／獨立備份策略。跨版本匯入驗證 schema、版本、合法值及必要完整性並先試建新資料；若不相容保留舊副本，讓使用者明白恢復的是哪個時間點，避免進度默默被覆蓋。checksum 可偵測部分損毀，不等於簽章或防竄改授權。

## 桌面／伺服器：SQLite 可重用的觀念

SQLite 的 rollback journal 或 WAL 都有交易原子提交機制；WAL 追加資料記錄與提交後可讓讀者看舊快照、單一寫者繼續工作，checkpoint 再合併到主資料庫。效能、斷電保存與 checkpoint 受 journal 模式、synchronous 設置、讀者生命週期和底層檔案系統等影響；不能只為速度任意調低耐久度。WAL 的共享記憶體需求也不能直接套到任意網路檔案系統；多個 ATTACH 資料庫在 WAL 模式下各自原子、不保證當成一整組原子。若要同時寫收據與狀態，應在同一交易及可證明的一致性界線內。

在運作中的 WAL 資料庫，只複製主 db 檔可能漏掉最近更新；應使用一致性的備份 API 或等效保存方案，備份再讀回及驗證版本、內容和可恢復性。若移植到 Web、行動裝置或另一個嵌入式資料庫，不能把 SQLite 官方的假設當所有平台可用承諾。

### 進程死亡不只測例外：業務收據與 SQLite 真故障點（2027-01-03）

[實際 SQLite subprocess 隔離實驗](../../experiments/sqlite-crash-receipt/README.md)使用 Python 3 標準庫 SQLite 3.55.0，父程序等自建子程序回報明確業務切點再 SIGKILL，只終止該自建子程序。每次以新連線讀回餘額、原子收據及 integrity_check，再以原命令 ID 重試，重複重試與相同 ID 不同內容也檢查。這比純例外 rollback 更接近程式突斷，但仍不是 OS／電源／磁碟失效。

| 方法 | 實際死亡切點 | 再啟動後同 ID 重試 |
|---|---|---|
| WAL FULL、WAL NORMAL、DELETE FULL，各一個交易內扣額及收據 | begin、扣額後、收據後（均未 commit）、commit 後未回覆，共12組 | 未 commit 都保留100、0收據；已 commit 則80、1收據，重試後全部80、1收據 |
| WAL FULL，刻意錯誤將扣額及收據拆成兩交易 | 同四切點 | 中途死亡2組餘80但無收據，重試變60而只有1收據；其餘切點正常 |

**重要反例：** 所有資料庫 integrity_check 都是 ok，兩組拆交易仍造成實際業務金額不一致，證明物理完整性不是業務原子性。另一真實對照：WAL FULL writer 已 commit 且仍存活、autocheckpoint關閉，來源80與1收據；只複製主 db 讀回100與0收據，但 integrity_check 仍 ok；backup API 讀回80與1收據且與當前來源相符。完整驗收需保留一致快照的業務狀態、版本與收據，不單比「檔案存在／能打開」。

再補**真實兩進程爭鎖三案例**：第一進程在 BEGIN IMMEDIATE 後已扣額但未提交，第二進程以 busy_timeout=0 真正取得 SQLITE_BUSY（明確 IPC barrier，不猜時間），再依第一進程提交或死亡放行。正確策略第二次取得寫交易後才重新查收據：第一提交則 replay，第一死亡則 create，兩者最終都80／1收據。反例讓第二進程在持有寫交易前記住舊的「無收據」，第一提交後第二仍照舊決策扣款，再 INSERT OR IGNORE 重複收據；結果60／1收據，integrity仍ok。即使有單寫者鎖、UNIQUE id 及「沒有重複收據」都不足以證明業務只結算一次。條件檢查、權威變更、同 ID 內容一致與收據必須在同交易正確順序內；如果任一步收據 insert conflict，應確認現況並防止先前扣額留下。SQLite 官方 [Transaction](https://www.sqlite.org/lang_transaction.html)、[Isolation](https://www.sqlite.org/isolation.html)、[ON CONFLICT](https://www.sqlite.org/lang_conflict.html)分別確認 BEGIN IMMEDIATE 可能遇現有寫者、WAL read snapshot 與 IGNORE 跳過違反約束的列不撤銷所有前述語句。實驗只是一寫者兩進程的真爭鎖定點，沒有宣稱跨網路分散式服務或所有存檔並行保證。

SQLite [原子提交與 crash test](https://sqlite.org/atomiccommit.html)、[測試策略](https://www.sqlite.org/testing.html)說明其 VFS 能模擬不完整寫入、亂序及斷電型損毀；本庫未實作這些測試替身，不把 kill subprocess 冒充真斷電。官方 [PRAGMA synchronous](https://www.sqlite.org/pragma.html#pragma_synchronous)提示 WAL NORMAL 與 FULL 在失去 OS／裝置電源時的耐久保證不同；兩者此實驗均抵抗應用死亡，並無測量寫入耗時、斷電損失或推導裝置的最佳設定。Python [Connection.backup](https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.backup)明定其他 client 可同時存取下備份；本實驗為 commit 完成後存活但尚未 checkpoint 的見證，不是持續高頻並行寫入壓測。SQLite 程式為 public domain，外部官方文檔及 Python API 文件查閱 2027-01-03，只提煉程式契約。



## 本庫實證：真正 IndexedDB 的正反例（非正式產品）

[實驗與重現方法](../../experiments/idb-atomic-commands/README.md)、[結果](../../experiments/idb-atomic-commands/idb-atomic-commands.results.json)。用原創隔離命令 fixture、實際 headless Chromium 同源雙頁、100 合成點數、同一資料庫交易。沒有導入第三方程式，也沒有碰正式產品。重要結果：

| 條件 | 實際結果 |
|---|---|
| 反例：兩執行者先讀共同舊快照，各花80、原子寫入狀態和收據 | 最後餘20、兩張收據總消耗160，守恆失敗。 |
| 反例：先獨立提交扣20，故障前沒有收據，再以同一意圖重試 | 餘60、收據只記20，重複扣除。 |
| 同交易內重讀及驗證80消耗 | 兩分頁同時競爭，一成功一不足，餘20、收據80。 |
| 一樣命令 ID 同時兩次花25 | 一提交一重讀收據，餘75、收據1；同 ID 參數改為30被拒絕。 |
| 在狀態寫入 request 成功後、或兩項 request 成功後但尚未提交時主動 abort | 兩個位置都恢復原始100、無收據；另一分頁合法重試後餘65且只有一張35的收據。 |
| 提交後遺失結果（實驗主動丟棄回覆）、關頁重新開啟及同 ID 重試 | 讀回原收據，餘60、收據40；未重扣。 |
| 權威 epoch 接管、舊 epoch 嘗試寫入 | 舊寫者拒絕，新 epoch 正常花10，餘90；同源 Web Locks 舊頁關閉後第二頁可取得鎖。 |

結論限於被測瀏覽器版本、同源同 profile、合成業務契約；測試中的 abort、丟棄回覆與關頁是指定故障代理，並非實際 OS crash、真斷電、quota eviction、iOS、跨裝置或真實外部副作用測試。無宣稱解決所有一次性交易問題。若正式採用，必須以真實權威交易、實際業務規則、正式合法操作、跨版本、備份及裝置故障條件另行驗收。

## 主要來源（2027-01-02 查閱）

- [W3C IndexedDB 3.0 編輯草案](https://w3c.github.io/IndexedDB/)；重疊作用域、活動及提交、durability 選項及 schema upgrade。標準描述和本庫隔離實測分開。
- [W3C Web Locks 編輯草案，2026-11-12](https://w3c.github.io/web-locks/)；同源鎖、排隊與釋放；非跨裝置權威。
- [WHATWG Storage Standard](https://storage.spec.whatwg.org/)；storage bucket、持久模式及儲存權限。
- SQLite 官方：[Atomic Commit](https://www.sqlite.org/atomiccommit.html)、[WAL](https://www.sqlite.org/wal.html)、[Online Backup API](https://www.sqlite.org/backup.html)；資料庫原理與官方 API 契約；第一輪只查官方資料；2027-01-03 補上述 SQLite 真子程序終止與活 WAL 備份反例。
- 本文其餘命令／收據、UX 及驗收框架是跨源自行整合，非某個函式庫的原樣實作。未安裝外部依賴、未修改任何正式應用。標準和文件不以公開可讀判定再發布授權，只保留來源連結和本庫摘要。

### 部分修訂與結構路徑：JSON Patch 是差量表示，不是權威交易

[RFC6901 JSON Pointer](https://www.rfc-editor.org/rfc/rfc6901.html)的陣列位置依目前零起點索引，不是穩定業務ID；跳脫解析必須先~1再~0，並不對欄位名自動Unicode正規化。[RFC6902 JSON Patch](https://www.rfc-editor.org/rfc/rfc6902.html) 依序套用operation，test可檢查當時值；[RFC5789 HTTP PATCH §2](https://www.rfc-editor.org/rfc/rfc5789.html)要求伺服器完整修改原子成功，失敗不能留下部分結果。**媒體型別表示的操作順序與伺服器交易保障不同層**。本機函式若依序直接修改權威物件，後面的test錯誤不表示自然roll back。固定 [fast-json-patch 3.2.2 2eaa998](https://github.com/Starcounter-Jack/JSON-Patch/tree/2eaa9987c586e8fbfa8ff0f6a056a79c1dd58732)、[MIT](https://github.com/Starcounter-Jack/JSON-Patch/blob/2eaa9987c586e8fbfa8ff0f6a056a79c1dd58732/LICENSE.txt) 的 [src/core.ts L349–362](https://github.com/Starcounter-Jack/JSON-Patch/blob/2eaa9987c586e8fbfa8ff0f6a056a79c1dd58732/src/core.ts#L349-L362) 預設mutateDocument=true、false時先clone再逐項applyOperation；[L260–315](https://github.com/Starcounter-Jack/JSON-Patch/blob/2eaa9987c586e8fbfa8ff0f6a056a79c1dd58732/src/core.ts#L260-L315)有限制prototype/inherited path、可選驗證和失敗test拋錯；[src/duplex.ts L143–201](https://github.com/Starcounter-Jack/JSON-Patch/blob/2eaa9987c586e8fbfa8ff0f6a056a79c1dd58732/src/duplex.ts#L143-L201)生成invertible差量，在部分replace/remove前附舊值test。2027-01-03唯讀核對；未安裝或執行外部程式，正式採用應採安全驗證與最小允許欄位，不自行放寬prototype防護。

舊值test可能不足以核對真正編輯對象：兩人同分50時陣列重排，test /rows/0/score=50仍可通過但「原本A」變「目前B」。傳輸差量應攜帶穩定ID、必要欄位預期版本或明確representation validator；在正式權威依最新狀態解決ID及實際資料路徑、核對權限、相關欄位和依賴，再提交。REST可用 If-Match 強validator防止基於舊representation的覆蓋；但整份文件validator容易對獨立編輯保守拒絕。若支援較細欄位協調，仍需明確scope／版本契約與交易，不假定相同score、相同序列或資料自然合併皆合法。

[RFC7396 Merge Patch](https://www.rfc-editor.org/rfc/rfc7396.html)在物件欄位上用null表示移除，陣列作整體替換；不適合需要區分缺欄與明確null、或獨立協作陣列成員的所有情境。若主體是穩定物件ID的少數欄位、不使用明確null，Merge Patch較精簡；普通API也可用明確命令與狀態轉換，不必追求通用任意patch。輸入本身可含未知path、過量操作、無權修改欄位及語義不合法值，仍須[安全匯入](../security-privacy/bounded-import-and-data-minimization.md)、業務不變條件及權威事務。

[原創結構差量及真localhost HTTP試驗](../../experiments/json-delta-contract/README.md)：重排後值test通過錯改B而ID test拒絕；後段test失敗的in-place操作已改前欄，副本stage拒絕保留權威；格式正確patch令min>max仍拒絕、過期preview不提交；Merge Patch明確null被刪且替換陣列丟另一列。真HTTP壞patch 422後GET內容相同，同revision兩請求一200一412，更新GET後核對未改目標才重新送，最終合法兩修改各保留。只對受控fixture及同步event-loop成立，沒有真資料庫、安全驗證、真多程序、業務規格或正式第三方patch引擎，不能把一次PATCH直接推論外部資料持久性或所有重試的安全。
