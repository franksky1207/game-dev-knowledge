# 民用時鐘、實際經過時間與周期事件

日曆、教學排課、跨時區日常活動、預約及長期資料系統都需要區分「每日當地09:00」「每24小時」與「在某一瞬間發生」。把所有時間先變成 UTC 秒再做所有計算，會失去民用日曆及原始時區意圖；只用當地時間又不能唯一定位實際事件。

## 模型責任

- 瞬間（instant）：UTC 時間線上的位置；適合已發生事件、跨區比較及真正經過時長。執行期短時延遲另用單調時計，不因時鐘校正倒退。
- 民用時間（civil date/time + IANA 時區）：適合使用者輸入的日曆規則。時區是歷史／未來規則，不是永遠固定 offset。不存在的時間（gap）與重複的時間（fold）須有明確完成契約：拒絕、請確認、提前／延後、略過或選定其一；不應由函式庫預設值默默替使用者裁決。
- 期間（calendar period）與經過時間（duration）：增加一天/月和增加固定秒數不是同一操作。月底重複（每月31日／月末）應保留原始 anchor；不要以本次 clamp 的日期取代下一次規則。
- 事實權威：保存語意規則、計算時區及所用 tzdb 版本／offset、已執行 occurrence 的不變ID及實際瞬間。未來時間規則更新時重新評估尚未執行的事件；已完成的收據不可重算後再次發放。使用者修改、時區遷移、異常日的處理應明定。

## 原始標準與實際 Python

查閱2027-01-03。[RFC5545 §3.3.5、§3.3.10](https://www.rfc-editor.org/rfc/rfc5545.html#section-3.3.10) 為日曆交換標準，無效日期（例2月30日）不列入 recurrence。注意 §3.3.10 同時寫不存在的本地時間應忽略，後文又將不存在與重複時間交回 §3.3.5 的 DATE-TIME 解釋，存在實際閱讀張力；本次不擅自宣告互通實作的唯一解，應查具體系統與現行規範並明訂業務契約。[RFC7529](https://www.rfc-editor.org/rfc/rfc7529.html) 對其他日曆及 SKIP 等行為另作擴展，不能把 clamp 自動當成一般 RRULE。[Temporal ZonedDateTime](https://tc39.es/proposal-temporal/docs/zoneddatetime.html)、[時區與歧義](https://tc39.es/proposal-temporal/docs/timezone.html) 說明不同 disambiguation、未來規則發生變動、保留 instant 或 local 欄位的取捨；未執行 Temporal。

本機 Python 3.12.16，IANA 系統資料 2026c。依 [Python datetime 說明](https://docs.python.org/3.12/library/datetime.html#datetime.datetime) 與 [PEP 495](https://peps.python.org/pep-0495/) 可明確區分同一 tzinfo 的當地時間算術及折返標記；比較已發生事件應以 instant 而非民用相等判定。

[隔離反例](../../experiments/civil-time/README.md)使用2026已過往的紐約時區日期，不建立真實排程：

| 情境 | 真正觀測 |
|---|---|
| 3/8 02:30 gap | 兩種 fold 指定後來回UTC均無法返回要求時間，分別變成03:30或01:30 |
| 11/1 01:30 fold | 兩個 UTC 時刻差3600秒，但 Python 同一 tzinfo 的兩值相等、相減0秒、當 dict key 只有一筆 |
| 每日09:00 vs 24小時 | 春季日曆間隔23小時，24h 後民用10:00；秋季25小時，24h後08:00 |
| 每月31日模型 | 忽略、保留anchor的clamp、迭代clamp是不同結果；後者到2月28日後3月仍28日 |

[實際既有 python-dateutil 4.0.0](../../experiments/civil-time/dateutil-results.json)（本機套件 metadata BSD-3-Clause，已讀 `rrule._iter`：組成日期和時間後直接產生候選）每日02:30 count=3 仍產生 3/8 不存在時間；獨立 `datetime_exists` 回false，而每月31日的4次只為1、3、5、7月。這是實際本機版本反例，不推論所有版本或其他引擎均如此；保存實碼文字指紋。

這不是完整 RFC RRULE 引擎、跨文化日曆、所有歷史／未來時區或實時計時器測試；probe的 wall-time roundtrip 是有限驗證方法，不代表替換現成合格日曆工具。結合[有序重播與水位](ordered-projection-replay.md)、[命令收據](atomic-command-persistence.md)及[離線事件切點](../game-systems/deterministic-time.md)確保下次規則與已完成權威分離。與[量及單位](../mathematical-methods/quantity-semantics.md)同樣要先定義資料種類，不以相同數值或顯示格式推定語意。
