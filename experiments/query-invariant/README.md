# 真 SQLite 查詢重構：3VL 分區、bag、索引及 mutation

通用主題：[驗收 oracle](../../knowledge/ai-engineering/oracle-quality.md)。Python 標準庫 SQLite3 真引擎，固定原創8個小資料集（第8空表）、5個確定 predicate，固定 seed 20270103，無外部 DB、正式產品、SQLancer 安裝或執行。

```sh
python run.py > results.json
```

每 case 真 SQL 驗：
- p、NOT p、p IS NULL 的 UNION ALL bag 與基礎結果相等。
- 獨立 Python 三值邏輯計算真正選中列，含重複列；符合 SELECT WHERE p。
- COUNT(*) from WHERE p 對照 CASE SUM（空表COALESCE）及獨立數量。
- INDEXED BY / NOT INDEXED 兩計畫實際 EXPLAIN QUERY PLAN 與 bag 相符。
- SELECT id 對同 predicate UPDATE RETURNING id，savepoint rollback後確認實際所有原列恢復。
- 刻意省NULL、UNION DISTINCT、COUNT(predicate)三種錯誤變形；另同set及筆數不代表bag相同的客製兩查詢。

[結果](results.json)列次數、首個錯誤資料、實際query plan、bag反例。這些為原創 query invariant 實證，不等於 SQLancer 已測，亦不是 SQLite 缺陷。全部在記憶體、單connection、無真併行或大型val，非效能測試。對正式業務不得把 query結果行數相同當完整紀錄或權威交易已驗收。
