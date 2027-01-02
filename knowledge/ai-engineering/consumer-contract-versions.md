# 共用契約的雙向驗收：多消費者與版本相容矩陣

當多條 AI 工程線平行處理畫面、資料及共用底層，單一 schema 或「目前最新版本」的測試通過不能證明不同版本真的能接在一起。前端、後端、存檔轉接器、離線 cache、跨頁活動及作者工具，可能各持不同權威版本。這類問題需要驗證**實際消費者要求＋各版本供應者的輸出**，與[資料遷移](../data-reliability/schema-evolution-and-migration.md)及[產物來源](artifact-provenance.md)互補。

## 共用介面契約，不把內部實作鎖死

- 以消費方實際使用的欄位、型別、狀態碼、必要錯誤語意及初始化條件建構小型共享測例；不要由供應方自行印出當前輸出當 expected。以正常、合理失敗與合法替代版本建立可獨立重現的行為。一個欄位只有顯示用途，可能容許新增欄位；若欄位涉實際金額、權限、錯誤語意，不能僅驗型別或 presence。允許未知欄位時仍需依用途投影，不意味應信任輸入帶來的所有未知權限。
- 「先擴充再遷移」：供應者先保留舊欄位及語意、增添新欄位，驗證目前舊消費者和新消費者；消費者確實完成遷移、特別是已發布的舊客戶端／快取／離線版本不再需要後，才能按合約退役舊欄。若需要不相容變更，明確版本化、兼容處理或拒啟，不默默猜測或將缺值當空存檔。
- 矩陣應用實際版本 SHA／digest、環境、公開或部署狀態及契約驗證時間。未知、沒測、已失效與不相容分開，不能把只有主線與主線通過當完整發布門禁。對多個消費者不要求逐步同一參考流程；同一欄位語意衝突時先厘清正式權威，不能為通過契約任意改變產品規則。
- 合約檢查與 provider 業務功能驗收是兩層。消費者 API 確實解析並做出正確操作、供應者確實保存／拒絕／回復，均需核對；HTTP200、回傳 shape或 contract 通過不能證明交易完成。對真實異常與副作用使用[原子命令](../data-reliability/atomic-command-persistence.md)及[跨系統驗收](model-based-regression.md)。外部平台或多人版本部署另需真實授權、資料遷移及端到端操作，不可僅依測試表自行發布。

**成熟來源（2027-01-03 查閱）**：[Pact How it works](https://docs.pact.io/getting_started/how_pact_works)以 mock provider 測實際 consumer 程式，再用產生的 interaction 契約重播給 local provider；[provider states](https://docs.pact.io/getting_started/provider_states)將必要狀態隔離建立，不用前案例成功才能執行後案例；[contract vs functional tests](https://docs.pact.io/consumer/contract_tests_not_functional_tests)明確區分訊息可相容與實際副作用；[writing consumer tests](https://docs.pact.io/consumer)指出可選欄位送錯名仍可能收到200，要檢查實際消費程式與必要讀回；[Can I Deploy](https://docs.pact.io/pact_broker/can_i_deploy)依真正已部署／已發布的版本及 verification matrix 檢查配對，不是只驗最新。文件為現行線上版本，未執行或安裝 Pact，未引用其程式、測例或聲稱具框架同等能力。可借鏡作本地輕量 fixture，不必為每個服務安裝 Broker。

### 原始碼核對：setup 真的成功也是必要證據

同日精讀 Pact JS 17.1.6 固定 master [7250081](https://github.com/pact-foundation/pact-js/tree/72500817bb4cfc129a3d963006b0a0696f37e45f)（[MIT LICENSE](https://github.com/pact-foundation/pact-js/blob/72500817bb4cfc129a3d963006b0a0696f37e45f/LICENSE)實查）：

- [v3/pact.ts executeTest](https://github.com/pact-foundation/pact-js/blob/72500817bb4cfc129a3d963006b0a0696f37e45f/src/v3/pact.ts#L255-L327)建立 mock server、執行實際 consumer callback、檢查 mock mismatches 及 callback 例外，通過才寫 pact 檔，清除 server 並重設內部狀態；超出框架外的權威副作用仍不在這段檢查。
- [v3/matchers.ts](https://github.com/pact-foundation/pact-js/blob/72500817bb4cfc129a3d963006b0a0696f37e45f/src/v3/matchers.ts#L50-L53) 的 like 是 type，integer 與 equal 分別發出整數與 equality matching rule。若整個物件外層用 type matcher，不能忘記需要精確的業務結果欄位；equal 可重設繼承的 matching rule（[L424-L427](https://github.com/pact-foundation/pact-js/blob/72500817bb4cfc129a3d963006b0a0696f37e45f/src/v3/matchers.ts#L424-L427)）。
- [provider setupStates](https://github.com/pact-foundation/pact-js/blob/72500817bb4cfc129a3d963006b0a0696f37e45f/src/dsl/verifier/proxy/stateHandler/setupStates.ts#L21-L50)依字串尋找對應 handler、setup/teardown；沒有 handler 時 setup 只 log warn 並 resolve undefined。甚至 [stateHandler.ts](https://github.com/pact-foundation/pact-js/blob/72500817bb4cfc129a3d963006b0a0696f37e45f/src/dsl/verifier/proxy/stateHandler/stateHandler.ts#L20-L40) 這個 HTTP proxy 包裝 catch 錯誤時記錄錯誤而回200。另 [verifier.ts](https://github.com/pact-foundation/pact-js/blob/72500817bb4cfc129a3d963006b0a0696f37e45f/src/dsl/verifier/verifier.ts#L112-L146)把 before/after hooksState errors 記錄後使 verification 失敗。僅讀到 JS wrapper，未實際執行 FFI、整體 verifier 或測所有版本，不推論全部 setup errors 必被默默忽略；此處具體教訓是不要把 setup 回200、log沒讀或 response 偶然相符視為合法前置條件完成。

因此驗收 fixture 除測輸出要驗明實際必要起始狀態和每案例 setup 的當次完成見證；確認隔離重置确實清除不應存在的舊收據，missing handler 或 callback error 應能被自己的 gate 明確拒絕，而非只相信測試框架狀態碼。這也是 AI工作者自行產生驗收場景時常被省略的部分。

## 實際 HTTP 隔離反例

[原創 fixture 與結果](../../experiments/consumer-contract/README.md)：標準 Python HTTPServer 及真 loopback POST，5種 provider 實作、2種孤立 interaction （足額／不足）、一個提交及同 ID 重試／不同內容拒絕流程，初輪25次 HTTP，另五個 setup 反例，共30次。兩個 consumer 契約：old 必須有明確 status 和實際預期 balance，允許擴增欄位；new 另依賴 v2 及 amount。比較只看 whole response exact、型別和實際契約；另查服務端 ledger。

| Provider | 舊 consumer 實際契約 | 新 consumer 實際契約 | 新交易業務權威 |
|---|---|---|---|
| 原版 | 通過 | 缺新欄位 | 通過 |
| 向後相容擴充 | 通過 | 通過 | 通過 |
| 直接改名舊欄 | 失敗 | 失敗 | 通過 |
| 刻意假回覆但不扣帳 | 兩個單次案例通過 | 兩個單次案例通過 | 失敗 |
| 回傳金額錯、型別對 | 失敗 | 失敗 | 通過 |

原版 exact 模式錯拒合理擴充，type-only 模式錯收金額偏離999的回傳；刻意假回覆在單次訊息契約通過但 ledger 不變，連續重試才會另外被 response 觀測抓到。對部署門禁仍要分別檢查 consumer 契約及真實 functional evidence。另五個 setup 反例，四個單次 response 碰巧相符（包含缺 setup 與遺留收據），只有一個具當次 setup 完成見證且起始狀態正確；此為 fixture 傳入的起始狀態可直接觀測，正式產品仍需獨立讀真 store 而不是信任 input arg。這些是自編服務與資料，不是 Pact 實際執行、沒有真正瀏覽器 client／跨網路版本發布，不能聲稱通過一般供應鏈、未見的 provider state 或正式產品。
