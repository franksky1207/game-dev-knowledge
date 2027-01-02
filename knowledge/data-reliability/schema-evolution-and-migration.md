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

## 解析與來源身分

### 文字解析的契約先於schema：重複鍵、隱式型別與不合法數字

設定檔、作者資料、研究結果及文件front matter的可讀格式仍可能在進入業務模型前失去資訊。[RFC8259 JSON](https://www.rfc-editor.org/rfc/rfc8259)指出物件名稱應唯一，重複名的接收行為並未可靠一致；[YAML 1.2.2](https://yaml.org/spec/1.2.2/)要求mapping鍵唯一，但[1.1→1.2變更](https://yaml.org/spec/1.2.2/ext/changes/)也改變yes/on等布林及octal表示。與型別化交換同理，能解析或通過JSON Schema不代表原始文字所表示的資料已無歧義。若解析器先覆寫重複鍵，後續schema已看不到消失的鍵和值。

本機PyYAML6.0.3實讀 yaml/constructor.py 的BaseConstructor.construct_mapping逐一建鍵後直接map賦值，SafeConstructor.construct_mapping先flatten_mapping再呼叫父方法；safe_load的安全構造器目的並不是保證作者的欄位唯一或YAML1.2核心型別。[Python3.12 json](https://docs.python.org/3.12/library/json.html)提供object_pairs_hook、parse_constant、parse_float等介面，預設允許部分非標準非有限數值；必須視需求採適當嚴格profile。設定只攔NaN/Infinity字面extension仍可能在大指數轉float時產生inf，精確貨幣/ID等另需明確表示及範圍檢查，不能依賴float。

[隔離驗證](../../experiments/structured-parser-contract/README.md)：Python3.12.16、PyYAML6.0.3、jsonschema4.26.0及tomllib實跑。合成JSON/YAML cap=1000後再一個cap=10都保留10且通過schema；同名JSON經Unicode escape亦如此。PyYAML的yes→bool、00123→octal剖析為83、日期→date；yes及true亦可碰撞為同布林鍵。正確引用的文字三值配型別schema可保留原意。Python JSON預設可讀NaN及1e9999變inf，明確非有限限制需兩個邊界。原型提前檢查唯一字串鍵、拒絕此profile未允許的YAML merge與非有限JSON，9案全拒絕，正常正例通過；tomllib重複鍵亦拒絕。第二次結果一致。原型仍使用PyYAML scalar resolver，非通用YAML1.2、安全輸入或任意精度實作。

工程契約應由讀取格式版本/loader詳細設定、內部權威型別及商業schema共同組成。若正式資料採有限子集，明文規範唯一字串鍵、重複判定位置（包含逸出解碼後的鍵）、是否允許merge／引用／隱式型別、非有限及精度界限；對維護者提供有意義的來源檔案/欄位錯誤，不默默決定取第一或最後。原本可合法使用某格式的資料不能因小子集拒絕就自動刪掉特性，應先依有權裁決的schema版本進行遷移。對可能不信任的資料還須採[有界輸入](../security-privacy/bounded-import-and-data-minimization.md)等資源與安全措施；本輪不執行任何第三方程式或安全攻擊。
### 建立永久實體ID時，不與內容版本、來源鍵及排序混用

資料編輯、角色裝備、作者工具、知識庫段落、跨設備匯入及重播常需要多種識別資訊：永久實體ID、外部來源／其既有主鍵、變更版本、事件命令ID、內容digest。來源內容、名稱、路徑、顯示順序及資產編碼都可變，不應因此新建同一實體ID；反過來內容相同的兩個獨立實體也不應自動被合併。內容定址適合不可變blob及版本證據；持久實體ID及來源映射適合可變資料及匯入去重。跨來源的身份匹配無法由兩個UUID相等／不等單獨決定，應由正式來源主鍵與具權限的合併流程判斷。

[RFC9562 UUID](https://www.rfc-editor.org/rfc/rfc9562.html)區分隨機UUIDv4、命名空間加名字的v5、具有毫秒時間前綴的v7；各有可用條件與安全／時間責任。以確定性命名ID匯入既有資料時，採固定業務namespace及真正不可變、來源原生的主鍵；對多欄複合鍵明定可逆或無歧義的編碼，保留原始命名契約版本，修改其編碼或namespace不是小重構，而是身份遷移。隨機ID可用於新創建的無先存主鍵實體，不表示碰撞無可能，最終儲存仍需唯一性及原子分配。UUIDv5使用SHA1與版位元，不是密碼驗證或內容信任憑證；可穩定推算的名稱ID可能有識別及關聯風險，不適合作秘密。v7前綴可改善特定排序／索引策略，但同毫秒生成、跨節點、來源時間校正等有實作限制，不能代替正式事件序列、發生／提交時間或跨裝置因果關係，亦會披露時間信息。此段不主張UUID本身具有授權或匿名化作用。

[Python3.12 uuid](https://docs.python.org/3.12/library/uuid.html)及本機stdlib uuid5實碼以namespace bytes與UTF-8 name做SHA1，再設version bit。[合成實證](../../experiments/identity-name-contract/README.md)：兩複合鍵("a:b","c")／("a","b:c")以冒號串接生成相同v5；改用明確限定為字串序列的序列化則不同。相同不變來源key在內容改版後ID不變、內容SHA變；拿標題做v5名字則改標題即改ID。Unicode「é」及分解表示原字串ID不同；僅在明確NFC身份政策下才被視為相同。三個依RFC位元配置自建、並非真v7生成器的合成ID，事件順序1/2/3按UUID排序卻3/2/1（同毫秒及模擬回撥），用來反駁「有時間前綴等於正式事件排序」。第二次輸出一致，未執行真v7生成或測碰撞、分散式實作及資料庫效能。與[文字身分正規化](../security-privacy/text-identity-normalization.md)、[有序事件投影](ordered-projection-replay.md)及[可追溯內容](../ai-engineering/artifact-provenance.md)互補。

實讀CPython v3.14.0固定 [ebf955d / Lib/uuid.py L832–905](https://github.com/python/cpython/blob/ebf955df7a89ed0c7968f79faec1de49f61ed7cb/Lib/uuid.py#L832-L905)（PSF license，2027-01-03）：該版uuid7以程序內last_timestamp及42-bit counter管理同毫秒遞增，偵測回撥會把嵌入時間推進至上一時間加一，counter溢位也推進時間，並另保留安全亂數尾。這提供指定實作的單調策略與時間欄位可能不同於直接牆時計讀值的具體例證；不能據此宣稱不同程序／節點共用counter、真實發生時間或全域事件順序。環境僅Python3.12，沒有執行此新版實作。

## 版本化資料集與固定輸出

### 多檔資料集：實體 schema 相容不等於資料語意一致

跨年度研究、長期事件表或資料庫匯出至欄式檔案時，常見的危險不是檔案無法開啟，而是不同生產版本被無聲地讀入同一個看似合法的表。Apache Parquet 的[邏輯型別](https://parquet.apache.org/docs/file-format/types/logicaltypes/)可描述 decimal 精度/小數位及 timestamp 等物理數值的解釋，但自訂業務單位（元／分、秒／毫秒）、觀測定義、事件類型、資料來源版本、欄位語意演進仍需額外契約。具相同整數型別或相同欄名的欄位不保證可相加。

本機 pyarrow 25.0.1（Apache-2.0，2027-01-03實讀 `pyarrow/dataset.py` 的 `_filesystem_dataset` 交由 FileSystemDatasetFactory.finish(schema)，以及 `unify_schemas` 內建API契約）之統一 schema 採欄名合併、預設拒絕不相容型別、繼承第一個同名欄之 metadata；[Arrow dataset 官方文件](https://arrow.apache.org/docs/16.1/python/dataset.html)亦說明預設依首檔推斷，指定schema可避免推斷。Apache Iceberg [規格](https://iceberg.apache.org/spec/)另使用持久欄位ID支援演進，並規範存入Parquet field ID；這是表管理契約，不是裸Parquet／任意Arrow dataset讀取自動遵循Iceberg規則的保證。

[隔離實證](../../experiments/columnar-schema-lineage/README.md)：pyarrow25.0.1 實際寫讀三個合成Parquet、4筆資料。舊版檔案排第一時新版 note 欄消失；反轉順序出現 note。指定完整schema雖不漏欄，但「來源無欄」與「來源有欄、值為null」均投影成null。普通 schema.equals 不比metadata；統一同名int64金額欄時先遇到的單位標註獲保留，反轉輸入則反轉單位，仍成功讀取，混合原始值不當加總503（明確換算為分才可能是800）。本實驗按每檔來源版本嚴格核對 schema+metadata，拒絕冒用同版本的異單位欄，保留來源欄位不存在／觀測null／實際值狀態；safe cast 確實拒絕整數溢位與decimal精度損失，但單位相容性仍需領域契約判斷。兩次結果位元一致，未使用Iceberg、正式資料或大規模資料集。

因此：先取各檔固定版本及 schema 證據，再以明確的規則轉為目標表，而非以首檔、最新檔或寬鬆型別聯集代替正式遷移。欄位重新命名要使用穩定ID或已裁決對照，不能靠相似欄名猜測；同名欄語意改變應重新定義版本。保存必要原始欄存在性及不同缺值原因，避免一次投影後無法回復。只比較業務所需 metadata（不把無意義生成器差異當領域衝突）；未列已知生產版本、未知單位、無法無損轉換需阻擋或另製候選，不能默默丟欄/補0。正式發布前核對觀測成員與[分母口徑](../data-visualization/simultaneous-comparison.md)，而非只驗證資料能讀取或 schema 結構相同。
### 確定順序和一致快照：查詢／排名／分頁／匯出需要兩個契約

排序本身不保證可重現資料集。關聯查詢未指定ORDER BY，不保證物理順序；只按非唯一分數排序也不保證同分者的順序。[SQLite SELECT 官方說明](https://sqlite.org/lang_select.html)、[PostgreSQL 15 LIMIT/OFFSET](https://www.postgresql.org/docs/15/queries-limit.html)均區分此事。需要唯一輸出（分頁、精確讀回、截取N項、重現報告）時，以既定業務排序鍵＋穩定ID保證全序，明定空值與字串collation、必要單位/精度。若領域規則允許同名次、同門檻同時入選，不能拿內部ID暗中改變勝負；區分穩定顯示順序與正式排名/等值政策。

即使順序確定，資料在不同頁面讀取間改變也會造成不同版本混用。OFFSET依賴目前前面筆數，插入／刪除會移動頁界；keyset按最後一項完整排序鍵續讀，適合可變清單及減少大offset，但仍不是快照。後續插入或已看項目排序鍵變更可能改變成員或再次出現。要匯出、進行跨頁查詢比對或固定結果候選時，應先鎖定資料版本/查詢參數、快照或已核對ID集合及必要版本。互動即時清單若允許更新則清楚提供更新/重新整理行為，不默認同一批結果始終固定。跨請求不適合長期保留資料庫讀交易時，可依產品情境使用有限壽命快照、版本化資料集、固定查詢結果或原子生成的輸出；不能聲稱keyset游標隱含一致資料版本。

[本庫實測](../../experiments/snapshot-pagination/README.md)SQLite3.55.0真WAL兩連線、5筆合成資料：`reverse_unordered_selects`驗出無排序可逆轉；兩種合法強制索引對同分第一名b/a可能不同，增加ID排序後恆為a。初頁a,b後另一連線插入x在前及y在中，同一讀快照第二頁c,d不變；即時OFFSET第二頁b,c重覆b；即時keyset第二頁c,y雖不重覆b，卻混進新成員；之後已看過的a改分從前面移到游標後又能讀到a。兩次輸出一致；非PostgreSQL、任意規劃器、自動化權限或效能保證。[SQLite reverse_unordered_selects](https://www.sqlite.org/pragma.html#pragma_reverse_unordered_selects)亦明示此檢查非所有查詢都能反轉。此類定點測試應核對全成員ID、順序及版本，與[分母血緣](../data-visualization/simultaneous-comparison.md)和[交易權威](atomic-command-persistence.md)互補。

快照亦有維護成本。[SQLite WAL官方說明](https://www.sqlite.org/wal.html)指出讀者持有舊end mark會限制checkpoint。相同實驗新增第二個暫存庫：清空WAL後持有讀快照1筆，另一連線提交16次追加；PASSIVE checkpoint回(0,16,0)，65,952 bytes WAL未能回收，快照1筆而即時17筆。結束讀交易後TRUNCATE checkpoint成功、WAL0 bytes。0 busy不表示所有frames已checkpoint；需看進度、實際儲存與讀交易生命週期。長輸出若可在合理時限內固定版本並物化，再釋放來源快照以供低速下載、互動或重試，通常比長期持有活讀交易更符合資源責任。此是局部合成證據，不等於所有裝置或資料庫的容量保證。

## 綜合決策：遷移、編輯、交換輸出與恢復

先問目標是「同一權威的結構演進」「使用者校正既有資料」「外部工具閱讀/執行」「在另一裝置恢復原作者工作」哪一類。不要把這四種工作混成一個序列化/解序列化函式：

| 目的 | 優先保持 | 成功證據與失敗處理 |
|---|---|---|
| 正式資料/文件遷移 | 穩定資料/主題ID、原義、數值精度、必要版本/收據、依賴及作者裁決 | 固定舊權威讀回與新格式語義核對、受影響引用或業務不變條件、writer世代與原子遷移；不清楚則保留原資料而非猜預設。 |
| 人工或AI修訂/清理 | 舊值與當前合法目標的實際依賴、操作意圖、可重現規則與必要審查來源 | 預覽選定範圍/值，提交前再次核對穩定ID、預期欄位及相關版本，不同來源衝突則比較或拒絕，不重放過期票據。 |
| 外部閱讀/報表/操作 | 該用途真正需要的型別、日期單位、精確原值或明確顯示投影 | 真正輸出檔讀回與必要來源比對，公式作者意圖及當前計算結果分開；必要時明確靜態資料版/可運算公式版；不附私人歷史或不支援內容而假裝無損。 |
| 備份/恢復 | 可重建必要資料與當時一致快照、外部失效域中的檔案 | 實際從空儲存區恢復、來源/目前版本比較、覆蓋需明確選擇、舊writer與已處理事件不能復活。缺備份不能保證復原。 |

內容hash是其中一種版本證據，但必須先確定**在哪一層、以何種型別正規化**。同樣JSON資料的原始bytes、語意物件、可交換的canonical bytes有不同承諾。[RFC8785 JCS](https://www.rfc-editor.org/rfc/rfc8785.html)（2027-01-03查閱）在I-JSON基礎上規範可簽署的序列化／屬性排序，數值仍受IEEE754 double範圍精度限制，Unicode canonicalization也不是對字串自動NFC；[RFC7493 I-JSON](https://www.rfc-editor.org/rfc/rfc7493.html)建議超出可互通精度以字串代表。測Node既有環境（原創一行定點比對）：JSON.parse讀9007199254740992及9007199254740993後兩者均為9007199254740992，JSON.stringify和SHA相同；把兩數以字串保留則不同。物件換key順序，原JSON.stringify hash可不同；'e'+combining acute與既成é也有不同bytes。可重現：對兩個上述JSON字串parse後比較序列化；對{ x:1,y:2 }與{ y:2,x:1 }直接stringify比對。不是執行JCS工具或密碼協定，不自行以sort_keys宣稱標準合規；只能說明hash鏈前若已丟型別精度，hash無法救回原資料。此外，字串保留精確數值也不代表能直接拿來運算，計算時要明定單位及精度，不以輸出文本推定量綱。

最小成本驗收以一組合法往返＋一組容易誤判的實際反例為起點，按風險擴大；每種前述目的的獨立不變條件均有責任，不為形式一致要求每次所有資料執行完整測試。可重用的證據路徑集中於[知識文件結構比較及試算表型別](../document-publishing/structured-document-conversion.md)、[來源定位與權威追溯](../ai-engineering/artifact-provenance.md)、[選擇性校正和三方比較](../ui-ux/action-discovery-and-reversibility.md)、[部分修訂及原子命令](atomic-command-persistence.md)及[空儲存恢復](web-origin-recovery.md)。需要來歷、缺失原因、正確性或復原的不同情境，按問題讀相關節點，不把每次知識提煉全部抄入同一份規格。

## 主要來源（2027-01-02）

- JSON Schema 官方[annotations](https://json-schema.org/understanding-json-schema/reference/annotations)及[object](https://json-schema.org/understanding-json-schema/reference/object)，2020-12 validator 用於隔離實驗；Ajv [資料變更選項](https://ajv.js.org/guide/modifying-data.html)與固定原碼。
- Protobuf 官方[proto3 更新語言指南](https://protobuf.dev/programming-guides/proto3/)、[ProtoJSON](https://protobuf.dev/programming-guides/json/)、[Field Presence](https://protobuf.dev/programming-guides/field_presence/)、[非 canonical 序列化](https://protobuf.dev/programming-guides/serialization-not-canonical/)，以及上述固定原碼。
- Apache Avro 官方[規格](https://avro.apache.org/docs/1.12.0/specification/)，schema resolution 及上述固定原碼（Apache-2.0）。
- SQLite 官方[Online Backup API](https://www.sqlite.org/backup.html)及[Atomic Commit](https://www.sqlite.org/atomiccommit.html)；Python 現有 jsonschema 4.26.0 實際執行（[專案](https://github.com/python-jsonschema/jsonschema)），本實驗使用 Draft202012Validator，未修改其內部行為。原碼／規格確認及本庫實驗均非正式產品採納。

追溯性有效區間與當時已知資料的雙時間修正見[雙時間更正](temporal-corrections.md)。
