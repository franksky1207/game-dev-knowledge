# 測試的辨識力：破壞實作、變形關係與獨立答案

測試通過不等於規格已被檢查。當 AI 同時產生功能與測試，兩者可能照抄同一錯誤；要區分測試有執行、能偵測錯誤、結果可獨立證明三件事。[狀態模型驗收](model-based-regression.md)解決操作序列與故障重播，本主題進一步處理 oracle 本身的信任與成本。

## 先確立可觀測契約，再用小型破壞反證

- **Mutation testing（突變測試）** 是在隔離副本中一次導入已知改動，檢查原測試是否能拒絕不符合規格的結果。例如邊界比較符號、略過驗證、錯誤扣款、重複記帳、空結果或錯排序。先確認正常版本通過；只有真的驗到規格不成立的變體才算辨識成功。不應將執行環境壞掉、語法無效、逾時及未執行統統記為抓到產品缺陷。
- 存活突變有不同意義：未執行到變動、執行了但缺檢查、不在正式觀測範圍，或與原實作在合法輸入域完全等價。不要把等價變體強行消滅（可能反而把測試綁死實作）；若無法證明等價則保留「未釐清」。少量高價值缺口比大量低價值變體更值得修。
- 產生器、資料、oracle、故障邊界與變體都應固定版本。測試本身刻意破壞時，切勿同步修改 oracle。報各類結果、有效分母與資源成本；本輪目的是測驗收品質，不代表維護專案實際發現了同數量缺陷。
- 預設局部變更範圍與高風險權威，選相關測試；更新或失敗若涉及共用契約再擴大，不照著分數指標跑整庫、不因未跑突變測試就直接否定一切其他驗收。

**工具實碼及實證來源（2027-01-03）：** Java/JVM [PIT](https://pitest.org/quickstart/basic_concepts/) 以 bytecode 更動並從既有覆蓋／時間資訊選擇測試，分開報存活、未覆蓋與執行錯誤。實際唯讀核對 [master 47084a2 的 Mutator.java](https://github.com/hcoles/pitest/blob/47084a2eff1b32a161d2eecf3c444685edea1d96/pitest/src/main/java/org/pitest/mutationtest/engine/gregor/config/Mutator.java)，以 ServiceLoader 載入 mutator factory/group，預設包含比較邊界、條件反轉、算術、呼叫移除、遞增及真假／空值等回傳類別；固定 [Apache-2.0 LICENSE](https://github.com/hcoles/pitest/blob/47084a2eff1b32a161d2eecf3c444685edea1d96/LICENSE.txt) 已讀。未安裝或執行 PIT。Petrovic 等 [Practical Mutation Testing at Scale: A view from Google](https://research.google/pubs/practical-mutation-testing-at-scale-a-view-from-google/)（2021，官方論文頁）支持依 diff 增量變體、過濾不相關及重複變體、依歷史辨識力選擇；[MuRS](https://research.google/pubs/murs-suppressing-and-ranking-mutants-with-identifiertemplates/)（ESEC/FSE 2023）研究由歷史模式學習排序與抑制，不能將特定企業負載或歷史開發者偏好當成其他產品的必然真值。

再核對同一 PIT commit 的 [DetectionStatus.java L22–75](https://github.com/hcoles/pitest/blob/47084a2eff1b32a161d2eecf3c444685edea1d96/pitest/src/main/java/org/pitest/mutationtest/DetectionStatus.java#L22-L75)，程式的 isDetected 為 true 包含 KILLED、TIMED_OUT、NON_VIABLE、MEMORY_ERROR、RUN_ERROR、EQUIVALENT；註解也明示若干狀態的偵測含意有歧義、等價按規則處理為 detected。[命令列報告門檻](https://github.com/hcoles/pitest/blob/47084a2eff1b32a161d2eecf3c444685edea1d96/pitest-command-line/src/main/java/org/pitest/mutationtest/commandline/MutationCoverageReport.java#L48-L92)分別處理 line coverage、test strength、mutation score，不能視為同一指標；[DefaultCoverageGenerator.java](https://github.com/hcoles/pitest/blob/47084a2eff1b32a161d2eecf3c444685edea1d96/pitest-entry/src/main/java/org/pitest/coverage/execute/DefaultCoverageGenerator.java#L120-L139)正常流程檢 coverage suite 的 allTestsGreen，失敗拒絕。這是實碼確認非實際 PIT 運行。採用報告時讀原始類別／具體失敗，不將 detected 布林直接當「業務 oracle 成功抓錯」或把全部 error 當通過。其 [設計筆記](https://github.com/hcoles/pitest/blob/47084a2eff1b32a161d2eecf3c444685edea1d96/so_you_want_to_build_mutation_testing_system.md)還提到 coverage-based selection 對 static initializer 只看首先載入的測試可能不足；這與[變更影響選測](changed-impact-testing.md)的依賴證據邊界一致。

## 變形關係結合獨立答案：不用重算一切，但也不能只求一致

對運算、資料轉換及業務流程，若所有預期答案成本過高，可使用 metamorphic relations（MR）。在明確前提下，把合法輸入變形成另個輸入；兩次輸出應保持必要關係。例如排序的輸入排列不應改變已裁決排序結果（若同鍵穩定次序屬契約，先限定唯一鍵）；同一有效命令重送的業務事件不應重複結算（必須維持原 ID、內容、權威版本，不能把新交易當重送）；批次區間拆分不改變覆蓋集合；檢視樣式改變不應影響存檔權威。

一個 MR 不成立，可能是程式錯，也可能是關係前提錯。正確的重疊區間聯集長度並不等於各長度直接相加。也不是一致就一定對：永遠回傳空集合可通過許多變形關係。以獨立、簡化且不同算法的小規模絕對答案（anchor）固定基本語意，比照抄大型實作更有價值；大尺度另用關係驗收。亦可在大輸入只抽取能獨立核對的證據切片，但不能因此宣稱整體正確。

[Chen 等：A metamorphic testing approach for event sequences](https://doi.org/10.1371/journal.pone.0212476)（PLOS ONE, 2019-02-19，CC BY）將業務流程表示為事件序列並組合多個關係，案例差異顯著：作者報一例系統級只抓到 39.23% 變體，個別細粒度／某些類型更高。對應不同路徑及輸入輸出關係的策略值得採用，但關係組合、領域前提與成本仍是限制；不可把 mutation score 當真實缺陷百分比。[Segura 等綜述](https://eprints.whiterose.ac.uk/id/eprint/110335/)（IEEE TSE DOI 10.1109/TSE.2016.2532875，作者版，僅摘要與公開版本資料）為廣泛 oracle 問題的延伸入口。僅保存研究提煉、來源定位，不轉載論文、題庫或外部程式。

## 可重現反例：190 個半開整數區間案例

[原創 Python 隔離實驗](../../experiments/oracle-mutation/README.md)比較十種故意錯誤與一種可證明等價的變體。問題為把合法區間整理成互不相接的最大覆蓋區間，並回傳聯集長度；排序後合併是被測算法，獨立答案則枚舉每個小域整數格並重建連續區段。

| 驗收方式 | 抓到刻意錯誤／10 |
|---|---:|
| 單案例，只檢長度非負 | 0 |
| 形狀、長度自洽 | 4 |
| 3 個獨立答案 | 6 |
| 6 個變形關係 | 8 |
| 變形關係＋形狀 | 9 |
| 變形關係＋形狀＋獨立答案 | 10 |
| 每個小案例直接比對獨立答案 | 10 |

錯誤的空集合回傳仍通過形狀與所有變形關係，只有絕對非空正例抓到；長度加倍符合六種 MR，卻不符區間自身長度。先去除重複區間再排序合併是可證明等價行為，正確地通過全部檢查。這是人工選擇的合成變體，不是自動生成所有可能錯誤、不代表其它域的 100% 缺陷偵測率；亦沒有量測覆蓋率或宣稱快速通過等於真實產品品質。

進一步**改變合法域與觀測契約**：在 signed [−2,2] 與 nonnegative [0,4] 各 5 個端點所成 15 種合法區間，完整列舉長度 0–3 的有序序列，各 3,616 組，共7,232組。不僅用整數格重建 oracle，另以非空子集合的交集長度容斥和（奇數加、偶數減）獨立計算聯集長度，兩者全相符。這是小域窮舉，有證據界線，不代表無界輸入證明。原版及可證明等價去重的兩種檢查均無反例。

| 變體 | signed 合約違反：完整區間／只觀測長度 | nonnegative 合約違反：完整區間／只觀測長度 |
|---|---:|---:|
| 忽略負端點區間 | 3,031／3,031 | 0／0 |
| 不合併相接區間 | 566／0 | 566／0 |
| 保留零長度區間 | 927／0 | 927／0 |
| 所有輸出區間平移1 | 3,460／0 | 3,460／0 |
| 真等價去重 | 0／0 | 0／0 |

這說明突變的「等價／可辨識」依賴**合法輸入域和可觀測規格**。非負定義時忽略負區間的行為不可達；只要求長度時相接不合併、保留空區間或位移不是 observable failure，卻會破壞需要實際幾何位置及標準化輸出的正式契約。不能在測試設計階段為了提升分數任意擴充無關非法資料，也不能因只測長度就宣稱幾何已驗。容斥法成本對輸入長度呈指數增加，只適合本輪小域 oracle，正式大集合不應為重現此精確比較任意耗費資源。

另外以既有10個人工錯變體做**事後切分的最小選測反例**：只讓選擇器看到5種訓練變體（inclusive、nested、no-touch、skip-sort、drop-negative），成本代理為 assertion 次數、不是實際毫秒。從 anchor、shape、6 個 MR 組合窮舉，找出覆蓋5/5的最低檢查數：anchor＋shuffle＋split，383次，相對候選全組1,333次。但其餘5種保留變體只抓4/5，漏了「保留零長區間」。這是同一已知資料事後切分，**非預先封存的獨立未知缺陷評估**，只證明以已知 mutants 做 set cover 容易只適合該組。實際可用該方法找重複測例／優先執行關鍵檢查，但不可為了數量砍掉語意必要或不同風險的驗收。未見新錯誤、真實流程、版本變化仍有價值。

### 真正查詢 refactor：以三值邏輯及 bag 守恆取代大量固定答案

SQL 條件為 TRUE、FALSE、NULL（UNKNOWN），合法 partition 是 p、NOT p、p IS NULL 三份；無順序需求、無跨分組 LIMIT/DISTINCT 等改變語意時，原始結果可由三分區的 UNION ALL 還原。若欄位含重複，應比較多重集合（bag）的每列及出現次數，而非只比筆數、set 或表面排序；需穩定順序時另測正式 ORDER BY/tie-break 規則。COUNT(p) 計非NULL而不是 true-count；空輸入 SUM 與 COUNT 的回傳也不同。先固定 SQL dialect、資料型別、NULL、collation、aggregation semantics，再做資訊查詢、報表、排行榜、批次更新的重構回歸；先用小型完整穩定答案和 invariant，再補必要較大場景，不用所有正式內容跑一輪固定期望值。公式以 [SQLite SELECT](https://sqlite.org/lang_select.html) 為本 SQL dialect 依據。

**成熟來源（2027-01-03）**：Rigger、Su [Finding Bugs in Database Systems via Query Partitioning](https://www.manuelrigger.at/preprints/TLP.pdf)（OOPSLA 2020，DOI 10.1145/3428279，作者原論文）；[NoREC](https://arxiv.org/abs/2007.08292)（2020）比較等價的計數路徑；[SQLancer](https://github.com/sqlancer/sqlancer/tree/a513c87781ed879e5aae6bc78f8b6c6056bd7a99) main 固定 a513c87，pom 2.0.0，[MIT LICENSE](https://github.com/sqlancer/sqlancer/blob/a513c87781ed879e5aae6bc78f8b6c6056bd7a99/LICENSE.md)實讀。精查 [TLPWhereOracle.java L155–194](https://github.com/sqlancer/sqlancer/blob/a513c87781ed879e5aae6bc78f8b6c6056bd7a99/src/sqlancer/common/oracle/TLPWhereOracle.java#L155-L194)生成三個 predicate variant、保留 reproducer，[NoRECOracle.java L121–154](https://github.com/sqlancer/sqlancer/blob/a513c87781ed879e5aae6bc78f8b6c6056bd7a99/src/sqlancer/common/oracle/NoRECOracle.java#L121-L154)以不同查詢取得並比較 counts。值得注意 [ComparatorHelper.java L60–66、89–112](https://github.com/sqlancer/sqlancer/blob/a513c87781ed879e5aae6bc78f8b6c6056bd7a99/src/sqlancer/ComparatorHelper.java#L89-L112)此路徑採第一欄字串、基數加 HashSet 相等（可設只驗基數），會缺少多重集合的精確 multiplicity；並非所有 SQLancer oracle 都採這種檢查，也未對其實際執行報缺陷。**成熟工具仍需核對自身產品契約，不能直接拿它的比較方法證明業務資料完全等價。**

[真 SQLite 3.55.0 原創小實驗](../../experiments/query-invariant/README.md)8組資料（含空表）、5個確定 predicate，共40組。三邏輯分區 bag、獨立 Python 三值 oracle、WHERE count vs CASE sum、forced index vs table-scan explain plan（40組實際計畫不同）及 SELECT/UPDATE RETURNING id 回滾都40/40相符。刻意省略 NULL 分區32/40錯、把 UNION ALL 改 UNION 35/40錯、COUNT(predicate)錯28/40。另兩真 SQL 結果 [a,a,b] vs [a,b,b] 同基數同 distinct set 但 bag 不同。此為刻意錯誤的查詢變形、非 SQLite 或 SQLancer bug report；未執行外部框架，不驗所有 SQL dialect、空值／浮點、非確定函式、聚合、窗口、並行更新或大規模DB引擎效能。

應用建議：先把必要語意轉化為少量獨立答案及高辨識關係，再以故意錯誤檢查檢查器。對 UI 美感、聲音、玩家感受、現實裝置及不可逆交易，仍需真實驗證及獨立證據，[跨維品質](multi-perspective-quality.md)與[代理驗收證據](agent-task-evidence.md)不可省略。
