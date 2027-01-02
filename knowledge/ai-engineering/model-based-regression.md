# 從範例測試到可重播的狀態模型驗收

**問題：** AI 或人完成工程且若干測試成功，如何發現重複操作、順序、多頁／多執行者、不同生命週期及邊界值的漏測？目標是用更少而高辨識力的證據發現深層反例，不是大量重跑正式產品任務。

## 選擇互補的驗收方法

| 方法 | 能回答什麼 | 不能單獨證明什麼 |
|---|---|---|
| 範例/定點測試 | 已知規格的具體組合、舊缺陷、合法完整流程、人工審查重要具體結果。 | 沒有枚舉的互動順序；大量數值類似的案例可能只是重複。 |
| Property-based（性質導向） | 給定廣泛輸入，輸出或狀態應維持什麼關係，例如守恆、非負、兩次排序等於一次、同操作重試不增加副作用。 | 性質遺漏、生成器偏差及錯誤 oracle；未找到反例不是證明全部成立。 |
| Model-based（狀態模型導向） | 從初始狀態生成操作序列，檢查條件、實際結果與簡化參照模型；適合任務、保存、購物、文件編輯、教學軌跡、生命週期。 | 若模型照抄實作，同一錯誤會被重現；純模型不能代替真實 API、UI、硬體及端到端。 |
| 差異／變形測試（differential/metamorphic） | 沒有單一容易算出的標準答案時，獨立參照實作或有理據的輸入轉換前後關係可作 oracle，如不改權威的呈現模式不影響傷害事件序列。 | 兩實作可能共享錯誤；必須確保輸入轉換真的不改變預期業務語義。 |
| 故障注入與確定性模擬 | 可控制排程內的逾時、錯誤、延遲、接管、崩潰後恢復及中途狀態。 | 模擬器未納入的硬體／OS／瀏覽器／真實網路問題；隨機種子不能重播未受控制的所有排程。 |

這些方法不取代[多維品質比較](multi-perspective-quality.md)：運行正確、不變條件通過，仍不能證明美術品質、玩家趣味、人類認知、效能或真機交互通過。也不要求每次文件修改都跑一輪大型模擬。

### 核心工作流（跨工具自行整理）

1. 先以正式規格和玩家／產品目的定義不變條件、可重複／不可重複操作、失敗的允許狀態與邊界值，不從現有函式名倒推出「應該怎麼做」。錯誤語義真正未定案時先標記待裁決。
2. 為高風險規則建立**較簡單且獨立的 oracle**。例如實作可用可變快取加交易；參照模型用已提交收據總和重新計算剩餘量，避免兩者共同誤用快照。浮點誤差需規格相容的容忍度，正式離散金額不可任意忽略。
3. 用命令型介面產生合法流程及故意不合法的動作。前置條件只跳過「無可執行對象」等情況，禁止動作本身通常是必測的拒絕／不消耗性質，例如已領取、限額不足或舊 writer。記錄實際執行、跳過、拒絕、提交、中斷、已提交未回覆及重播分布；不是只報生成的測試數。
4. 以不同操作覆蓋策略檢查值的邊界、多次交互、錯誤分支及故障切點。一個生成器只產生正常流程，不會因其執行十萬次便自然涵蓋不在生成範圍內的故障。可用幾個刻意破壞的實作（mutation/negative control）確認測試真的能辨識設計上不能接受的結果。此類反例是測試品質證據，而非發現正式產品缺陷的數量。
5. 明確保存第一次失敗 trace、生成器與執行器版本、seed、必要排程／真實初態和**縮減後可直接重播的案例**。縮減要維持失敗類型，而非拿更小但完全不同錯誤代替；有前置依存的序列必須重建狀態再執行，不能硬刪條件後偽造某步驟成功。保留未縮減案例以利核對，對真正有價值的反例增加長期定點回歸。
6. 用相同權威輸入與相關分支跑修改範圍的最小必要回歸；真實異常、可見介面、正式結果、真實儲存、跨平台與效能必要時另作代表實測。小型隔離模型與外部程式確認不能冒稱正式產品安全。

## 原始碼案例：測試器怎樣產生與縮減「操作」而不只是數字

2027-01-02 閱讀 JavaScript/TypeScript property-based framework **fast-check** main [c9cedc4](https://github.com/dubzzz/fast-check/tree/c9cedc4152d56a189f2c941ee023d1b543fb2f99)，packages/fast-check/package.json 5.0.1，[MIT](https://github.com/dubzzz/fast-check/blob/c9cedc4152d56a189f2c941ee023d1b543fb2f99/LICENSE)。僅查實際原始碼，未安裝或執行此框架。

- [ModelRunner.ts](https://github.com/dubzzz/fast-check/blob/c9cedc4152d56a189f2c941ee023d1b543fb2f99/packages/fast-check/src/check/model/ModelRunner.ts#L24-L90)：初始化 model 和 real 系統，按命令依序檢查目前模型狀態能否操作，再呼叫 run 更新並比較；支援同步與非同步。非同步排程輔助見[scheduledModelRun](https://github.com/dubzzz/fast-check/blob/c9cedc4152d56a189f2c941ee023d1b543fb2f99/packages/fast-check/src/check/model/ModelRunner.ts#L139-L153)，使用 scheduler 包裹命令並等待排定工作；不是強迫任何外部 I/O 都變成可確定性控制的真並行測試。
- [CommandWrapper.ts](https://github.com/dubzzz/fast-check/blob/c9cedc4152d56a189f2c941ee023d1b543fb2f99/packages/fast-check/src/check/model/commands/CommandWrapper.ts#L37-L48)：實際執行才設 hasRan，clone 時重建 wrapper。這個小資訊很重要：生成的操作不一定真的有作動，不能把全序列長度等同驗證覆蓋。
- [CommandsArbitrary.ts](https://github.com/dubzzz/fast-check/blob/c9cedc4152d56a189f2c941ee023d1b543fb2f99/packages/fast-check/src/arbitrary/_internals/CommandsArbitrary.ts#L67-L115)根據實際執行或 replayPath 過濾未執行命令，[L119–162](https://github.com/dubzzz/fast-check/blob/c9cedc4152d56a189f2c941ee023d1b543fb2f99/packages/fast-check/src/arbitrary/_internals/CommandsArbitrary.ts#L119-L162)試著保持失敗操作、刪除之前操作及縮減各命令自身數值；不把生成器忽略的步驟混到失敗證據。
- [RunnerIterator.ts](https://github.com/dubzzz/fast-check/blob/c9cedc4152d56a189f2c941ee023d1b543fb2f99/packages/fast-check/src/check/runner/RunnerIterator.ts#L34-L72)將成功、跳過、錯誤及中止分開，遇真正失敗改走 shrink 空間，縮減本身仍需重新執行判斷。
- [官方 model-based 指南](https://fast-check.dev/docs/guides/model-based-testing/)說明保存 seed、path 和命令 replayPath；重播還需固定框架、生成器和初始狀態。Python 的 [Hypothesis Stateful Tests](https://hypothesis.readthedocs.io/en/latest/stateful.html)（查閱當時 6.184.3 文檔）亦有操作規則、前置條件、狀態不變式及輸出可重播的操作序列。此輪僅官方文件比較，未執行 Hypothesis。

早在 Claessen、Hughes 的 QuickCheck 研究（2000）就強調測試性質與生成資料分布的重要性；FoundationDB 官方的[確定性模擬工程架構](https://apple.github.io/foundationdb/engineering.html)更進一步把網路、磁碟與邏輯時間封裝於可替換執行環境，使測試可重現稀有故障，仍另跑真實效能及硬體失敗測試。在一般產品最有價值的借鑑是先將權威時計、RNG、儲存及非同步副作用注入可控邊界；不必模仿大型分散式資料庫的整個模擬平台，也不誇稱 setTimeout 換固定種子就控制所有硬體排程。

## 隔離實證：同樣3200個生成命令，為何結果不同？

[實驗](../../experiments/model-based-command-traces/README.md)、[獨立原創程式](../../experiments/model-based-command-traces/model-based-command-traces.mjs)。100點虛構資源，Oracle 以已提交的不可變收據序列重算餘額，Candidate 使用即時餘額及 Map，檢查每步回覆、狀態、守恆與非負。以六個刻意引入的單一行為錯誤驗證測試靈敏度。兩種生成策略皆100固定種子×32輸入命令，實際走不同分支；非正式遊戲、非資料庫效能測試。

| 故意破壞的行為 | 普通唯一ID、無故障生成，失敗 traces / 100 | 交互型生成，失敗 traces / 100 |
|---|---:|---:|
| 缺少重複ID去重 | 0 | 90 |
| 忽略同ID參數衝突 | 0 | 57 |
| 過期執行者仍可寫 | 0 | 96 |
| 中途 abort 仍扣除 | 0 | 73 |
| 容許資源負值 | 100 | 100 |
| 重播回傳目前餘額而非原收據 | 0 | 64 |

兩個普通固定範例均未辨識這六種刻意破壞；六個手寫定點反例也能抓到全六種錯誤，說明**生成式測試並非天然優於設計良好的定點測試**。不變條件的洞察、生成域與 oracle 獨立性才重要。100個正確版本 traces 在兩種生成器中均未出現反例；並非證明全部行為正確。交互型32命令的首次失敗前綴由 2、2、6、13、8、9 步經刪除縮減為 2、2、2、1、1、3 步；保留相同失敗類別且驗證任一單步刪除不再重現該類反例，未做全域最短及數值縮減。

本例純記憶體同步模型，不測 transaction、真正網路、鎖、跨分頁或真實時序；真瀏覽器的相關定點問題另見[原子命令實驗](../../experiments/idb-atomic-commands/README.md)。模型和候選者雖用不同資料表示，仍可能有共同規格誤解；覆蓋計數及 mutation 結果只能顯示**針對刻意錯誤的辨識能力**。嚴謹工程需以正式規則、另外設計的端到端測試及必要的真人或真機查核補足。

## 依改動風險選最有辨識力的驗收

驗收先辨識權威改變在哪一層，再組合必要證據，避免一套工具全包：純數值或資料轉換，先做[獨立答案、變形關係與故意錯誤](oracle-quality.md)；跨工作線與 API／舊新版本，先確認[消費者契約及實際權威](consumer-contract-versions.md)，不可把訊息相容當交易成功；非同步交易以本篇模型縮減故障序列，再以[真正持久化及切點](../data-reliability/atomic-command-persistence.md)查回；增量查詢、摘要或索引另檢查[事件投影、重播及時間窗口](../data-reliability/ordered-projection-replay.md)的 checkpoint 與源版本。最後以[變更影響圖](changed-impact-testing.md)和確實可再用的既有證據定位必要回歸；性能與資源比較採[對照、配對及量測層次](../performance-resources/paired-performance-regression.md)，不將單次波動當退化。人類使用品質、真機、自動化證據的限制與所有未驗條件仍需清楚標示。
## 排程證據要報真正探索到的範圍，不能只報 seed 或成功次數

2027-01-03 查 Microsoft Coyote main [2772c205](https://github.com/microsoft/coyote/tree/2772c205cf1dc2e7e66b31157ac9ce58834e61db)，[version.props](https://github.com/microsoft/coyote/blob/2772c205cf1dc2e7e66b31157ac9ce58834e61db/Common/version.props) 1.8.0，[MIT](https://github.com/microsoft/coyote/blob/2772c205cf1dc2e7e66b31157ac9ce58834e61db/LICENSE)。這套 C# 控制式並行測試工具利用測試時重寫／受控原語選擇交錯；[官方原理](https://microsoft.github.io/coyote/overview/how/)與[重寫限制](https://microsoft.github.io/coyote/docs/concepts/binary-rewriting/)指出未受控依賴仍限制重播。[DFSStrategy.cs L54–182](https://github.com/microsoft/coyote/blob/2772c205cf1dc2e7e66b31157ac9ce58834e61db/Source/Core/Testing/Interleaving/DFSStrategy.cs#L54-L182)確實保存各深度操作 ID 與已試選擇；[ExecutionTrace.cs L53–97](https://github.com/microsoft/coyote/blob/2772c205cf1dc2e7e66b31157ac9ce58834e61db/Source/Core/Runtime/ExecutionTrace.cs#L53-L97)記錄操作 ID／序列 ID、排程點及其他非確定性選擇，不只保存 RNG seed。重要的是 [TestReport.GetVerdict L580–658](https://github.com/microsoft/coyote/blob/2772c205cf1dc2e7e66b31157ac9ce58834e61db/Source/Test/SystematicTesting/Reports/TestReport.cs#L580-L658)把未受控呼叫、無排程決策、截斷、取消、未如期探索分開列為不完整；若已探索若干路徑才逾時則可只列 warning，達請求迭代數亦不要求搜尋空間已窮盡。因此其 `Complete` 是特定測試配置的報告判定，非全系統形式證明。以上只讀實際原始碼，未執行 Coyote。

本庫延伸[隔離排程實驗](../../experiments/model-based-command-traces/schedule-replay.py)（Python 3.12.16 真實 asyncio Tasks、人工注入 await 許可點；執行 `python experiments/model-based-command-traces/schedule-replay.py`，輸出見[結果](../../experiments/model-based-command-traces/schedule-replay-results.json)）。二個工作者各兩個有先後條件的控制點共 6 種合法交錯；交易前再次檢查接管世代的版本 6/6，故意只在 await 前檢查的版本 2/6 發現過期寫入。額外加入與業務不相干的遙測點，合法交錯擴為 30，正確版 30/30、故意錯誤 10/30。以同一 seed=1，沒有遙測時先完成 A 提交、後 B 接管，新增遙測候選改變選擇順序時卻使 B 在 A 提交前接管，故意錯誤由通過變失敗；記錄每步 ready 集合與選擇可對同一程式精確重播，改版後 ready 不符即報 divergence，而非默認舊重播已通過。負向對照：若遙測 ID 排在既有候選最後，受此 Python `Random.choice` 行為影響，測得 30/30 seed 的業務順序仍相同；單一「seed 可重播」成功示例不能證明任何增量改版都穩定。這是兩個受控工作者的完整列舉，不包含作業系統排程、未受控網路、實際 DB 或跨瀏覽器；兩次執行結果逐 bytes 相同。

實務上可先找真正有共享權威、跨 await 更新的少量邊界，按**合法交錯、實際被探索、截斷與未受控**分列，不把普通流程重複 N 次當成並行驗收；保留業務不變條件及具語義名稱的排程 trace，程式改版時必須重新驗證該 trace 的合法性。對於能證明獨立且不共享時間、資源或副作用的診斷工作，才考慮合併等價交錯減少驗收成本；不能僅因最終值相同便忽略順序型副作用。涉及真實存檔，仍需[實際中斷、交易與收據實驗](../data-reliability/atomic-command-persistence.md)。
## 組合覆蓋：依真正合法可執行情境，給高風險交互較深驗收

對多參數產品（裝置／輸入方式／功能模式／資料邊界／舊新版／連線或其他選項），t-way covering array 可減少遍歷完整笛卡兒積，補足單獨測各參數的盲點。先定義代表等價類及合法限制；覆蓋分母是**至少存在一個合法完整情境的 t 個參數值組合**。不能先生成無限制 pairwise，再刪掉違反限制的整列，因該列可能也是其他合法 pair 的唯一見證。測試 API 應明確拒絕的非法輸入，需另外安排反例，不能用「合法情境限制」跳過。覆蓋輸入組合不等於執行到相同分支、驗證正確結果或完整使用者旅程；不能替代可重現狀態序列、必要視覺驗收及權威資料獨立 oracle。

NIST [SP 800-142](https://csrc.nist.gov/pubs/sp/800/142/final)（Kuhn 等，2010）與[組合覆蓋量測](https://csrc.nist.gov/pubs/ir/7878/final)（2012）支持依交互維度建模、量測夠不夠；[Do's and don'ts](https://csrc.nist.gov/Projects/automated-combinatorial-testing-for-software/software-testing-methodology/dos-and-don-ts-of-testing)明確反對假定 pairwise 即足夠。實讀 **Microsoft PICT** main [77dfe511](https://github.com/microsoft/pict/tree/77dfe5117b8191330f842a21ce8512ed53dde948)，[CMake](https://github.com/microsoft/pict/blob/77dfe5117b8191330f842a21ce8512ed53dde948/CMakeLists.txt)版本3.7.4，[MIT](https://github.com/microsoft/pict/blob/77dfe5117b8191330f842a21ce8512ed53dde948/LICENSE.TXT)，2027-01-03。[官方文件](https://github.com/microsoft/pict/blob/77dfe5117b8191330f842a21ce8512ed53dde948/doc/pict.md)支援限制、必保留種子列、子模型各自交互強度；[combination.cpp L143–223](https://github.com/microsoft/pict/blob/77dfe5117b8191330f842a21ce8512ed53dde948/api/combination.cpp#L143-L223)實碼把覆蓋、排除、未覆蓋值分開，排除可以先移出待覆蓋集合。[model.cpp L99–175、L182–205、L397–444](https://github.com/microsoft/pict/blob/77dfe5117b8191330f842a21ce8512ed53dde948/api/model.cpp#L99-L205)先處理 exclusions、固定 seed rows，`gcd`以未覆蓋計數工作；approximate mode 有嘗試數上限可提早停，並記錄剩餘組合（[後段](https://github.com/microsoft/pict/blob/77dfe5117b8191330f842a21ce8512ed53dde948/api/model.cpp#L397-L444)），preview mode 另可過濾非法列。因此不能只看輸出列數、不看工具模式及剩餘 coverage。以上外部工具只讀原碼，未執行或安裝。

本庫[合成實驗](../../experiments/model-based-command-traces/constrained-coverage.py)（Python 3.12.16；`python experiments/model-based-command-traces/constrained-coverage.py`、[結果](../../experiments/model-based-command-traces/constrained-coverage-results.json)）：6軸、324笛卡兒積、210合法完整情境，獨立枚舉每個組合的可行完整延伸核對 greedy set-cover 產生的測試列（不宣稱最小解）。另定義7種可識別的刻意單／雙／三／四因子錯誤，以及114非法情境應拒絕且無副作用的獨立測試。兩次執行完全相同。

| 生成方法 | 實際合法列 | 合法 pairs | 合法 triples | 兩組高風險 triples | 預先定義7故意錯誤辨識 |
|---|---:|---:|---:|---:|---:|
| 無限制造13列後刪非法 | 9 | 89/103 | 163/341 | 16/33 | 3/7 |
| 合法組合 pairwise | 12 | 103/103 | 210/341 | 21/33 | 5/7 |
| pairs＋兩組高風險 triples | 22 | 103/103 | 267/341 | 33/33 | 6/7 |
| 全域3-way | 32 | 103/103 | 341/341 | 33/33 | 6/7 |
| 混合強度＋兩個已知4-way反例列 | 24 | 103/103 | 274/341 | 33/33 | 7/7 |

全合法210列辨識7/7；114非法負向檢驗均拒絕、不改狀態。事後以一個 pairwise 未覆蓋的合法 triple（portrait＋touch＋result）建立純 triple 錯誤，12列 pairwise 與22列混合強度都未發現，32列全3-way有2列、全合法有8列辨識。這是刻意依缺口挑選的診斷，非 held-out 真實缺陷率；同樣也不代表每一項未覆蓋 triple 都有實際 bug。數學上若某純 t 因子故障只需其組合成立且每列 oracle 都有效，完整可行 t-way 足以提供至少一個觸發見證；實際程式則需要有關流程、狀態、非同步、測試品質達到此前提。

實用取捨：從已通過的案例集量測確實覆蓋的互動，把舊反例及使用者驗收要求固定種子；依改動權威與風險決定特定參數組需要3-way或更深，其他可由較低強度充分代表。矩陣未曾包含的因素、長程序列和真機環境不會因列數增加自動出現。尤其真實硬體／長時間活動很昂貴時，要考慮配置切換成本、時間與共用橋接流程，不以最少測試列等同最省總驗收成本。對已結案數百關或已驗證玩法，有必要重新覆蓋其**實際受影響契約**而非無條件全量重跑；已知重大交互及正式使用者要求不得因省算力被削弱。

## 來源與確認層次（2027-01-02）

- Claessen & Hughes, 2000，[QuickCheck: A Lightweight Tool for Random Testing of Haskell Programs](https://research.chalmers.se/en/publication/155860)，原始論文／作者機構索引；只引用連結與方法，非重發布論文。
- fast-check 固定 SHA/MIT，以上精選原始碼及官方文檔；原始碼確認、未執行。
- Hypothesis 官方 Stateful tests、FoundationDB 8.0.1 [Simulation and Testing](https://apple.github.io/foundationdb/testing.html)、官方 Engineering 說明；外部專案方法描述，未在本庫執行。
- 本庫原創簡化實驗、固定種子和完整反例 trace；合成測試證據，不代表任何正式產品測過此套 oracle。

### 並行權威的歷史驗收：最後狀態正確不代表過程有合法解釋

若產品承諾單一權威物件（例如資源帳、已接受命令、版本讀寫）的同步可見性，可把並行操作記成 invocation／response、輸入、實際返回、意圖及合法因果先後，檢查是否存在符合簡單順序規格的歷史，且任何已完成 A 在 B 開始前的操作都保持 A→B。重疊操作不一定按收到或完成順序線性化；合法順序可能不只一個。這是 Herlihy 與 Wing 的[linearizability 原論文](https://www.cs.cmu.edu/~wing/publications/HerlihyWing90.pdf)（1990）的實用觀念。此處只在正式介面承諾強一致性時使用，異步投影、容許過期快取或離線同步需另外描述其一致性與更新契約，不以所有 UI 都立即一致當成無條件要求。多物件交易與即時順序又涉及[strict serializability 等模型](https://jepsen.io/consistency/models/strong-serializable)，不能從單 key 的線性化直接推定多 key 原子交易；網路分區下強一致性也不保證永遠可立即完成。

成熟 [Porcupine](https://github.com/anishathalye/porcupine) 實查 main [97cd067d](https://github.com/anishathalye/porcupine/tree/97cd067defd99df172053ba7f4ca5bbae57fe446)，[MIT](https://github.com/anishathalye/porcupine/blob/97cd067defd99df172053ba7f4ca5bbae57fe446/LICENSE.md)，2027-01-03。[model.go L101–117](https://github.com/anishathalye/porcupine/blob/97cd067defd99df172053ba7f4ca5bbae57fe446/model.go#L101-L117)要求純 sequential Step，分區需能保證各區通過等價全體通過。[checker.go L256–324](https://github.com/anishathalye/porcupine/blob/97cd067defd99df172053ba7f4ca5bbae57fe446/checker.go#L256-L324)實碼將已線性化 bitset 與 model state 作查重／回溯，選擇合法 call/return 配對；[L371–449](https://github.com/anishathalye/porcupine/blob/97cd067defd99df172053ba7f4ca5bbae57fe446/checker.go#L371-L449)並行檢查分區、timeout/cancel、必要時保存最長部分見證，結果 `Ok/Illegal/Unknown` 分開。超時 Unknown 不得冒稱已證明正確；運算對規模與模型敏感，只有確定彼此獨立的軸才拆分以加速。以上讀原碼、不運行 Porcupine，也未推定其完整 Operation 介面會自動處理任意未回覆請求。

[本庫小型歷史判定](../../experiments/model-based-command-traces/history-linearization.py)（自行實作 Python 3.12.16，`python experiments/model-based-command-traces/history-linearization.py`、[結果](../../experiments/model-based-command-traces/history-linearization-results.json)）對7個合成單物件／小型 joint-object 歷史精確枚舉所有合法順序及可能的未完成操作延伸，不宣稱可擴展工具。每個例子的最後觀察值刻意設成看似合法，但整段呈現下列不同結果：

- 登錄器兩個 write 加讀取重疊，存在 `W2→R→W1→Final` 合法見證，不因完成順序不同而拒絕；非重疊環境下一個舊讀取後又寫對最後資料，忽略即時先手仍可找順序，保留正確先後便無任何見證。
- 100資源兩個重疊扣60皆回成功，最後讀40看似非負，但順序契約只允許一個成功，無解。真合法一成功一拒絕，讀40，有解。
- 無回覆的扣60與之後讀40：相容歷史必須包含該 operation 的效果；與之後讀100：相容歷史可略去該 pending operation，或在讀取後產生其效果，模型結尾有100與40兩種。這是可相容延伸，不是實際提交查證或允許盲目重送；以權威收據和可恢復結果處理。
- 聯合帳戶(100,100)本應原子移10，重疊時實際 snapshot `(90,100)`、結尾`(90,110)`，全體不合法。若錯誤把同一 transfer 和 snapshot 人工拆成 A/B 兩個獨立物件，它們各自都有合法見證（A先轉再讀、B先讀再轉），會錯誤接受。分區必須依實際權威及交易語義，不以資料 key 數量決定。

合成案例時序為已知邏輯 call/return，沒有 runtime 引入 non-deterministic delay，並非真資料庫或分散式 wall clock；下方另有真SQLite兩連線對照。實際跨機器紀錄應利用可查證的操作邊界、明確同步及 happens-before，不能以時間戳毫秒排序假造不存在的先手；時間精度同值亦不任意判嚴格先行。既有[受控排程測試](../../experiments/model-based-command-traces/schedule-replay.py)用來發現具體交錯，歷史驗收負責判斷觀察是否存在合法 sequential explanation；兩者及[真正原子提交查證](../data-reliability/atomic-command-persistence.md)不互相冒充。與不可逆資料安全、使用者結果及效能都應按需要有個別證據。

**實際操作邊界反例（同一實驗的 SQLite 3.55.0 WAL 對照）**：[SQLite isolation](https://www.sqlite.org/isolation.html)、[transaction](https://www.sqlite.org/lang_transaction.html)說明 read transaction 保存舊 snapshot、`BEGIN DEFERRED`直到首次存取才真正開始讀取。兩個真本機連線：reader 先讀0建立 snapshot，writer 寫1並提交，reader 在同 transaction 後一次 SELECT仍讀0；嘗試升級寫入回 `SQLITE_BUSY_SNAPSHOT`，結束舊 transaction 後新 read 得1。單獨 BEGIN DEFERRED 而沒有先讀，writer 再寫2後第一次 read 則得2。按真讀 transaction 生命週期與 writer commit 建立邏輯 call/return，`snapshot→writer→fresh`存在合法見證；若故意將第二次 SELECT標成 commit 後新發起的獨立「最新狀態」讀取，判定反而無解。同一證據要按產品實際公開契約選對邊界：要求最新狀態讀回時不可悄悄用舊 snapshot；若正式介面承諾同一 snapshot 的一致閱讀，不能把合法舊值當 bug。此為真兩連線重疊交易按明確 driver 事件順序、拒絕的升級操作另記，非 SQLite 所有並行操作、實際多程序、硬體同步或斷電驗收；兩次重現結果相同。

### 結構化 fuzz＋覆蓋回饋仍要有真正語意 oracle

對檔案／資料設定、生成內容、輸入解析器，純隨機 bytes 可找外層解析錯誤，從合法範例變異較有機會觸及內部規則；可辨識 grammar／schema 的生成或變異能保留結構，專注非法值、跨欄位條件及合法組合的語意差異。應分配格式破壞與結構保持兩種測試域，不以一種全面取代另一種。coverage-guided fuzz 以新的執行特徵回饋 corpus（後續再變異的種子集合），並不等於生成器有全域搜尋保證，也不等於 oracle 可辨識所有重要結果。保留各次檢查的語意反例，包括沒有增加覆蓋的案例，不只把 edge/line 覆蓋或無 crash 當通過。受信任的合成/隔離輸入、大小／時間限制、可清理工作狀態亦是前提，不任意對外部產品或不可信程式進行 fuzz。

LLVM [LibFuzzer 官方](https://llvm.org/docs/LibFuzzer.html)、[結構化 fuzz test Domain](https://github.com/google/fuzztest/blob/main/doc/domains-reference.md)展示執行回饋及 typed input domain。2027-01-03 實讀 LLVM [llvmorg-20.1.8，Apache-2.0 WITH LLVM exception](https://github.com/llvm/llvm-project/blob/llvmorg-20.1.8/LICENSE.TXT) [FuzzerLoop.cpp L508–555](https://github.com/llvm/llvm-project/blob/llvmorg-20.1.8/compiler-rt/lib/fuzzer/FuzzerLoop.cpp#L508-L555)執行目標後收集 features、標記是否新／較小代表，符合條件加入 corpus；[L723–773](https://github.com/llvm/llvm-project/blob/llvmorg-20.1.8/compiler-rt/lib/fuzzer/FuzzerLoop.cpp#L723-L773)從 corpus 選擇、變異與重新執行。[FuzzerCorpus.h L303–334](https://github.com/llvm/llvm-project/blob/llvmorg-20.1.8/compiler-rt/lib/fuzzer/FuzzerCorpus.h#L303-L334)的選擇策略不等於簡單隨機遍歷取樣；正式 native 工具的 sanitizer、coverage 特徵、cmp guidance 及 mutators 都可影響成果。本機沒有已裝 Clang/libFuzzer，本輪不安裝、不執行外部工具或程式碼。

[隔離合成 validator](../../experiments/model-based-command-traces/structured-fuzz-feedback.py)（`python experiments/model-based-command-traces/structured-fuzz-feedback.py`、[結果](../../experiments/model-based-command-traces/structured-fuzz-feedback-results.json)）：原創小型教育練習 JSON 設定（v1/v2、practice/quiz、quota、shuffle、entries），故意留下兩種語意錯誤：v2 shuffle 下接受重複ID、v2 quiz 忽略 quota 總分限制。用**獨立 set／sum oracle**判 checks，CPython3.12.16 `sys.settrace` 只記 target 相鄰行事件 arcs，與 native edge/feature coverage 不等同。每策略6固定 seeds×600次（含合法初始範例），兩次同輸出；另每個輸入重新檢查移除故意缺陷的正確版，與 oracle 全部一致。這不是外部程式安全 fuzz、正式產品問題率或通用生成器比較。

| 方法 | 3,600次中成功解析 | 每seed target line arc 範圍 | 6個seed中發現 quota／重複ID的次數 | 無新增arc的語意失敗次數 |
|---|---:|---:|---:|---:|
| 無結構隨機 ASCII | 14（含12個初始seed） | 19～20 | 0／0 | 0 |
| 固定seed byte變異 | 1,176 | 24～26 | 0／0 | 0 |
| byte變異＋新arc加入corpus | 970 | 23～24 | 0／0 | 0 |
| 結構變異固定seed | 3,600 | 28 | 3／0 | 4 |
| 結構變異＋新arc加入corpus | 3,600 | 28 | 5／0 | 7 |
| 事後補合法v2 shuffle高風險seed＋結構回饋 | 3,600 | 29 | 6／6 | 100 |

關鍵負向發現：此簡單 line-arc feedback 的 byte 變異甚至未優於固定seed，結構變異起初所有seed皆未觸發較深的 duplicate 缺陷；只有在確認 domain 缺口後補一組**本身合法**的高風險條件，6/6試次找到兩類錯誤（quota 34次、重複ID72次），其中100次沒有新arc。後者為事後有目的補充，不是盲 holdout 模型表現；第一見證及保持相同 oracle 原因的簡易縮減記於結果，不宣稱全域最短。所有 target 沒有重新拋出意外 crash，缺少語意 oracle 就會完全漏掉上述錯誤。兩實作都依賴同一 JSON parser，故這輪也不宣稱檢查 duplicate raw key、任意 schema 安全或 parser 正確性（見[格式契約](../data-reliability/schema-evolution-and-migration.md)）。

實務建議：固定有代表性的合法及非法 corpus、用覆蓋和業務分支找明顯未涉入的語意域，在高風險組合補合法種子、固定真反例和已知裁決；每個輸入按獨立結果或性質驗證，不能靠 coverage 成長當正確性報告。對正式規格與交易優先[明確權威結果](../data-reliability/atomic-command-persistence.md)，對組合覆蓋及狀態序列採合適模型；小型針對性定點反例可能比盲跑一百萬更省成本。
