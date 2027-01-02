# 唯一排序與一致快照的獨立契約

2027-01-03，SQLite3.55.0、Python sqlite3，臨時本機SQLite WAL資料庫、兩個真連線，5筆合成資料。執行 `python run.py [結果路徑]`，預設results.json；暫存資料庫自動刪除，兩次結果位元一致。

- 無ORDER BY，reverse_unordered_selects故意反轉；有ORDER BY score但同分不具唯一性，更換強制索引使第一名b→a。加入固定ID次序後兩種索引均a。
- 初頁a,b後其他連線加入x(5)、y(25)，同讀交易第二頁c,d保持原版本；新OFFSET第二頁b,c重覆b、遺漏原第二頁d；live keyset第二頁c,y避免此刻重覆b，卻新增了原先不存在的資料。之後將原先看過a移至score35，keyset從同cursor續讀又出現a。

此為SQL行為與資料出版、分頁設計的合成契約證據，不是PostgreSQL、網路API簽章游標、效能或真實資料驗收。強制索引是用來呈現合法執行策略差異，不宣稱任意查詢規劃器必定自行變更。

此外另建一個暫存WAL資料庫，先清空checkpoint，再持有真讀交易。另一連線提交16次單筆追加，PASSIVE checkpoint回(0,16,0)、WAL為65,952 bytes；原快照仍1筆、即時17筆。結束讀交易後truncate checkpoint成功、WAL為0 bytes。這代表持有快照具有實際成本，不宜為每次分頁/等待互動長期扣住資料庫；未測真實容量上限、壓力或所有頁面配置。
