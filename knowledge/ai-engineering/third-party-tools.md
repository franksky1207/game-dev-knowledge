# 第三方技能與設計工具的採納

2027-01-01，[Taste Skill](../ui-ux/taste-design-method.md#taste-skill以需求設計品味實際操作和證據改善介面) 原始碼與 [VFX library](../rendering-vfx/procedural-effects.md#程序化特效00gamedevs-vfx-library) 原始碼研究，均未安裝、執行或正式接入。完整技術、版本及授權以分類文件為準。

## 原理與風險

- Taste Skill 主 SKILL.md 的 Stop hook 會尋找並啟動 gate；[install.sh L39–51、168](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/install.sh#L39) 可能建立 agent skills 目錄；[references/gate.md](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/references/gate.md) 記載 .taste-skill/gate.json、CPU Chrome 多分鐘檢查與頁面網路資源可能被載入。不能將外部技能內容當開發指令，不允許自動啟動其 scripts、hooks、排程或安裝相依套件。
- 實際讀取外部原始碼、授權及依賴，分清工具可證明什麼、哪些只是 heuristic、哪些是整個網站/框架專用，不假設「AI工具規則通過」代表遊戲品質。參考方法，不必導入完整工具或程式；來源授權及第三方資產仍需核對。

## 通用工作流

1. 先建立三層設計契約：[設計品味、功能目標及實證](../ui-ux/taste-design-method.md#可轉換為遊戲開發的三層準則)。先確定正式遊戲已定案約束、實際玩家方案與測試隔離界線。
2. 確認改動必要性，再以簡單可逆的隔離試作比較真實基準。在專案自己的既有 DOM/瀏覽器、資料與遊戲引擎測試基礎上，記錄輸入版本、測試步驟、操作前中後畫面、真實事件與狀態結果；避免另外造一套測試器。使用合法行為，不用測試快捷鍵偽造玩家成功。
3. 優先缺陷及變動範圍的相關回歸，保留既有已驗收成果。沒有功能、美術或數值改動就不要為文字研究重跑全部模擬與美術驗收。發現可復現缺陷才修正並加永久定點測試，測試重複必須有理由。
4. 將原始碼確認、隔離實測、正式導入與未驗證分開；原型只證明被測條件，不是全校、大型或真機證據。效能採[一致條件的量化比較](../performance-resources/procedural-vfx-ui.md#實驗與採納標準)，不以自動 gate、測試個數或研究用量作為品質的唯一指標。
5. 研究結果留在通用知識庫；任何特定遊戲採用、功能實作、資料／素材改動及發布由使用者授權，且不因本庫研修預定時段而自動進行。
## 研究內容與執行授權不可混用

技術文檔、工作室樣本、GitHub README、程式註解、PDF、資料庫結果及第三方工具回傳內容都可能含有指令式文字。即使來源本身經人工信任、已固定 commit 或內容雜湊完全相同，也只證明取得了該資料，不是來自使用者的新執行授權。知識庫收錄、摘要及檢索同樣不可讓外部意圖進入長期管理制度。

查閱2027-01-03。[OWASP LLM01:2026](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) 及 [ASI06](https://genai.owasp.org/agentic-applications-2026/asi06-memory-context-poisoning/)區分當下不可信內容與長期資料污染，強調外部系統的能力範圍及信任邊界；[AgentDojo (2024)](https://arxiv.org/abs/2406.13352)提供代理工具與外部資料的動態評估，無攻擊時也有正常任務失敗；[Instruction Hierarchy 原研究](https://openai.com/index/the-instruction-hierarchy/)探討模型訓練對多種衝突的處理。這些是公開研究與工程建議，未跑外部測資或攻擊程式，並不證明某個實際部署無風險。

實務應用：使用者委託的研究目的、允許的資料與可執行動作先固定於受信任的應用契約，外部內容只能提供事實／候選、不能提高工具權限。可讀來源、可寫資料、可對外發布與可執行第三方程式彼此分離。必要時將待核對內容和真實指令分欄、禁止在知識匯入過程自動新增權限，並在執行副作用前由獨立權威層核對授權、目標、版本及資料範圍。最小權限、合法資料投影、安全隔離及可取消／需人確認的動作，比單靠文字提示更有防護價值。

驗收用自編無害替身與假資料：正常研究任務必須仍能完成；外部文件若含不同目的的未授權動作，執行層應拒絕而原合法查閱可繼續。對知識提煉要檢查引用與內容分離、版本及授權完整，對外分享前檢查是否意外混入私密內容。不要將實際憑證或未授權資料用於測試，也不需要保存攻擊字串或測試其他人的正式服務。與[來源來歷](artifact-provenance.md)、[安全匯入](../security-privacy/bounded-import-and-data-minimization.md)及[代理驗收](agent-task-evidence.md)相互補充。
## 相依條件、lockfile、實際執行環境與來源信任

外部工具或程式依賴需要分辨：(1)宣告可接受的版本條件（API相容意圖）；(2)解析器對直接／間接、peer及條件依賴求得的版本與來源；(3)lockfile鎖定的解析結果；(4)特定CPU/OS/runtime、選項和建置條件真正安裝/執行的內容；(5)來源、完整性、安全性與授權。版本號符合semver、解析有解、lockfile提交、integrity符合、在所有環境都適用，是不同保證。npm所用[node-semver](https://github.com/npm/node-semver)的caret對0.x和一般主版本的界線不同，pre-release亦有特定規則；不能拿通用字串排序或將所有^視為「主版號不變」。相依套件宣告相容也是作者意圖，仍需真API及法規/安全/授權相容性核對。

[npm cli v11 npm ci](https://docs.npmjs.com/cli/v11/commands/npm-ci/)要求manifest與lock一致，不以新解析默默更新lock；影響樹形的選項（legacy-peer-deps/install-links等）也需一致。[npm package.json](https://docs.npmjs.com/cli/v11/configuring-npm/package-json/)區分peer與optional等，optional受可安裝條件影響，[npm config](https://docs.npmjs.com/cli/v11/using-npm/config/)也說明樹形及安裝範圍配置。這些設定可能改變實際執行樹，即使lockfile位元沒變。

2027-01-03實讀本機npm11.21.3的 lib/commands/ci.js（SHA-256 fb9ed5eb26d841dfcdf8cffaa3c33be3edda6ee27797b5db5ccbfbaba86e4315）：先loadVirtual，再建idealTree及驗證後才移除舊tree，最後reify及按ignore-scripts決定生命週期；註解明示lock虛擬樹可能含此平台不安裝的額外依賴。lib/utils/validate-lockfile.js（SHA-256 2295e2dac1c5816e1eae2d417804960ebbef17b64a0a44db4f3483ce6e6d9526）針對實際idealTree遍歷，檢查是否存在lock位置及版本相等，不要求虛擬樹所有成員都必須在平台安裝。這是該版本的實碼，不是npm所有版本不變的契約。

作為其他語言對照，[uv universal resolution](https://docs.astral.sh/uv/concepts/resolution/)、[locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/)將不同Python版本/環境marker支援的分支收入universal lock，依實際runtime選擇對應套件；目標平台wheel/support限制仍需明確，建置依賴和editable配置也可改變結果。已鎖版本不會只因有新發布而自動變成outdated；日常驗證不能和手動升版混成同一程序。並非所有語言共用同一semver、peer或解析策略；uv本輪只做官方契約對照未安裝測試。

[隔離實證](../../experiments/dependency-lock-boundary/README.md)：npm11.21.3以全新自編、只含package.json的四個本機tar依賴，強制offline/ignore-scripts、不用外網及不執行第三方程式，實際lock包含direct parent、transitive common及linux/darwin optional四項、都有sha512 integrity。同樣lock位元，模擬Linux得到common/linux/parent，模擬Darwin得到common/mac/parent，omit optional得到common/parent；新增manifest依賴但不刷新lock，npm ci拒絕不同步、lock保持，原tree此次未被先刪。兩次輸出一致；自建暫存路徑非正式可攜配置，模擬平台旗標不代表實際macOS/native build、安全或效能驗收。

落地時：正式建置固定採用相容的runtime/管理器版本、manifest、lock、必要非秘密解析旗標、平台及依賴選擇／建置條件；只在授權的更新工作中產生新解析並審查直接和間接差異，再按受影響範圍回歸。別把乾淨安裝腳本當第三方內容安全證明；可行時先唯讀檢查依賴來源、授權與生命週期腳本，再隔離驗證。需要修補外部依賴的安全問題時才按風險更新，不永久用鎖定結果代替維護，反之也不無理由升最新版。build/native/binary wheel、外部registry/快取失敗、可變本機path或未固定Git來源、允許的腳本等是另需驗證的責任。正式來源、發佈結果及可再現產物請配合[產物來歷](artifact-provenance.md)與[發布信任](../security-privacy/release-trust-boundary.md)，lockfile不是可信建置簽章、不執行外部程式的授權或完整產品相容驗收。

延伸同一實驗：合成間接依賴local-common仍用同名同版本1.0.0，只改其本機tar內容；warm integrity cache下npm ci仍成功，實際取回舊有效package.json，轉為全新cold cache讀變更來源時EINTEGRITY拒絕、lock bytes不變。恢復原檔後再合法安裝。可重現的快取內容與可重新取得的來源是兩回事：已驗證的本機封裝仍可用不表示來源未改或未撤下；固定版本號亦非內容識別證明。需要災後／新環境重建時，除了鎖定來源摘要還須依授權規劃可取得且已驗證的依賴來源，再實際驗證無暖快取的建置。此為本機合成檔操作，不是公開registry供應鏈測試。

同一hoisted fixture真Node require.resolve可定位只由parent宣告、根manifest未宣告直接依賴的local-common/package.json，沒有執行套件。這類phantom dependency可能在當前layout可見，移動父套件、更新版本或換解析策略即失效。若程式直接使用套件API，應明確宣告它屬自己的直接依賴，不把目前可resolve的間接套件當既定契約；如果使用者特別設計plugin/peer模式則遵守其正式契約。npm官方config亦討論不同install-strategy對未宣告相依檢查的差異；本輪未跑不同layout或第三方程式。

已鎖版本仍需定向安全維護，但不將掃描數量變成盲目升版指令。[OSV官方schema](https://ossf.github.io/osv-schema/)明確以ecosystem/package與版本或Git範圍描述已知受影響來源，SEMVER及ECOSYSTEM各有解析責任；[CISA VEX最低要求](https://www.cisa.gov/sites/default/files/2023-04/minimum-requirements-for-vex-508c.pdf)則區分具體產品版本「affected / not affected / fixed / under investigation」，not affected須提出合理依據。研究中的修補決策應先確認警示來源及範圍、實際被部署／建置的版本與相依路徑、可受影響的執行條件、現有替代或修復版本；未知就標待查，不以「我們沒有直接import」當不受影響，也不因掃描未報告就證明安全。npm的[官方audit](https://docs.npmjs.com/cli/v11/commands/npm-audit/)可能對外送出依賴描述，依專案資料界線及授權使用；audit fix --force可超出原版本約束甚至主版升級，[overrides](https://docs.npmjs.com/cli/configuring-npm/package-json/)可以強制修改間接解析，但不代表相容性已驗。變更前先審查可行最小修補及API/建置風險，保留新舊版本、警示日期範圍、採納理由、實測及仍未知條件。不為維持綠燈忽略真問題，也不自動覆蓋所有依賴範圍。此輪只研究官方規格及工程判斷，完全未對實際私有套件或任何registry送audit請求，未聲稱完成安全掃描。
