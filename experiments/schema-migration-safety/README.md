# 資料版本演進、精度、回寫與原子遷移（隔離）

- [對應正式知識](../../knowledge/data-reliability/schema-evolution-and-migration.md)。
- 2027-01-02，Python 3.12.16、SQLite 3.55.0（Python 內建 sqlite3）、可用的 jsonschema 4.26.0 MIT validator。未安裝未知套件、不用網路及任何正式遊戲資料。
- [原創程式](schema-migration-safety.py)、[結果](schema-migration-safety.results.json)。

## 重現

~~~sh
python3 experiments/schema-migration-safety/schema-migration-safety.py /tmp/schema-migration.results.json
~~~

僅使用已有可信任的 Python/jsonschema 4.26.0；需要新環境時依實際授權及既有依賴管理決策。驗證與資料庫實際執行，程式用 TemporaryDirectory 建立合成資料庫及備份，離開關閉連線並清理檔案。兩次現有環境 JSON 結果完全相同。

## 觀察重點

1. 真 Draft 2020-12 驗證下 optional/required，default annotation 與 open/closed 物件的相容性不同；舊版重新組成白名單資料會讓未知欄位消失，即使新版仍接受。因此 read/write roundtrip 需另驗。
2. 真 SQLite 的兩種中斷故障代理、合法重試與 no-op 重跑、舊版拒絕寫新版、獨立 backup/reopen 驗證。另測 schema version 提前單獨提交的負向控制，證明標頭無法證明實際資料已升級。
3. 合成規格精度驗證：十進位字串轉整數小單位，保留顯式0、缺省值才補、未知 extensions 完整相同；不自行對不足最小單位、超出該合成契約上限的舊資料取整。無論首筆是否已執行，合法例外 rollback 都保留原始列與版號。

**不是** 真實產品 migration、實體裝置斷電、磁碟損毀、瀏覽器容量、長期資料量、跨端相容性或 Protobuf/Avro/Ajv 實際試驗。程式中的業務精度、預設值及資料結構全為合成；不能直接將它們套入使用者存檔。編碼容量、來源 schema、可信備份、校正舊 bug 的授權及 migration 成本須依產品另立契約。
