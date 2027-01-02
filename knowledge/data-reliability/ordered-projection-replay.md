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

## 真 SQLite 隔離實驗

[原創實驗](../../experiments/projection-watermark/README.md)使用 SQLite 3.55.0 實際落地檔案，4個非交換文件事件：set a、append b、uppercase、append !，正確輸出 AB!。自編無缺口應用 seq，每個事件重送同內容一次，完整24種到達排列；每步重新開 DB，前綴 reducer 更新和 cursor 同一交易。衝突 payload 與同 ID拒絕並保持狀態。

| 設計 | 最終24序列正確 | 關鍵限制 |
|---|---:|---|
| 收件最大 seq 就前進 cursor、跳過早期事件 | 1/24 | 最後序號4不代表完整投影，且事件可能非交換 |
| 等待已持久的連續前綴，單交易更新 cursor/body | 24/24 | 若完全缺失 seq1，已收到 seq3 仍 cursor0；必須依協議修復 gap |
| 刻意先寫投影後寫 cursor，中途注入故障 | 1個具體錯誤案例 | DB 仍可讀：重試讓 ab→abb，cursor2、2事件，checkpoint 數本身無法發現重複 |

版本變動反例：v1 append 直接接文字，seq2快照 ab；v2 append 加上括號，全部重播 A[B][!]。直接使用 v1 快照跑 v2 suffix 得 AB[!]，指紋相同、cursor合法、資料還是可讀，但結果混版而錯誤。需驗證 reducer version，不能單靠 hash 或資料 schema。這是自編四事件及真 SQLite transactions 的可重現反例；例外切點不是 OS crash，不冒稱 Kafka、跨裝置協議、真資料重建或保留政策通過。
