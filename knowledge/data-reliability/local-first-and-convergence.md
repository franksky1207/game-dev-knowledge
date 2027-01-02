# Local-first、離線同步與業務不變條件

**適用範圍：** 個人知識／筆記、文檔共編、創作工具、教育產品、離線 App、遊戲或其他持久化資料。重點不是把所有資料改成 CRDT，而是選擇合適的資料權威與同步邊界。

## 把離線能力、資料所有權與同步語義分開

Local-first 是產品設計取向：工作以本機可用資料為先，網路同步通常不阻斷日常操作；可匯出、恢復、轉移資料，避免服務或帳號失效即失去作品。Ink & Switch 2019 年論文以若干原型說明同時追求離線、協作與資料所有權的可能性；不是所有原型已驗證大規模營運，也不是對每種資料都保證離線提交。實作至少須做三個決策：

1. **工作副本**在哪裡，未同步、已同步、衝突、最後成功備份各是什麼狀態？
2. **合併**是否保留每次編輯的意圖、權威結果及業務約束？
3. **資料可攜性**是否包含版本、資產和可重建的意義，而不只是雲端同步檔？

例如筆記內文字、圖形物件與批註適合研究可合併編輯；帳戶扣款、唯一領取、多人競賽排名與限額通常需要更強的權威決策。兩者可共存，不必統一成同一種資料模型。

## 用不變條件而非框架名選擇資料模型

I-confluence（invariant confluence）的核心檢查：給定共同合法祖先狀態 S，若兩副本各自從 S 執行合法交易，得到 S₁、S₂，合併後是否**仍滿足業務不變條件 I**？若找得到反例，不能光憑合併終將收斂，就承諾所有合法動作都可在完全無協調下完成並保持 I。Bailis 等人的論文在其系統模型假設下給出免協調執行的必要充分條件；實際產品還要處理授權、惡意輸入、備份、版本及多資源交易。

| 資料意圖 | 候選語義 | 重要限制 |
|---|---|---|
| 每人自行建立且 ID 唯一的批註或書籤 | 集合／可合併資料類型 | 「刪除後再離線新增」須定義，不能只把所有集合聯集當完整刪除語義。 |
| 多人同時編輯文字、列表、圖層 | 文字／列表 CRDT，允許局部衝突提示 | 游標、撤銷、格式、共同祖先和 ID 要正確建模；兩人修改同一屬性有歧義。 |
| 多人增量計數 | 增減型計數器 | 收斂的增減總和不能保證餘額非負。 |
| 道具、金錢、預算、庫存、不可重複獎勵 | 具權威的不變條件檢查與原子命令；或限定權利的 escrow | 同時消耗同一份有限資源必須序列化或拆分權利；跨資源交易不能只靠各欄位自動合併。 |
| 純本機單人創作 | 本機交易、版本化匯出及明確恢復 | 無協作需求時，不必為流行性採大型同步框架；不同裝置與備份需明確取捨。 |

**可重用反例（自行推導）：** 共同祖先 100 點。兩離線副本各成功花費 80 點。若以最後寫入值合併，餘額都為 20，卻已發放價值合計 160 的成果；以兩次實際增減合併，餘額成為 −60。前者丟失更新且違反守恆，後者收斂但違反非負。即使每次局部交易原子、命令 ID 唯一，仍無法同時滿足這個共享限額。本機跨分頁同庫實測也重現了相似的「過期讀取／原子寫入」反例，見[命令可靠性實驗](../../experiments/idb-atomic-commands/README.md)。

Balegas 等人的 bounded-counter 研究提供第三條路：將可消耗的權利（例如共 100 點）拆給各副本。各副本只能花自己的份額，權利轉移亦依單向累積資訊傳遞。在正確且各副本局部操作序列化的假設下，不用每次向中央請求即可避免超支；但副本權利不足時，離線仍可能無法消耗別處尚未使用的額度，重新分配需要聯繫。這是一種**明確受限的離線承諾**，並非任意雙花防護、即時全域剩餘值或通用多物件交易。對單機產品通常先求簡單可靠，不為了「免伺服器」無端引入權利轉移協議。

## 原始碼確認：共享資料本體與網路同步不是同一層

2027-01-02 讀取下列實際固定版本的精選原碼（唯讀，未安裝、執行或跑跨框架效能比較）。

| 開源專案 | 實際查閱位置及可推導的設計 |
|---|---|
| Automerge Rust 核心 0.13.0，main [bc2d09e](https://github.com/automerge/automerge/tree/bc2d09ef52672fc7b1453d249c2995e9345ea381)，[MIT](https://github.com/automerge/automerge/blob/bc2d09ef52672fc7b1453d249c2995e9345ea381/LICENSE) | [sync.rs](https://github.com/automerge/automerge/blob/bc2d09ef52672fc7b1453d249c2995e9345ea381/rust/automerge/src/sync.rs#L1-L21) 的點對點核心協定假設可靠、有序訊息流，每個對端維護個別同步狀態（已知 heads、在途訊息等），往返傳送所缺資料；[autocommit.rs](https://github.com/automerge/automerge/blob/bc2d09ef52672fc7b1453d249c2995e9345ea381/rust/automerge/src/autocommit.rs#L705-L735) 先完成本地內部交易再套用變更或合併；[get_all](https://github.com/automerge/automerge/blob/bc2d09ef52672fc7b1453d249c2995e9345ea381/rust/automerge/src/autocommit.rs#L1320) 可讀取衝突多值。 |
| Yjs main [6f37fde](https://github.com/yjs/yjs/tree/6f37fde1837f6c6957df155b640165abf00ea456)，package.json `@y/y` 14.0.0-rc.31，[MIT](https://github.com/yjs/yjs/blob/6f37fde1837f6c6957df155b640165abf00ea456/LICENSE)；此為查閱的預發行分支版本，不是正式建議版本 | [encoding.js](https://github.com/yjs/yjs/blob/6f37fde1837f6c6957df155b640165abf00ea456/src/utils/encoding.js#L246-L327) 對收到的結構資料扣掉已知 ID 範圍，再整合可套用部分；缺依存項、待刪除項先保留，後續有缺項資料才補整合。[狀態差量編碼](https://github.com/yjs/yjs/blob/6f37fde1837f6c6957df155b640165abf00ea456/src/utils/encoding.js#L382-L433) 使用對端已知狀態編碼差異。 |

兩者思路都避免用整份「最新」JSON 直接覆蓋另一份工作，並能減少重傳；但 Automerge 核心協定對傳輸的假設和 Yjs 編碼更新的可重複套用不能混成同一保證。Automerge 的[衝突文件](https://automerge.org/docs/reference/documents/conflicts/)另說明同一屬性的並行寫入在預設讀取時有確定性選值，但其他衝突值可另讀；此選值依操作 ID 而非用戶裝置的牆鐘時間。資料「確定性選出一值」不是自動理解使用者想保留哪個標題。另一問題是清理歷史、校正 schema：兩台裝置若各自生成初始物件，不能假定相同屬性名稱就是同一物件，應使用共同初始版本或經驗證遷移方式（參[建模指南](https://automerge.org/docs/cookbook/modeling-data/)）。

注意：原始碼確認不等於已取得平台效能、跨版本互通、惡意變更隔離、長期資料成長、加密或正式產品驗收。若採較新的 repo 同步框架，其網路與儲存 adapter 需另外查固定版本，不能用核心 protocol 推定。網路同步提供傳輸與合併，不自動保證隱私、授權、撤銷共享、所有副本的保存期限。一般用戶本機資料仍可能因裝置遺失、容量政策、瀏覽器清除等消失。

## 應用設計與驗收

- 以資料種類分邊界：可合併的工作副本（文稿、草圖、收藏標籤等）即時呈現；有限資源交易以權威命令結算。未確認的操作在 UX 上顯示準備中／待同步／衝突，不能先宣稱不可逆的正式成果已成功。
- 可用閉包或小型模型測試每個合併策略：相同操作重複、順序顛倒、兩獨立合法路線合併、斷線後再來、舊版 schema 客戶端、複製同一 ID、刪除與更新競爭、拒絕／撤回分享。重要不變條件在每一步必要時檢查，不只檢查最後兩份資料相等。
- 區分收斂和守恆；正式權威交易另見[命令及存檔的可靠性](atomic-command-persistence.md)。相對於永遠離線可提交，產品可能選允許離線編輯草稿但保持待決、上線再提交；需清楚說明「離線可用」包含哪些可逆行為。
- 測量在同樣真實資料分布下的更新大小、首開、合併、歷史成長、壓縮和錯誤恢復；手機、長時間離線與跨版本是不同案例。資料匯出、獨立備份和版本恢復不能用同步狀態的單次成功取代。

## 主要來源與證據級別

全部查閱 2027-01-02；論文與官方文檔只引用連結並提煉方法，不複製第三方內容。各論文、文件授權以原頁為準，不由公開可讀推定可重新散布。

- Kleppmann 等，2019，[Local-first software](https://www.inkandswitch.com/essay/local-first/)；作者原始論文及數個原型經驗，概念和外部實驗證據。
- Bailis 等，2014，[Coordination Avoidance in Database Systems，arXiv:1402.2237v4](https://arxiv.org/abs/1402.2237v4)（arXiv 非專屬發布授權，以原頁為準），形式化證明及外部原型評估。
- Balegas 等，2015，[Extending Eventually Consistent Cloud Databases for Enforcing Numeric Invariants](https://arxiv.org/abs/1503.09052)，bounded counter 與 Riak 原型外部實證；本庫未執行。
- Automerge、Yjs 上述固定 SHA、MIT。原始碼確認；未執行第三方程式、未導入框架；相關官方文件可能隨版本演進。

## 長歷史壓縮不等於忘記因果或重新授權舊操作

要區分已刪正文payload、為了編輯位置或收斂仍需要的身份／因果資訊、舊交易收據、可復原版本與外部備份。若直接清除刪除標記（tombstone）並接受老副本舊upsert，原物件可能復活；若忘記已消費事件ID，可能再次產生合法外部效果。不能只以「最後更新超過N天」判定任意離線副本都已見過刪除；允許任意舊客戶端繼續合併時須保留演算法所需的因果資訊，或有可靠的所有相關副本因果穩定保證。若採權威快照世代切換使舊副本必須重建，則清楚定義不相容寫入門檻、身份不重用和如何讓合法未同步草稿再被使用，而非盲目重新提交其原交易。

**成熟案例（2027-01-03唯讀）：** [既有固定Yjs 6f37fde](https://github.com/yjs/yjs/tree/6f37fde1837f6c6957df155b640165abf00ea456) [Item.js L362–392](https://github.com/yjs/yjs/blob/6f37fde1837f6c6957df155b640165abf00ea456/src/structs/Item.js#L362-L392) gc刪除的payload時，依條件保留ContentDeleted或用原id/length建GC；[GC.js](https://github.com/yjs/yjs/blob/6f37fde1837f6c6957df155b640165abf00ea456/src/structs/GC.js)仍有deleted、id與length，並非忘記所有歷史身份；[transaction-helpers.js L249–267](https://github.com/yjs/yjs/blob/6f37fde1837f6c6957df155b640165abf00ea456/src/utils/transaction-helpers.js#L249-L267)只在適用條件、未keep且gcFilter允許時回收；[UndoManager.js L240–243](https://github.com/yjs/yjs/blob/6f37fde1837f6c6957df155b640165abf00ea456/src/utils/UndoManager.js#L240-L243)保留供歷史使用的deleted結構；[官方Y.Doc](https://docs.yjs.dev/api/y.doc)及[ProseMirror binding版本說明](https://docs.yjs.dev/ecosystem/editor-bindings/prosemirror)指出恢復舊內容時可選禁GC，代價須另評估。[Automerge官方詞彙](https://automerge.org/docs/reference/glossary/)區分壓縮當前資料和保留變更歷史，僅保留現況而失去共同祖先會限制與舊文檔同步；[官方建模指南](https://automerge.org/docs/cookbook/modeling-data/)亦提醒歷史截斷的收益需實測。這些CRDT實作不等同下述單權威模型，不自行建CRDT清理器或推定任何第三方已支持任意老客戶端。

在不需任意多主寫入的權威命令系統，可用明確世代／版本fence、唯一不重用身份、完整或經驗證的有序actor序列管理歷史。單一high-water只在確實消費連續序列時成立，亂序的sequence2必須等1、或建立合適的gap集合，不能直接把「已收最大值」當「所有較小值已完成」。只有確定舊事件不能再使用或已知序列消費的前提才回收事件payload；若壓縮結果收據後不能確認原intent digest及結果，不做再次副作用，也不回傳虛構的確切成功收據。對需要精確結果、對帳、授權及待回覆重試的業務保留必要證據或提供可驗證結果；一般文稿undo的深度限制不該直接套至不可逆正式交易。

[原創歷史壓縮反例](../../experiments/history-compaction/README.md)5個案例：舊離線set以upsert令已刪除a復活；有明確失效契約拒絕；sequence2先到則等待1；壓縮舊收據仍能拒絕重做但失去確切結果；世代切換保留舊未同步草稿而不執行老事件、明確承接新ID才寫入，舊ID重用拒絕；同序列不同payload有收據時可拒絕，壓縮後只知該序列已消費。受控同步模型，未實測正式CRDT收斂、真離線多端、持久化或斷電。實際備份須另保留合規復原資料與必要的writer/replay fence；傳輸offset與業務連續序列也不同，投影快照的前綴與版本核對見[有序事件投影及重播](ordered-projection-replay.md)。相關：[命令交易](atomic-command-persistence.md)、[瀏覽器資料恢復](web-origin-recovery.md)。針對敏感內容，邏輯刪除、已壓縮本機payload、其他replica備份停止保有、物理清除及真正法規上的刪除是不同事實，不能由單一GC旗標宣稱資料全面消失。
