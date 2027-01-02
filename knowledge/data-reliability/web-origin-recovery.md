# Web本機資料的可恢復性與備份驗收

與[命令、收據及原子存檔](atomic-command-persistence.md)、[資料語義遷移](schema-evolution-and-migration.md)、[Web發布快取](../performance-resources/web-release-cache-consistency.md)互補。本頁聚焦不可重建內容的備份責任與整個瀏覽器儲存區失去後實際恢復，而非再次解釋一般transaction或CRDT。

## 將資料依可重建程度管理

| 類型 | 主要責任 |
|---|---|
|發行資源、可重建縮圖、衍生索引|允許按需清除與從可信來源恢復；標示需再下載，避免擠壓不可重建資料。|
|目前工作草稿、未同步操作、唯一使用者資料及必要正式收據|以權威交易保存，顯示未保存狀態與錯誤；可獨立匯出/備份，不將已提交或persisted視為已有外部副本。|
|可攜備份、使用者另存或合規遠端備份|和原origin具有不同失效域才抗整庫遺失；本機外部檔不抗裝置損壞。使用者有權知道保存位置、實際時間點及範圍，不默默送外部服務。|

瀏覽器origin quota不足可先回收已確認可重建且無活躍使用的自有資源，不能無條件刪除現況、舊有效備份或其他專案儲存。若重要資料持久寫入仍失敗，保留目前頁面尚在記憶體的合法未提交工作，顯示「尚未保存」並提供可攜草稿匯出（區分正式已提交備份與暫存工作），禁止把未確認交易結果或可重試操作當正式完成。若全origin被清除且外部備份不存在，可能無法恢復；不可建立新空狀態後稱資料恢復，應區分已知缺失、損壞、尚未初始化及確實使用者選擇重新開始。單獨IDB/Cache命名隔離不能防瀏覽器的全origin逐出。

## 備份是具體資料快照，而非序列化當下所有物件

備份點應包含正式資料、與該快照一致的版本、不可重複事件收據或必要同步水位；有作者附件則包含不可重建原件或可信固定資產引用。不可只逐表讀取後由當前時間命名，可能在兩個讀取之間被另一頁提交。單一IDB資料庫以涵蓋全部依賴store的readonly transaction同時排入讀取；await request與transaction完成後，再做長時間序列化、hash及檔案輸出。跨資料庫及持久檔案須另行一致性協定（共同checkpoint ID、immutable附件版本及最後發行指標等），不可宣稱單一交易涵蓋全部技術。

依[W3C IndexedDB 3.0 2026-10-29 WD §5.4–5.5](https://www.w3.org/TR/2026/WD-IndexedDB-3-20261029/) ，commit失敗須abort，交易abort回復內部變更；這限定在該交易資料庫範圍。[HTML download演算法](https://html.spec.whatwg.org/multipage/links.html#downloading-resources)將檔案下載視為與導航不同的行為；下載啟動或生成Blob不證明使用者已保存到期望位置，更不證明文件是完整且可合法恢復。下載文件應有可辨識的內容/時間點資訊、版本、大小/完整性及範圍，必要時提示保存在來源origin以外位置，完成後提供「選檔檢查」或實際在隔離環境重建來驗證。比起僅輸出 JSON，驗收需從真正下載檔再讀回。

[原創真Chromium實證](../../experiments/web-origin-recovery/README.md) 跨store分兩次交易讀取，合法另一頁更新後出現revision1文件配revision2收據，checksum正確亦不代表語義合法；同交易快照實際下載207byte檔保存至獨立目錄，來源browser context關閉、全新context空白，真file input讀回恢復後reload仍正確。破壞檔拒絕、第一store寫入後abort兩store皆回原值、另一頁在預覽後合法更新至revision3時拒絕舊restore，保留當前資料。這是真二頁IDB與檔案下載／讀回隔離實測，不是磁碟空間壓力、真手機或遠端備份驗收。

## 匯入與恢復是不同於普通命令的明確邊界

- 選檔後先在隔離區驗格式、checksum、schema、依賴及業務不變條件；用摘要列出恢復時間、影響範圍和當下進度差異。匯入一份舊文件時，通常新增副本較安全；真正覆蓋正式資料應明確由使用者選擇並在覆蓋前留可恢復副本，對密碼／隱私與傳輸範圍另行裁決。
- 預覽生成時記錄目標身份、revision及owner epoch。正式提交再次在同一writer transaction檢查；若預覽後資料改變就保留當下新資料，要求重新預覽，不以舊預覽默默覆寫。恢復歷史資料不是簡單回退所有流水號：新writer epoch不能重用、舊非同步回呼不能污染，若有外部副作用或多裝置已同步行為需保留適當的永久收據／重新協調，不可由舊備份觸發重複交易。
- 離線未提交工作應與已提交備份分開解讀；有可靠獨立副本並不意味零資料損失。以 RPO（可接受損失到哪個時間點）及 RTO（可接受復原時間）決定備份提醒、是否提供本機自動快照或授權同步。實際量測匯出所需時間、原資料是否可繼續工作、最近驗證成功的備份時間、完整儲存區失去後所需時間與合法新寫入。若使用者選擇不備份，不宣稱安全承諾。
- 壓力及中斷驗收應分開：小型故障注入可確認abort與提示，不能冒稱裝置真容量、雲端成功同步或實體事故。清除origin的隔離演練必須以使用者授權的測試資料環境模擬，不操作真使用者瀏覽器或刪真正資料。實際恢復仍遵守[安全匯入](../security-privacy/bounded-import-and-data-minimization.md)與[來源信任](../security-privacy/release-trust-boundary.md)。

來源2027-01-03查閱W3C/WHATWG；其餘為跨域整合及隔離自編實驗。非正式產品、安全認證或法令合規。
## 可攜備份的秘密、認證及合法恢復是三種契約

來源資料完整性雜湊可發現損壞，但不能保護下載備份的私人內容或證明具權限的人製作；封裝驗證有效也不等於可無條件覆蓋更晚版本的現行正式存檔。若產品需要可攜加密備份，優先評估成熟、經審查的格式/函式庫及使用者管理方式；已合法保護的資料也不要在未授權情況下額外製作備份或送出。

[NIST SP800-38D](https://csrc.nist.gov/pubs/sp/800/38/d/final)的GCM屬具關聯資料的認證加密（AEAD）；[W3C WebCrypto Level 2 固定2026-12-16工作草案](https://www.w3.org/TR/2026/WD-webcrypto-2-20261216/)明定AES-GCM IV、additionalData、tag及PBKDF2參數，舊正式[WebCrypto API](https://www.w3.org/TR/webcrypto-1/)也有對應原語。認證的非加密關聯資料仍可被讀到，可用來綁定格式版本、必要KDF描述與範圍等，但敏感個人資料不應放在公開header。通常隨機salt與IV可連同密文保存；保證同key不重用IV及KDF/金鑰生命周期是正式安全責任，不能使用固定IV、登入時鐘或檔名當唯一性來源，也不從內容checksum直接衍生秘密。

若以使用者密碼生成便攜備份金鑰，密碼強度和選擇適合現有威脅、平台能力的KDF及參數非常重要。備份可被離線取得時，嘗試密碼的風險不由登入服務的限速解除；不要直接把普通SHA256當密碼KDF，記錄並保護版本化參數，認證前也應先對外部封裝長度、格式、支援的算法和成本上限設界線，防止不可信遠端輸入指定昂貴的運算。成熟標準、相容性、實際裝置成本及安全審查需要另做，原型迭代值不能直接成為正式設定。[OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)是密碼儲存的參考，不等同可攜備份完整設計。提供使用者理解的密碼保管/復原界線，不能保證忘記密碼後仍能解開真正加密資料；沒有適用的安全需求則不必強加會增加資料遺失風險的密碼流程。

[合成隔離實證](../../experiments/encrypted-backup-envelope/README.md)使用Node24.24.0真WebCrypto、亂數salt/IV及PBKDF2/AES-GCM：相同資料兩次匯出密文不同，合法還原讀回正確；錯密碼、修改密文、修改接受範圍內header revision、header空白改變、混用另一匯出header/cipher皆拒絕；超額KDF參數在KDF前拒絕，有效認證但業務值不合法亦拒絕。真舊備份可以成功解密而仍需恢復政策，不能自動覆蓋現行新版。兩次實驗布林證據一致（封裝本體不要求位元一致）。未驗證真瀏覽器、正式格式、密碼安全成本、金鑰管理或完整原子還原。實際流程要在解密、驗證schema/來源版本、使用者確認及交易接管等全部通過後才提交恢復，失敗不得修改現行存檔。與[來源信任](../security-privacy/release-trust-boundary.md)、[有界外部輸入](../security-privacy/bounded-import-and-data-minimization.md)及原備份權威共同使用。

大型備份不能假設每個區塊各自認證就代表整份完整。可優先審查成熟的有序stream AEAD，例如[libsodium secretstream官方契約](https://doc.libsodium.org/secret-key_cryptography/secretstream)的state、message tag及TAG_FINAL；應用需要確認真正收到合法終止標記，不能將EOF或前N個區塊已驗證直接宣告成功，也不得因某些區塊合法就部分覆蓋正式存檔。延伸本庫相同隔離實驗，藉系統既有libsodium1.0.18 C API實跑三訊息（非建議採用舊版）：完整3frame通過；截掉最後一個，前2個驗證成功但沒有FINAL，應用拒絕；移除中間、重覆、反序皆frame認證失敗，FINAL後額外frame由應用守門拒。兩次布林結果一致，原始亂數key不保存。這證明分塊早期認證、終止完整性及最終還原提交是分別的責任；非生產格式、安全版本或大型記憶體測驗。可先在有界暫存或其他安全隔離環境收集完整已認證資料、最後驗schema與業務條件後原子替換，避免長資料一次解碼或未完成時改正式狀態。
