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

## 來源與確認層次（2027-01-02）

- Claessen & Hughes, 2000，[QuickCheck: A Lightweight Tool for Random Testing of Haskell Programs](https://research.chalmers.se/en/publication/155860)，原始論文／作者機構索引；只引用連結與方法，非重發布論文。
- fast-check 固定 SHA/MIT，以上精選原始碼及官方文檔；原始碼確認、未執行。
- Hypothesis 官方 Stateful tests、FoundationDB 8.0.1 [Simulation and Testing](https://apple.github.io/foundationdb/testing.html)、官方 Engineering 說明；外部專案方法描述，未在本庫執行。
- 本庫原創簡化實驗、固定種子和完整反例 trace；合成測試證據，不代表任何正式產品測過此套 oracle。


### 依改動風險選最有辨識力的驗收

驗收先辨識權威改變在哪一層，再組合必要證據，避免一套工具全包：純數值或資料轉換，先做[獨立答案、變形關係與故意錯誤](oracle-quality.md)；跨工作線與 API／舊新版本，先確認[消費者契約及實際權威](consumer-contract-versions.md)，不可把訊息相容當交易成功；非同步交易以本篇模型縮減故障序列，再以[真正持久化及切點](../data-reliability/atomic-command-persistence.md)查回；增量查詢、摘要或索引另檢查[事件投影、重播及時間窗口](../data-reliability/ordered-projection-replay.md)的 checkpoint 與源版本。最後以[變更影響圖](changed-impact-testing.md)和確實可再用的既有證據定位必要回歸；性能與資源比較採[對照、配對及量測層次](../performance-resources/paired-performance-regression.md)，不將單次波動當退化。人類使用品質、真機、自動化證據的限制與所有未驗條件仍需清楚標示。
