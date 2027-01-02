# 事件投影、重播與完成邊界：不能把最大序號當完整進度

適用於跨服務資料查詢索引、遊戲／文件的衍生統計、收藏或活動摘要、長任務的可回復進度。現有[權威交易](atomic-command-persistence.md)處理原子命令及收據；此處處理**已經合法提交的事件怎麼衍生為讀模型及如何重建**，而不是建議任何產品全部事件溯源化。

## 三個不同的層次及位置

- **權威事件序號／stream revision**：同一聚合物件的合法不可變提交次序，可用樂觀版本條件防止過期寫入。不是裝置牆鐘時間，不應拿另一 stream 的序號比較為全域先後。
- **收件／傳輸位置**：已送達的最大值不一定代表更早的訊息都到齊，讀到的位置也不同於已完成業務副作用。可能重複、亂序、失連、重新指派。
- **衍生投影已完成邊界**：前綴真正完整處理的位置。若 event stream 契約明定從1起無缺口、每序號不可重複且內容固定，可以在後續事件到達時先持久保存、等下一個缺失序號，依序更新投影及 checkpoint。只有確認的完整前綴才可向前移動。「最大已收序號」是技術進度提示，不等於可刪除或宣稱完成。
- 對投影更新與 checkpoint 用同一原子交易；如果兩者分在不可共同提交的服務，就要有正式 outbox／inbox、重複去除、重新查回及明確失敗狀態。收到同一 ID 且同 payload 可重送，內容不符須報衝突，不可默默以最後者覆蓋。gap 亦需容量、逾時、重請、重建、權威驗證等策略，避免長期無上限堆積。重新建置可保留仍有效的舊版本，驗證後原子切換，不混合不同來源。

**這個「連續序號」方法僅適用於明確承諾無缺口的應用事件流。** Kafka 等日誌 transport offset 可能因壓縮、事務控制與中止出現間隔，offset 是傳輸位置，不是本例 seq。要依來源已知有效 record、nextOffset、partition/leader epoch、checkpoint 等契約處理，不能把每個缺數字都當漏失永久等待，也不能把單一 partition 的最大數直接當全域水位。

## 成熟原理（2027-01-03 查閱）

- Microsoft [Event Sourcing](https://learn.microsoft.com/azure/architecture/patterns/event-sourcing)、[CQRS](https://learn.microsoft.com/azure/architecture/patterns/cqrs)：append-only event stream、樂觀並行控制、materialized view、重播及 snapshot 增量恢復。事件源是權威，snapshot 只是在該事件序列、版本及算法下的可衍生快照。並非所有小型 App 需要 CQRS／事件溯源，若原子狀態表和收據足夠，另建事件流反而提高維護成本。
- Apache Kafka 4.1 官方 [KafkaConsumer Javadoc](https://kafka.apache.org/41/javadoc/org/apache/kafka/clients/consumer/KafkaConsumer.html) 說明 fetch position、committed position 分離，以及業務結果和 offset 同存 DB 可原子提交；[Log compaction](https://kafka.apache.org/41/design/design/)保留 key 的最後值、offset 間可能缺 record，[Message Format](https://kafka.apache.org/41/implementation/message-format/)甚至允許壓縮後空 batch 保留 sequence。增量變更事件（append、扣款、次數）不能任意採「只留最後 event」取代歷史，除非該事件流的設計就是完整可替換狀態且可證明重建語義。
- Debezium [3.4 Outbox Event Router](https://debezium.io/documentation/reference/3.4/transformations/outbox-event-router.html)把資料交易與 outbox row 同提交、後續 CDC 路由；事件 ID 可協助消費端辨識重複、aggregate ID 是路由鍵。這不自動保證第三方服務及所有 DB 副作用 exactly once；未實作或部署上述服務。

**實際原碼核對：** Kafka release 4.1.2 annotated tag 對應 commit [c82fd9b](https://github.com/apache/kafka/tree/c82fd9b934b4c1e6fa799e3f1dcc8f08d997740c)，[Apache-2.0 根 LICENSE](https://github.com/apache/kafka/blob/c82fd9b934b4c1e6fa799e3f1dcc8f08d997740c/LICENSE)已讀。[KafkaConsumer.java](https://github.com/apache/kafka/blob/c82fd9b934b4c1e6fa799e3f1dcc8f08d997740c/clients/src/main/java/org/apache/kafka/clients/consumer/KafkaConsumer.java#L69-L80)明確 offset 不保證連續，[L322-L342](https://github.com/apache/kafka/blob/c82fd9b934b4c1e6fa799e3f1dcc8f08d997740c/clients/src/main/java/org/apache/kafka/clients/consumer/KafkaConsumer.java#L322-L342)文件說明 DB結果與 offset共同提交；[ConsumerRecords.java](https://github.com/apache/kafka/blob/c82fd9b934b4c1e6fa799e3f1dcc8f08d997740c/clients/src/main/java/org/apache/kafka/clients/consumer/ConsumerRecords.java#L38-L72)保存每 partition 的 nextOffsets，與 records 集合分開；[FetchCollector.java L169–199](https://github.com/apache/kafka/blob/c82fd9b934b4c1e6fa799e3f1dcc8f08d997740c/clients/src/main/java/org/apache/kafka/clients/consumer/internals/FetchCollector.java#L169-L199)在目前 position 匹配時讀取 records，而 nextFetchOffset 已前進會另更新 subscription position，回傳 OffsetAndMetadata（含 lastEpoch）。實際來源故不能從已返回 record 的 max seq 推測安全傳輸進度，尤其是壓縮及 control records；業務端仍須遵守其真正完整提交邊界。未執行 broker/consumer。

## 版本化快照與重建

快照至少記錄 stream identity、已完成位置、來源／前綴內容指紋、投影算法版本及資料表示 schema。新投影算法可能改變歷史事件意義，不能把舊快照直接接新算法 suffix。可以保留舊投影供已發版 consumer、明確證明前綴兩個算法相容、實作經驗證快照 migration，或從仍可得的合法歷史重建新投影。原歷史若已依法／依約授權刪除或做 compaction，先確立能否由合法 snapshot/context 重建，不假定還能要求原始資料。讀介面應能知道投影目前完成到哪個權威版本，不能用等待/卡頓或不吻合的數字暗示權威已變。

### 歷史事件 upcasting：格式相容不等於歷史語意可還原

資料契約變更可在讀取舊事件時以明確 version chain 轉成目前 reducer 所需表示（upcast），不必改寫原始歷史。但舊值的單位、幣別、取整、身份、取消狀態等應依當時正式規則轉譯，不能以今天的預設或外部可變服務推定。如果必要欄位無法由舊契約決定，拒絕或保留待遷移狀態，不捏造；每個支持的歷史 revision 均需要相容證據，最新和上一版相容不意味最早版可讀。參見[狀態 schema 遷移](schema-evolution-and-migration.md)。

[Axon Framework 4.12 Event Versioning](https://docs.axoniq.io/axon-framework-reference/4.12/events/event-versioning/)將序列化事件逐 revision upcast、允許 one-to-many 與 context-aware；[Event Snapshots](https://docs.axoniq.io/axon-framework-reference/4.12/tuning/event-snapshots/)說明 aggregate revision filter。對照其 [5.x 開發中的 Upcaster Migration](https://docs.axoniq.io/axon-framework-reference/development/migration/paths/upcasters/)轉向 handling-time 的單事件 mapping，明確指出任意讀取起點不能可靠重建 prior context。5.x development 不是某一固定 release 的功能驗證；此差異證明不要從框架名稱推定跨版本方法同樣支持。[Confluent Schema Registry compatibility](https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html)亦區分逐版 backward 和 backward-transitive，僅檢 schema 相容仍非舊事件的數值／業務邏輯相容。

同日實查 Axon Framework 4.12.0 commit [3cb0254](https://github.com/AxonFramework/AxonFramework/tree/3cb0254e037070da22e21ff589c8b001dc0d63e6)，[Apache-2.0 LICENSE](https://github.com/AxonFramework/AxonFramework/blob/3cb0254e037070da22e21ff589c8b001dc0d63e6/LICENSE.txt)：
- [GenericUpcasterChain.java](https://github.com/AxonFramework/AxonFramework/blob/3cb0254e037070da22e21ff589c8b001dc0d63e6/messaging/src/main/java/org/axonframework/serialization/upcasting/GenericUpcasterChain.java)依配置的 upcaster 次序逐個套 stream，沒有自動證明遷移規則正確或替任意缺失版本編造可行轉換。
- [SingleEventUpcaster](https://github.com/AxonFramework/AxonFramework/blob/3cb0254e037070da22e21ff589c8b001dc0d63e6/messaging/src/main/java/org/axonframework/serialization/upcasting/event/SingleEventUpcaster.java)、[EventMultiUpcaster](https://github.com/AxonFramework/AxonFramework/blob/3cb0254e037070da22e21ff589c8b001dc0d63e6/messaging/src/main/java/org/axonframework/serialization/upcasting/event/EventMultiUpcaster.java)分別從單筆與多筆 generic mapping 繼承；[ContextAwareSingleEventUpcaster](https://github.com/AxonFramework/AxonFramework/blob/3cb0254e037070da22e21ff589c8b001dc0d63e6/messaging/src/main/java/org/axonframework/serialization/upcasting/event/ContextAwareSingleEventUpcaster.java)有跨 entry context 的接口。進一步 [SingleEntryMultiUpcaster.java L32–37](https://github.com/AxonFramework/AxonFramework/blob/3cb0254e037070da22e21ff589c8b001dc0d63e6/messaging/src/main/java/org/axonframework/serialization/upcasting/SingleEntryMultiUpcaster.java#L32-L37)實際 flatMap，[ContextAwareSingleEntryUpcaster.java L37–45](https://github.com/AxonFramework/AxonFramework/blob/3cb0254e037070da22e21ff589c8b001dc0d63e6/messaging/src/main/java/org/axonframework/serialization/upcasting/ContextAwareSingleEntryUpcaster.java#L37-L45)每次 upcast stream 建立即次 context 後逐筆 map，不自動讀前一次 stream 的 context。若歷史轉譯依賴 earlier state，從任意 prefix compacted snapshot 進入必須保留與原本同等的 context，否則只能從仍有完整歷史的地方重建或拒絕。
- [RevisionSnapshotFilter.java](https://github.com/AxonFramework/AxonFramework/blob/3cb0254e037070da22e21ff589c8b001dc0d63e6/eventsourcing/src/main/java/org/axonframework/eventsourcing/snapshotting/RevisionSnapshotFilter.java#L80-L88)對設定 aggregate type 的 payload revision 比對，其他 type 返回 true；是針對特定 type 的 filter，不是全域校驗快照的語意、來源及指紋。不要僅因 revision 字串一樣就認定快照由相同 reducer 產生。未執行 Axon。

[本輪 mixed event migration 實證](../../experiments/projection-watermark/migration-results.json)（原創 Python、Fraction 精確轉 minor unit 和真 SQLite）：
- 混合 v1 major-unit decimal string、v2 minor integer、v3 money object 共4筆事件，按 v1→v2→v3 串接，USD330、TWD171 minor units；重跑同 upcast idempotent、原事件序列不改。直讀 v3 拒絕3筆舊事件是預期行為；小於一個 minor unit 的值、缺歷史幣別、布林冒整數和未知未來revision 4反例都拒絕。例中兩種幣別定為百分位屬 fixture 規格，真實產品不能假設所有幣別都恆為100。
- context-aware 例：舊「設 USD → charge 1.25 → 設 TWD → charge 1.00」。全流為 USD125/TWD100；從 seq1 快照讀出歷史 USD context 後走 suffix 得同結果，不含 context 時安全拒絕；硬塞今天預設 TWD 則誤成 TWD225。只驗 schema 能讀和 replay cursor 到頂不足以保證金額意義。
- one-to-many 例：單一 historic seq1 bundle 展成扣20與取得1物件。故意在第一效果 commit 並標 parent cursor=1 後中斷，重播當已完成、最終80/0物件/cursor1；把同一 parent 衍生的兩效果與完成位置放在同一交易、在相同故障邊界 rollback 後完整重播，最終80/1物件/cursor1。此為真交易注入中止而非 OS crash，原理與[原子收據](atomic-command-persistence.md)互補。

### 和歷史壓縮、離線合併的分工

[Local-first 及歷史壓縮](local-first-and-convergence.md)另驗刪除內容不等於忘記事件／物件身份；舊 generation、尚未完成的序列 gap、tombstone、同意圖重送與舊離線操作必須保有對應合法歷史證據。能從新快照重建某個純讀投影，**不**授權刪除權威的舊 tombstone／身份／收據必要資訊或降低同步安全。反之，已做合法壓縮而不再保存原資料，就不能承諾從任意古早快照、隨意處理缺失歷史 context 或重新執行已未知的舊交易結果。需要建立新快照 epoch/revision、可驗重建的必要身份與保留範圍、明確拒絕不可相容舊副本或給使用者審查 rebase 的入口。不把分散式 CRDT、無缺口單 stream 業務 seq 及 transport offsets 混成一種語意。

## 時間窗口：event-time watermark 不等於序列完成邊界

分期統計（遊戲每日／每週活動、教學作答摘要、資料處理及報表）另有一類「應歸在哪個時間段」的問題。**事件發生時間（event time）**用來分組，**處理時間（processing time）**反映系統收到／計算時間，可用於等待與提前回報；**event-time watermark** 是來源對歷史事件尚可能到達的估計或承諾，不是上面說的整數序列 checkpoint。合法事件發生時間由業務權威決定，不因分布式串流架構自行重定義真實時間、版本、時區或每日規則。若是登入限額、權威競賽結算等不可逆規則，必須依正式可接受時間及交易權威，不能把近似 watermark 直接當成玩家可以／不可以獲獎的認定。

- 窗口 [start,end)，由事件時間與明確時區/邊界規則決定。遲到訊息若依到達時刻分日，可能被算進錯誤週期；各來源可能持有不同 event-time 進度。多來源通常以仍活動來源的最小 watermark 作保守全域決策，閒置來源在明確 timeout/協議下退出可避免卡住，但恢復時的舊事件可能成為 late。
- 需要明確輸出協議：暫時／準時結果、允許遲到內修訂、最後封存、逾期拒絕或 side output／報告。watermark 只是估計時，太早關窗會漏資料，太晚則延遲並多保留狀態。追加 cumulative pane 必須單 key＋revision 的 upsert 或可證明的 delta/retraction，不能把每次已含先前資料的完整 sum 再相加。
- **重播確定性**：同一合法事件集經不同 arrival／processing-time 排程，暫時結果或逾期資料可能不同。若要重播當時實際輸出，要保存必要事件時間、當時決策次序、watermark、trigger、idle 狀態、去重及 correction revision、政策版本等；若只是重新建立理想歷史統計，可用所有仍合法持有且納入規格的事件按 event time 重算，但不能冒稱重現曾發布的所有 panes。
- 窗口清理釋放 aggregate state 不等於可以毫無條件忘記已處理事件 ID、因果前綴、舊副本權威或 tombstone。與[歷史壓縮](local-first-and-convergence.md)一致：保留長度需和晚到、重送、離線及 generation 期限共同設計；若舊身份已合法移除，只能依契約拒絕舊重送、重建或另行審查，不能猜結果。窗口版本在 schema 或 reducer 改動時也需明確遷移／重建。

[Apache Beam Programming Guide](https://beam.apache.org/documentation/programming-guide/) 說明 event vs processing time、AfterWatermark、early/late trigger、accumulating 與 discarding panes；[Apache Flink 2.0 Watermark](https://nightlies.apache.org/flink/flink-docs-release-2.0/docs/dev/datastream/event-time/generating_watermarks/)、[Window](https://nightlies.apache.org/flink/flink-docs-release-2.0/docs/dev/datastream/operators/windows/)（2027-01-03查閱）說明每個來源估計進度、idle、allowed lateness 和 side output；各 framework/runner 具體 trigger 與邊界可能不同，不能把下列自編模型當工具的精確語義或原本正式遊戲規則。未執行 Beam/Flink。

同日核對 Flink release 2.0.0 commit [cc017da](https://github.com/apache/flink/tree/cc017da9ae12ea58d473d730a84d39440ef928a3)（[Apache-2.0 根 LICENSE](https://github.com/apache/flink/blob/cc017da9ae12ea58d473d730a84d39440ef928a3/LICENSE)實查）。[BoundedOutOfOrdernessWatermarks.java L54–69](https://github.com/apache/flink/blob/cc017da9ae12ea58d473d730a84d39440ef928a3/flink-core/src/main/java/org/apache/flink/api/common/eventtime/BoundedOutOfOrdernessWatermarks.java#L54-L69)保留 maxTimestamp，周期發 maxTimestamp−boundMillis−1；[WatermarksWithIdleness](https://github.com/apache/flink/blob/cc017da9ae12ea58d473d730a84d39440ef928a3/flink-core/src/main/java/org/apache/flink/api/common/eventtime/WatermarksWithIdleness.java#L65-L81)實際以 activity 更新監測並發 idle；[StatusWatermarkValve.java L214–284](https://github.com/apache/flink/blob/cc017da9ae12ea58d473d730a84d39440ef928a3/flink-runtime/src/main/java/org/apache/flink/streaming/runtime/watermarkstatus/StatusWatermarkValve.java#L214-L284)將 idle channel 排除，回復需視是否已達 last watermark 重新 align，通常使用 aligned 活動來源最小值且只前進；全部 idle 的某些條件會 flush max。下列 toy 全部 idle 時僅 hold，沒有運行 Flink，兩者不宣稱等同。[WindowOperator.java](https://github.com/apache/flink/blob/cc017da9ae12ea58d473d730a84d39440ef928a3/flink-runtime/src/main/java/org/apache/flink/streaming/runtime/operators/windowing/WindowOperator.java#L609-L675)實碼在 cleanupTime≤watermark 認定窗口晚到，cleanupTime 為 window.maxTimestamp+allowedLateness 且有 overflow 保護；本 toy 明定 end+5 的邊界，而真毫秒半開窗口 maxTimestamp 為末端包含的最後毫秒，直接搬 end 值可能出現 off-by-one。必須先定義自己使用的閉開邊界、單位與合法遲到判斷再寫回歸。

[原創離散時間窗口實驗](../../experiments/event-time-window/README.md)：雙來源、10秒窗口、5秒允許 lateness，明確保存事件及水位訊號，非即時服務或真網路。首窗口準時輸出9、遲到期間修正12、最後 final12，過期限事件另送 side output；完整歷史不套遲到丟棄規則得14，processing time 歸期分別第0窗9、20窗12（event time第0窗14、10窗7）。累積結果若全相加第一窗竟33，依 window+revision upsert（包含倒序及重送）始終12。序列化完整時間狀態後接 suffix 得逐資料一致，刻意漏掉去重資訊則第一窗誤成16。A水位30、B水位9不會關第一窗；將 B 判 idle 才推全域30，B恢復帶舊 t7/value10被送 side output；未判idle時可正常計入第一窗11。這些差異是明示政策的結果，不證明某策略必然最好；toy 仍保留全部 seen IDs 和結果旗標，沒有驗證無界串流狀態上限、持久交易、跨時區/夏令/設備偏移或實際長期服務。

## 真 SQLite 隔離實驗

[原創實驗](../../experiments/projection-watermark/README.md)使用 SQLite 3.55.0 實際落地檔案，4個非交換文件事件：set a、append b、uppercase、append !，正確輸出 AB!。自編無缺口應用 seq，每個事件重送同內容一次，完整24種到達排列；每步重新開 DB，前綴 reducer 更新和 cursor 同一交易。衝突 payload 與同 ID拒絕並保持狀態。

| 設計 | 最終24序列正確 | 關鍵限制 |
|---|---:|---|
| 收件最大 seq 就前進 cursor、跳過早期事件 | 1/24 | 最後序號4不代表完整投影，且事件可能非交換 |
| 等待已持久的連續前綴，單交易更新 cursor/body | 24/24 | 若完全缺失 seq1，已收到 seq3 仍 cursor0；必須依協議修復 gap |
| 刻意先寫投影後寫 cursor，中途注入故障 | 1個具體錯誤案例 | DB 仍可讀：重試讓 ab→abb，cursor2、2事件，checkpoint 數本身無法發現重複 |

版本變動反例：v1 append 直接接文字，seq2快照 ab；v2 append 加上括號，全部重播 A[B][!]。直接使用 v1 快照跑 v2 suffix 得 AB[!]，指紋相同、cursor合法、資料還是可讀，但結果混版而錯誤。需驗證 reducer version，不能單靠 hash 或資料 schema。這是自編四事件及真 SQLite transactions 的可重現反例；例外切點不是 OS crash，不冒稱 Kafka、跨裝置協議、真資料重建或保留政策通過。
