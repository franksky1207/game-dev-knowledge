# 民用時間與實際經過時間的反例

原創歷史日期測試，Python 3.12.16 與系統 tzdata 2026c；無外部套件、不安排任何事件。重現：`python3 probe.py`。 [結果](results.json)、[程式](probe.py)、[正式知識與來源限制](../../knowledge/data-reliability/civil-time-recurrence.md)。時區資料版本可能不同，需查看環境與判定證據；不是完整 recurrence 引擎或真實排程。

另以既有 python-dateutil 4.0.0（不要求安裝）實際核對 recurrence 及獨立存在性檢查：[程式](verify-dateutil.py)、[輸出](dateutil-results.json)。
