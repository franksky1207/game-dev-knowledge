# 安全的資料匯入、用途最小化與輸出語義

適用於教育／研究工具、創作編輯器、網站／App、離線遊戲、AI工作流與跨產品匯出。安全與隱私不是最後為 UI 加一個勾選框：應先設計資料如何進入、能取得哪些權限、在哪裡處理、哪些資料可送出以及實際被另一個軟體如何解讀。此為技術研究，非法律合規認證。

## 一、資料來源不是執行指令：先在隔離區取得並驗證

檔案選取、上傳、連結、Zip 解壓、JSON 匯入、資料库還原及 AI 文件理解都跨越信任邊界。即使選的是使用者自己的檔，也不能假定格式、來源及內容無誤。

1. **範圍與最大成本**：若只需一份資料或指定工作表，就不讀其他路徑或所有歷史。限制原始輸入體積、數量、深度、實際解析／解壓後的單檔與總量、重複名稱及處理時間；先阻擋超額輸入，而不是全部緩衝後才判斷。解析器也有自身限制；小型測試用上限不足以代替正式系統的攻擊面分析。
2. **先訂檔案契約，避免通用任意解壓。** 若自有資料格式只需要 manifest 和 JSON，優先要求 exact allowlist、嚴格項數和正規化身份，直接在隔離區讀取資料而非用不可信的 archive entry name 決定寫入路徑。一般多檔匯入器必須再檢查絕對／相對路徑、符號連結、重名及同名正規化、落在允許根路徑內、既有檔案及寫入競爭；不要把任意名稱清洗後覆蓋別的檔案當成功。
3. **類型不等於安全。** 副檔名、MIME、識別 bytes、內容 schema、業務合法性和權限是不同檢查。HTML、試算表、PDF、圖片／媒體處理器等可能有外部連結、主動內容或解析行為；不自行執行、不在正式 web origin 呈現不受信任文件，不因內容有文件指令就授權 agent 做新動作。必要時改用安全可讀的靜態呈現、限制網路、權限隔離。
4. **結構和業務確認**：重名 JSON key、意外型別、缺欄位、未知版本、跨物件 ID、重複內容與範圍等應依資料契約明確處理；禁止把未獲授權的任意欄位直接映射到資料庫權威屬性。可保留有明確契約的未知延伸資料，但不因其存在而啟用功能。完成來源驗證、大小／hash 一致性和[版本遷移](../data-reliability/schema-evolution-and-migration.md)後，才依[權威交易契約](../data-reliability/atomic-command-persistence.md)導入正式環境。
5. **可逆的暫存與錯誤回饋**：先把完整資料放在隔離 staging，指出可讀或有問題的資料位置，已知危險格式安全拒絕。新匯入未完整成功時不覆蓋正式原始資料；使用者應理解哪些資料變成真正成果。對外回覆必要原因、實際狀態而非暴露敏感堆疊與內容；詳細診斷保存在受控範圍。失敗不需要為除錯而回傳所有輸入。

OWASP File Upload、Input Validation、Authorization 官方指南以多層控制而非單靠 MIME 或 extension；壓縮資料需考慮解碼後容量，伺服器須每次檢查授權。若必須使用通用 parser 或媒體工具，還需安全版本、安全環境、資源和權限隔離、最小輸入、正確輸出類型。僅使用許可來源不保證內容安全。

### 實際原始碼案例：CPython ZIP 匯入語義

2027-01-02 查閱 Python 3.12.16 已有環境，標準函式庫 [zipfile 3.12.16 原碼](https://github.com/python/cpython/blob/v3.12.16/Lib/zipfile/__init__.py)（[PSF 授權文件](https://github.com/python/cpython/blob/v3.12.16/LICENSE)）。實際 _extract_member 內會處理根路徑、磁碟機、相對部件及 Windows 名稱；之後仍需要建立目錄及開檔寫入。應用不能把庫的名稱處理當作自己已判斷合法目標、覆寫政策、資源預算及業務授權。ZipExtFile.read(n) 有讀取長度介面，而不提供長度時會讀到 EOF。Python [zipfile 3.12 文件](https://docs.python.org/3.12/library/zipfile.html)也特別提醒 zipfile.Path 不代替 caller 做 archive name 安全檢查。此輪 fixture 單純使用 ZipInfo 對應的 read，以 exact allowlist 在記憶體中讀取且不執行檔案解壓寫出，沒有測試 OS 符號連結競爭、所有惡意壓縮資料或 media parser。

## 二、資料及權限最小化：目的限定與閱覽者分離

W3C [Privacy Principles 2025 Statement](https://www.w3.org/TR/2025/STMT-privacy-principles-20250515/)把資料最小化、敏感資料、目的限定、透明度、理解及撤回等分成有關聯的原則；隱私不是所有情況「禁止資料存在」，而是資料只流向真正必要、已獲授權且理解目的的處理。使用者有意使用本機資料不等於授權它轉送別的 AI/model/provider、站點或外部專案；可在本地完成的摘要、格式轉換和查詢，優先確認是否必要傳輸。其他授權、資料保護及法規仍需依實際情境獨立核對。

實用的用途契約應為**讀權限、處理用途及資料投影**三層：

| 需求 | 合理的資料投影 | 不能自行外送的資料 |
|---|---|---|
| 顯示某人合法可閱覽的詳情 | 該指定範圍、該目的下必要欄位 | 同頁隱藏欄、其他人資料、內部密鑰、非目的相關原文。 |
| 整體分析、效能、使用統計 | 必要的合成／去識別資料或精簡指標，本機聚合 | 不必要的完整紀錄、持久識別符、原文、座標、憑證和可重新連結到個人的資料。 |
| 備份與移轉 | 清楚界定完整備份或選定資料匯出，保留應用依賴及可恢復能力 | 不因可匯出而自動加上其他產品的帳密、另一使用者資料或 debug traces。 |
| 診斷與驗收證據 | 受控識別、版本、結果碼、必要步驟、重要反例及重現條件 | 不必要的所有 HTTP request bodies、headers、URL 參數、存檔內容、原始截圖中私密資訊。 |

使用投影欄位 allowlist，而非先拿完整物件、只刪掉現階段知道的敏感名稱。未知新欄位新增時，黑名單可能不認得它。這是**目的專用傳送格式**，不能取代使用者／資源／動作的授權判斷；應用不得允許任意呼叫者只指定一個 scope 字串便取得資料。可查詢的身份、目的和授權須由可信執行端確認，並檢查每次實際資料及輸出，UI 隱藏或模型提示不等同授權保護。

去除姓名、雜湊 ID、聚合指標、偽匿名並不等同不可識別；小組數據、聯集其他資料、反覆查詢、罕見欄位值可能還原個人特徵。必要考量粒度、重複查詢及真實風險；本庫不把簡單去欄位測試稱作匿名化／差分隱私。保留使用者獲准資料，兼顧實際資料價值與留存期限，不以「安全」為由銷毀有效備份或故障證據，也不無限保存每份原始輸出。詳 OWASP [Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)對 tokens、私人資料等應避免直接進入日誌及存取、留存控制的指引。

## 三、輸出到另一個產品時，字串可能有不同語義

資料匯出後，CSV、XLSX、HTML、Markdown、JSON、SQL、命令列或 AI prompts 各有不同 consumer。欄位值為純文字，不能被下一階段誤當公式、程式碼、路徑、權威 instruction 或可執行 HTML。先區分資料欄位與作者有意提供的公式；不要把真實計算欄全部禁用，而是隔離並管控不同語義。

**實碼與隔離驗證：** 已有 openpyxl 3.1.5（MIT）中 Cell._bind_value 會在自動綁定字串時將以等號起頭的某些值推斷為 formula；[公開原碼文檔](https://openpyxl.readthedocs.io/en/stable/_modules/openpyxl/cell/cell.html)當時標示 3.1.3，查閱之行為另由本機 3.1.5 精確確認。原創實驗使用無害算式字面值，普通寫入與顯式字串型別各保存一格，重新讀入及看實際 worksheet XML：普通寫入是公式 f、顯式 text 仍完整保存內容；只有普通格存在 formula node。未開啟任何 Office 程式、未執行公式，不能推出 Excel 所有版本、文字重新編輯／轉 CSV 後也安全。

OWASP [CSV Injection](https://owasp.org/www-community/attacks/CSV_Injection)指出一般 CSV quoting/escaping 在試算表重新保存或開啟時不一定仍有預期保護。若目標是試算表使用者、來源是自由文字，可優先用顯式 cell 型別的格式，對正式輸出真實讀回 XML / cell metadata，並在實際使用工具檢查字面與作者原有公式。若需要原始 CSV 資料交換，須說明文字和公式責任、必要保護及跨工具限制；不要用「全都加引號」宣稱解決所有公式風險。原始文字與安全呈現可以分層，避免為顯示安全而意味不明地永久改變資料。

## 四、本庫合成資料與實際解析／序列化驗收

[可重現實驗](../../experiments/bounded-import-and-minimal-export/README.md)。全程 Python 標準函式庫、已存在 openpyxl 3.1.5；未讀取真實使用者資料、未安裝套件，不對外傳送。三個方向：

| 測項 | 結果 | 限制 |
|---|---|---|
| 自有 package 匯入 | 合法二檔 manifest+JSON、2筆資料成功 staging；13個反例遭拒，包括錯 hash、額外／重複檔、單檔／總量、非一般檔案、壞格式、重名 JSON key、未知或錯型別／範圍及重複 identity。 | 只讀記憶體、無正式寫入及 OS 解壓；hash 只驗一致性非身份真實性；小型輸入非大型壓縮耗損或模糊測試。 |
| 用途最小化 | 僅刪直接 label 的黑名單仍遺留6個合成敏感 sentinel；精確分 stats、selected-transfer、log 投影後均為0，未知 scope 拒絕。 | 呼叫者授權是另一層，本例只測投影；選定移轉故意保留合成 ID，非匿名資料。沒有宣稱數字聚合本身無隱私風險。 |
| 試算表字面語義 | 同字面值普通 auto-type 寫入為 f、顯式 text 寫入 s，讀回正確；序列化只有普通格存在公式。 | 實際函式庫與 XML 讀回，未執行公式／宏，未測真實 Excel、LibreOffice、跨格式另存。 |

正式導入需依實際資料權限、真實 parser、帶資產的格式、裝置／部署隔離、資料留存、業務目的與使用情境驗證。對一般產品推薦用明確最小契約取代過度複雜的萬用 sanitizer；對複雜格式要在專門環境、更新可信解析器及限制權限處理，而非承諾任意檔案安全。

## 主要來源（2027-01-02）

- OWASP [File Upload](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)、[Input Validation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)、[Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)、[Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)、[CSV Injection](https://owasp.org/www-community/attacks/CSV_Injection)：官方防禦性建議及限制，未直接執行外部程式。
- W3C Privacy Principles, 2025-05-15 Statement，[固定版本與授權說明](https://www.w3.org/TR/2025/STMT-privacy-principles-20250515/)；通用隱私原則，不是某地法規的實作清單。
- CPython 3.12.16 PSF、openpyxl 3.1.5 MIT：已存在工具的實際原碼／執行及公開文檔交叉確認；本庫只保留自己的程式、合成資料和結果。

### 可重現證據的公開邊界：聚合表亦可能揭露來源個體

來源資料、階段成員指紋及排除明細可提高研究可重現性，但不代表應公開。區分內部受控的查核證據、可公開的統計成果與必要方法說明。刪姓名、雜湊短ID、去掉稀少組別或只公開平均值，均不能單獨保證匿名。尤其不能因每張獨立表格都通過最小人數門檻，就宣稱多表組合仍安全。公開總計、其他組別、相鄰時點、重疊篩選、圖表下載及歷史修訂版可能共同形成一組間接限制，令隱藏值被推回。發布前應以全部已公開資訊及可用篩選的聯合風險檢查，而非僅單格規則；合法資料使用者的可查核明細也不必與所有讀者相同。

美國人口普查局[統計揭露防護說明](https://www.census.gov/topics/business-economy/disclosure/about.html)描述 suppression（抑制特定格）、額外格抑制以避免由其他公開格推估、範圍呈現及noise infusion等方案；這是其特定資料發布制度，不是所有應用的法定門檻或任何小樣本人數的通用解。固定發布的低敏感組合可依情境採適度粗分、補充抑制、合理區間或乾脆不公開該分組；表格、下載、API、圖表、修訂版須遵循相同的發布範圍。不得隨意修改內部正式原始數值以配合對外輸出。

對大量公開查詢或反覆發布敏感統計，[NIST SP 800-226（2025）差分隱私評估](https://csrc.nist.gov/pubs/sp/800/226/final)提供隱私單位、參數、組合、效用、偏差、查詢威脅模型及實作風險的框架。如果個體可提供多筆事件，保護單事件與保護個體不是同等契約；累計多次查詢的隱私損失及跨版本發布應納入計畫。不能只靠固定加入不明噪聲、每次重新產生獨立噪聲、設定小ε或聲稱使用某個函式庫判定安全；須證明實際機制、隱私單位與參數、組合方式及發布界線，並評估效用和偏差。不是每個小型本機研究都需要差分隱私；真實個資也不能在無授權情況下用作發布實驗。

本段僅依正式來源整理工程／制度設計原則，未執行任何真實個資攻擊或差分隱私實作，不主張任何匿名化或法律合規。與[資料分母血緣](../data-visualization/simultaneous-comparison.md)、[研究證據追溯](../ai-engineering/artifact-provenance.md)共同使用；內部查核指紋不是公開匿名化證明，公開資料的可比較性與私密明細最小化要各自驗收。
