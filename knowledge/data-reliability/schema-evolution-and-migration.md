# 資料版本、語義遷移與可攜性

適用於遊戲存檔、教育／創作工具、離線資料、API、設定及跨版本匯入。核心：**資料能解析、格式能驗證、含義仍正確、來回編輯不丟欄位**是不同要求。備份也是實際可恢復性，不是匯出檔存在即可。

## 一、以兩個版本的讀／寫契約定義相容性

定義 A=舊版、B=新版，避免團隊對 backward/forward compatible 名詞方向有不同理解：

| 問題 | 必須測試的行為 |
|---|---|
| B 能否讀 A？ | 新版使用既有資料、缺欄位時是否有正式預設；原值、身份、已完成成果、精度及內容含義需保留。 |
| A 能否讀 B？ | 舊版是否能識別新欄位／額外枚舉、完整讀取或明確拒絕，而不是默默用錯誤預設。 |
| A 讀 B 後再次寫出 B 可讀的資料？ | 僅允許的變更被修改，未知欄位和語義不變；這比只讀相容嚴格。 |
| B 能否合法轉回 A？ | 確認每項新能力資料是否可逆，不能假設所有 migration 有 downgrade。重新開舊版、備份恢復和「反向轉檔」是三個不同操作。 |

這也適用 API 多端錯峰更新、新舊 worker 共存、開多分頁更新網頁、本機舊匯出重新匯入。重要破壞性變更可採 expansion → migration/backfill → switch → 退役舊欄位的分階段部署，依實際需要提供版本／功能 negotiation；純本機產品也可先阻止舊版寫入，無需為未知歷史創造無限相容層。

**未知欄位策略需明確：** 嚴格的命令輸入或正式權威資料可拒絕不合法欄位；可攜內容、未來已知的可擴充欄位可由明確 namespace，例如 extensions，保存原始非執行資料。是否允許舊版編輯這部分應由契約決定。允許未知欄位不表示可執行未知內容、任意繞過驗證或將其套入正式交易。若新版真正改變舊欄位含義，舊版即使能驗證個別欄位，也可能不宜再寫入，優先可理解的拒絕／唯讀復原策略。

## 二、三種資料格式的不同演進契約

| 格式 | 演進特性 | 常見誤解 |
|---|---|---|
| JSON＋JSON Schema | 明確的型別、必填、驗證、額外屬性與組合規則，資料人可讀。 JSON Schema 的 default 在標準語義是 annotation，不自動補值；額外屬性預設可存在。 | 新增帶 default 的 required 欄位仍會拒絕舊資料；舊版重建已知白名單欄位可默默丟失新資料；通過驗證不代表語義一致。 |
| Protocol Buffers binary | 編碼依 field number，刪除欄位號後應 reserved；binary unknown fields 可保存並再次序列化。Optional explicit presence 可區分未設定與設預設值。 | 改 tag 可破壞二進位資料；換成 ProtoJSON 的解析／保存政策不同，未知欄位不保留；同 wire type 能解析不等於不截斷或不改意義。 |
| Apache Avro | 解析用 writer schema 和 reader schema，依規範解決型別、欄位身份／aliases、預設及 union；舊資料缺欄位可用 reader 預設。 | 新版 token 預設不是任意舊資料重寫；讀取時可跳過 writer 額外欄位，舊版轉錄時能否還原這些額外資料需另設契約；有 reader schema 也不會自動知道業務含義改變。 |

可靠格式選型取決於共享資料模型、傳輸／大小、跨端版本、可攜性、可驗證作者存檔及未來維護成本。若主要是少量人可讀的創作內容／JSON 存檔，無需只因二進位編碼允許演進便全部改成另一種協定；如果資料需跨多服務長期演進，明確 schema registry、field ID 與同版本保證更具價值。所有機制都不代替業務不變條件及精度處理。

### 原碼確認（2027-01-02）

- **Ajv 8.21.0** master [36dd6e8](https://github.com/ajv-validator/ajv/tree/36dd6e8fe63b7bd18ef7d1e72df86fa1015d93e2)、[MIT](https://github.com/ajv-validator/ajv/blob/36dd6e8fe63b7bd18ef7d1e72df86fa1015d93e2/LICENSE)：[defaults.ts](https://github.com/ajv-validator/ajv/blob/36dd6e8fe63b7bd18ef7d1e72df86fa1015d93e2/lib/compile/validate/defaults.ts#L17-L31)依設定生成對缺失或指定 empty 值的賦值；[additionalProperties.ts](https://github.com/ajv-validator/ajv/blob/36dd6e8fe63b7bd18ef7d1e72df86fa1015d93e2/lib/vocabularies/applicator/additionalProperties.ts#L68-L95)選擇報驗證錯誤，或在 removeAdditional 模式刪除欄位。此等資料變更是函式庫選項，不是 JSON Schema 規範的自動 migration。改用這類選項時，驗證原資料、處理後資料及不可逆差異，不能在驗證成功後不知不覺丟資料寫回。
- **Protobuf** main [3b3faab](https://github.com/protocolbuffers/protobuf/tree/3b3faab42b47c83cd1861dc13e143aa70ff34566)（version.json 為 39-dev，Python 8.39-dev；查閱開發主線非建議採用版本）、[BSD-3-Clause 型授權](https://github.com/protocolbuffers/protobuf/blob/3b3faab42b47c83cd1861dc13e143aa70ff34566/LICENSE)：C++ [unknown_field_set.h](https://github.com/protocolbuffers/protobuf/blob/3b3faab42b47c83cd1861dc13e143aa70ff34566/src/google/protobuf/unknown_field_set.h#L129-L141)描述解碼遇不認得欄位而保存之結構；Python [json_format.py](https://github.com/protocolbuffers/protobuf/blob/3b3faab42b47c83cd1861dc13e143aa70ff34566/python/google/protobuf/json_format.py#L687-L718)沒有對應欄位的 ProtoJSON 輸入，在 ignore_unknown_fields 模式跳過，否則拋解析錯誤。避免將 binary unknown preservation 假定為所有文字轉檔都成立。一般 binary 序列化亦[不是跨版本 canonical 格式](https://protobuf.dev/programming-guides/serialization-not-canonical/)，不能隨意 hash encoded bytes 代替語義相等或跨版本資料指紋。
- **Apache Avro** main [77ec2c4](https://github.com/apache/avro/tree/77ec2c4e7fbc503bc489e692c639f568618f26a2)（pom 1.13.0-SNAPSHOT）、[Apache-2.0](https://github.com/apache/avro/blob/77ec2c4e7fbc503bc489e692c639f568618f26a2/LICENSE.txt)：Java [Resolver.java](https://github.com/apache/avro/blob/77ec2c4e7fbc503bc489e692c639f568618f26a2/lang/java/avro/src/main/java/org/apache/avro/Resolver.java#L523-L545)根據 writer fields 對 reader 遞迴處理，reader 未使用的 writer 欄位生成 Skip；reader 的額外欄位需具 default 才能生成資料，否則回缺必填欄位的 error。由 writer/reader 明確 schema 做合理解析，仍不等於完整未知欄位 roundtrip 保證。
- 三個專案只查原始碼與官方規格，未安裝、執行或比較實際跨語言效能；其文件與版本差異需正式採用前重新核對。

## 三、破壞性資料變更／修正的工作流

自行整合的實作與驗收方式：

1. **固定資料版本與備份責任。** 匯出檔含 schemaVersion、必要的作者／資料身份及依賴版本；在隔離區解碼驗證來源型別與舊規則，不直接替換原資料。未知 future schema 不可默認舊格式。權威存檔若跨頁或程序使用，writer 在寫入 transaction 內再檢查 schemaVersion 或 epoch，不能只先讀。
2. **把來源語義的糾正與格式轉換區分。** 若法定數值由小數變整數單位，要證明等值，而不是未經裁決的四捨五入、轉成零、猜測時區或捨去不存在對應的新效果。資料原本不合法但格式符合、舊 bug 記錄難重建時，需要專門修復規則、備份與例外；無法可靠推定時保留原資料、標以待修／拒絕匯入。實驗將無法精確轉換的值當作待處理，不自行改變正式數字。
3. **小型 migration 先轉新資料，再一起提交版號與內容。** 可將舊版讀入新物件並驗證原有 identity、整體數值、已完成成果、缺省與顯式零值、未知延伸欄位；狀態、schema header 及必要收據在同一可原子化的持久化單位內提交。大量資料需可恢復的分階段 migration/批次水位與不相容寫入 guard，不能假定每個 storage 支援任意跨檔案的一筆 transaction。
4. **原始備份必須讀回成功。** 可逆變更或從備份恢復，並非同一策略；若降級點捨棄了新資料，要清楚顯示實際影響，不拿「備份存在」當作合法不丟任何新成果的證據。實際損毀、變更一半中斷、過期 writer、重複升級、未來不支援版本都需驗證。資料備份與共享同步的責任分離，詳[可靠存檔](atomic-command-persistence.md)。
5. **相容性測試應涉及 read/write roundtrip，而非只有 validate。** 建代表歷史資料、含新欄位往返、缺欄位 vs false／0／空字串／null、長 ID、小數極值、枚舉未知項、舊關聯及非法輸入；必要時用[狀態模型／生成測試](../ai-engineering/model-based-regression.md)探查多步 migration、復原與重試。從固定歷史 schema 和合法樣本執行，而非在新版產生舊版格式後聲稱證明全部真實舊存檔。

## 四、本庫實證：實際 JSON Schema 驗證＋SQLite migration

[實驗與重現](../../experiments/schema-migration-safety/README.md)採目前可用 Python jsonschema 4.26.0（MIT）及真 SQLite 3.55.0。使用合成文件及虛構非負小數，無正式產品存檔、未安裝新依賴。

- 新 schema 新增 optional 欄位時接受舊資料；若改為 required，即使有 default annotation 仍不接受，也未改寫舊值。舊 open schema 接受新欄位，closed schema 拒絕。舊 writer 白名單重建可丟失新欄位且仍通過新版 optional 驗證，證明「可讀」與「不遺失地回寫」不等同。
- 3筆資料由十進位字串轉精確整數小單位 1230、310、9007199254740991，保留顯式音量0，原先缺值才補70，100保留；未知 extension 內容完全相同。兩個無法精確轉換案例（低於小單位精度和超過定義安全整數上限）均拒絕、不部分轉換。這些數字僅是合成契約。
- 兩種故障切點（首筆已寫、schema header 已變）在 commit 前拋錯，真資料庫 rollback 保留原始列與版號，再合法 migration 成功且重跑 no-op。過期 v1 writer 在同 transaction 中拒絕新版，未知未來 v3 schema 不嘗試猜測。SQLite backup API 讀回舊備份、恢復舊資料與版本都相同，備份未被 migration 改寫。
- 負向反例：將 user_version 先提交改成2、資料仍是1；header 正確但正式驗證拒絕。這證明只看 schema header 或單一 migration 成功訊息不夠。

此為**實際 JSON Schema validator、SQLite 交易及備份 API + 合成來源資料**；注入例外不是實際殺程序、斷電、磁碟毀損或跨裝置測試，沒有驗證 Protobuf／Avro／Ajv 運行、研究中的大型 schema 自動相容性或真實歷史進度。所有語義升級需另立正式契約，不能直接用試作把使用者資料改成預設值。

## 主要來源（2027-01-02）

- JSON Schema 官方[annotations](https://json-schema.org/understanding-json-schema/reference/annotations)及[object](https://json-schema.org/understanding-json-schema/reference/object)，2020-12 validator 用於隔離實驗；Ajv [資料變更選項](https://ajv.js.org/guide/modifying-data.html)與固定原碼。
- Protobuf 官方[proto3 更新語言指南](https://protobuf.dev/programming-guides/proto3/)、[ProtoJSON](https://protobuf.dev/programming-guides/json/)、[Field Presence](https://protobuf.dev/programming-guides/field_presence/)、[非 canonical 序列化](https://protobuf.dev/programming-guides/serialization-not-canonical/)，以及上述固定原碼。
- Apache Avro 官方[規格](https://avro.apache.org/docs/1.12.0/specification/)，schema resolution 及上述固定原碼（Apache-2.0）。
- SQLite 官方[Online Backup API](https://www.sqlite.org/backup.html)及[Atomic Commit](https://www.sqlite.org/atomiccommit.html)；Python 現有 jsonschema 4.26.0 實際執行（[專案](https://github.com/python-jsonschema/jsonschema)），本實驗使用 Draft202012Validator，未修改其內部行為。原碼／規格確認及本庫實驗均非正式產品採納。
