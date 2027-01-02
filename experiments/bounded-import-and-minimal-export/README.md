# 安全資料匯入、用途投影及試算表文字儲存（合成）

- [對應正式知識](../../knowledge/security-privacy/bounded-import-and-data-minimization.md)。
- 2027-01-02，本庫原創 Python fixture、Python 3.12.16 標準函式庫、已存在 openpyxl 3.1.5 MIT。沒有安裝套件、讀真實使用者資料、解壓寫到檔案系統或呼叫外部服務。
- [程式](bounded-import-and-minimal-export.py)、[結果](bounded-import-and-minimal-export.results.json)。

## 重現

~~~sh
python3 experiments/bounded-import-and-minimal-export/bounded-import-and-minimal-export.py /tmp/bounded-import.results.json
~~~

需現有可信 openpyxl 3.1.5；不要求安裝外部程式。兩次執行結果逐 byte 相同。XLSX 及 ZIP 都在 BytesIO，未輸出實際工作簿或解壓內容。

## 檢查方法

- 自有合成資料格式只允許固定的 manifest.json 與 data.json，限制 entry、單檔、總量及壓縮方法；不可使用 archive name 當 OS 路徑。Hash/長度確認一致性，strict JSON 和合成業務欄位驗證，完整成功才回傳 staging 值；13個 tiny 不合法案例正確拒絕，沒有大型壓縮惡意輸入或從目標程式外部攻擊。
- 合成 sensitive sentinel 僅用來測試輸出投影是否夾帶無關欄位。刪 label 的弱方法仍遺留6個 sentinel；stats／selected-transfer／log 各用用途專屬 allowlist，檢查必要欄位與不得包含的資料。選定 transfer 仍保留合成 ID，並非完整備份或匿名化。呼叫者權限未實測。
- 同樣無害算式字面值，一格用 openpyxl 預設 auto-type、一格明確 string；實際保存、重新打開，以 XML formula node 和載入 cell metadata 證明只有普通格是公式，沒有用 Office 執行。此例不測真實 Excel／LibreOffice、CSV 重新儲存、宏或其他 active content。

## 不適用的外推

此為小規模防禦性資料管線 fixture，非可直接投入正式產品的通用匯入器、完整 sandbox、隱私合規認證或安全性證明。實際 HTTP body、深度、CPU、OS path/symlink競爭、壓縮實際資源上限、檔案解析套件及真實資料授權／可攜備份需依產品另行驗收；用途投影本身不建立 API 權限。資料一致性 hash 非來源認證。
