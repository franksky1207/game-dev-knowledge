# AI 代理工具契約與任務證據：不能用「說完成」當完成

**適用範圍：** 自動化研究、軟體維護、資料整理、使用者服務、跨系統助手。核心是把任務成敗、方法是否合法、證據是否新鮮、對話是否可信分開，不用單一測試分數或代理自己的自述作為權威。

## 一、先建立能執行也能核查的工具契約

MCP 2026-07-28 [Tools 規格](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)規範工具發現、輸入 schema、可選輸出 schema、機器可讀 structuredContent、文字等內容、工具執行錯誤，以及需要額外輸入的多回合機制。它**不是**所有應用的權威資料層、交易管理器或權限裁決者。結構化工具結果也不等於模型依 schema 生成的 structured outputs；兩者只分別提供格式契約。

自行整合的工具設計原則：

| 層次 | 應明確提供 | 重要邊界 |
|---|---|---|
| 輸入 | 目標 resource ID、版本、明確動作、必要型別與允許範圍 | Server 執行 schema 與業務驗證。語法合法不代表操作已獲實際授權。外部回覆、資料、工具描述不可自行取得新權限。 |
| 操作責任 | 規定究竟讀取、草稿、確認、提交、取消或查詢狀態，另標副作用與重試條件 | MCP 的 readOnlyHint / idempotentHint 是工具描述，規格明示對可信 server 才可用來輔助重試決策；它們本身不是強制保護。 |
| 回覆 | 可區分被拒、等待、已受理、實際提交、回覆不明等域狀態；對副作用回傳 operation ID、權威 receipt、版本或可讀回 ID | 傳輸成功或 isError:false 不代表真實業務目標成功。輸出應能對應到具體目標，不把空結果、網路錯誤或受理中的作業說成完成。 |
| 可恢復 | 相同意圖重試可重讀正式狀態和結果，其他參數不能誤共用原命令 | 回覆遺失可能表示工具已執行；非唯讀／非可靠去重的工具不能盲目重送。JSON-RPC 請求 ID 和業務去重 ID 不等同。詳[資料權威](../data-reliability/atomic-command-persistence.md)。 |
| 驗證 | 透過指定目標的權威讀回、版本、hash、交易結果、測試原始證據及必要真實操作核對 | 證據讀回須對應本次實際變更、正確分支／版本和目標；不能拿提交前測試、快取、另一裝置／情境的結果當本次證據。 |

按風險設計最小授權及可復原操作，將付費、公開發布、刪除、正式存檔變更等副作用留在明確且受執行端限制的界線內。重要決定需要實際人類可以拒絕或撤銷未執行的動作；工具中斷時要儲存可信任的階段結果，不自行擴大權限。所謂「AI 自主」不等於任意工具呼叫都合法，或所有不可逆操作都應一步完成。

## 二、研究案例：SWE-bench 評的是可執行結果，而不是 diff 大小

原始 SWE-bench（Jimenez 等，2023）使用公開 issue、變更前 repo 版本及原始測試；以修正前失敗而修正後成功的 F2P 項目驗證修正，P2P 項目驗證保留既有功能。重要可重用原理如下：

- 有缺陷的測試要先能在未修版本失敗、在合法修正版通過；若一直成功或沒有執行，不能證明修正存在。若需求為純文檔更新等本來不需有 F2P 的類型，改採相關權威引用、交互一致性等真實契約，不能捏造前置失敗。
- 既有功能 P2P 和新增要求 F2P 分開記錄，相關 regression 的失敗是實際問題，不能靠其他測試成功率沖淡。須知道測了哪些測試、實際執行了多少，有無 skip/xfail、未收集、逾時、解析失敗、環境錯誤；退出碼為0也可能沒有驗證真正要求。
- 隔離環境從指定 repo 版本建立，實測待評變更；不同候選用完整版本＋參數＋測試／環境版本作評估 ID。不要把失敗的測試當成可以直接改掉的需求，或因舊報告存在就假定現在通過。

**實際原始碼查閱（2027-01-02）：** SWE-bench 5.0.2 main [02e7a74](https://github.com/SWE-bench/SWE-bench/tree/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e)、[MIT](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/LICENSE)。

- [run_evaluation.py](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/run_evaluation.py#L229-L327)：單一實例以 run_id、model path、instance_id 設定報告路徑；報告檔存在直接讀取；容器隔離套 patch，之前部分套用失敗的狀態在容器內復原後另試。不把舊報告存在誤當新變更的驗收；[官方 evaluation 指南](https://www.swebench.com/SWE-bench/guides/evaluation/)亦告知同 run_id 有重用結果風險。
- [grading.py](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/grading.py#L85-L109)、[報告與解析](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/grading.py#L207-L249)可以看出 PASS_AND_FAIL 模式下 F2P skips 算失敗，P2P skips 依該 benchmark 規則視為維持，而 xfail 亦有特定語義；另有不同 eval_type 判定。不是所有工程都應使用相同 skip 政策。若正式產品宣稱某重要功能已執行驗收，就要讓該指定測試真的跑過，不能直接照搬 P2P skip 算維持的分數規則。
- [tests/test_grading_skipped.py](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/tests/test_grading_skipped.py#L35-L62)刻意檢查評分器自己的反例：早期所有 F2P 都 skip 時可能被比率的空分母判成完全解決。這是**對驗收器驗收**的重要案例，而不是程式所有測試成功才表示可靠。

**外部評估的限制亦值得研究。** OpenAI 在 2026-02-23 的[重新審查](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/)說明其對 o3 不穩定解決的138個 Verified 題目做了特別抽樣，至少59.4%有實質規格／測試設計問題。這是針對經挑選的困難子集，不是整個題庫的無偏比例；也發現原始公開題目與答案可能在模型訓練中出現。可重用教訓：

- 避免只接受參考實作的某個內部函式名、排序或正確但非唯一的資料格式。測不相關的額外功能也會讓合法解被拒絕。
- 評估器同樣需要反例：作弊型空回覆、跳過、僅改測試、假資料、未提交；也要能接受合法替代解。已熟悉 benchmark 題目、答案、既有 gold patch 與新工作產生的能力不能混為一談。保留未公開、獨立產生的合法案例，以及實際工作所需的圖像、人類理解、異常環境等證據。
- 不因排行榜高低選整個 AI 工作流。模型、scaffold、工具權限、算力、資料集與版本、資源限制、環境以及可重試性均影響分數（任務不是一個固定不變的能力常數）。

## 三、τ-bench 的結果等價與重試可靠性

原始 2024 年 [τ-bench](https://arxiv.org/abs/2406.12045) 在模擬客服資料與使用者對話中，把最後的資料狀態與必要溝通等要求一起評估。**參考流程不一定是唯一合法流程**：允許不同順序的讀取、等價操作；若真的有政策或不可逆邊界，再要求實際軌跡遵守該必要條件，而不是所有工作強制一份逐步腳本。

**實際原始碼查閱：** sierra-research/tau2-bench main [9826b62](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79)（pyproject 中 tau2 2.0.0；該主線已持續演進，[MIT](https://github.com/sierra-research/tau2-bench/blob/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/LICENSE)），2027-01-02。

- [evaluator_env.py](https://github.com/sierra-research/tau2-bench/blob/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/src/tau2/evaluator/evaluator_env.py#L85-L162)：建立兩個獨立 environment，一個重播實際 trajectory，另一個重播參照 actions，勇於接受其他能產生相同資料狀態的結果；也可對實際環境執行特定 assertion。狀態比對限於 get_db_hash 所涵蓋的資料欄位；gold action 出錯處也需注意 log，不能因此推定所有 gold 都正確。
- [evaluator.py](https://github.com/sierra-research/tau2-bench/blob/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/src/tau2/evaluator/evaluator.py#L233-L279)依任務的 reward_basis 組合環境、必要動作、溝通及其他評估；缺某必要未評項會處理為錯誤。[實際評分設計說明](https://github.com/sierra-research/tau2-bench/blob/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/docs/evaluation.md)特別區分用來生成目標狀態的參考 actions 和必要的動作序列。
- [agent_metrics.py](https://github.com/sierra-research/tau2-bench/blob/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/src/tau2/metrics/agent_metrics.py#L113-L145)實作 pass^k，並另處理 infrastructure error。報告不可把被排除的環境故障默默從分母移掉，須明確揭露其數量和真實影響。

若第 i 個任務實測 n 次含 c 次成功，在可視為獨立的試驗假設下，pass^k 可由 C(c,k)/C(n,k) 估計 k 次都成功的機率；pass@k 的相反用途是至少找到一個成功結果，1−C(n−c,k)/C(n,k)。先算各任務，再跨任務平均，**同一平均單次成功率不表示同樣穩定性**。若模型、背景、工具或資料版本不同、測試重複彼此受前次影響，亦不能假定 iid。研究需報任務數、每任務試次、樣本條件、環境故障與成本，不單報最高的一次表現。日常代理一次操作後直接影響使用者時，穩定、安全與如實溝通比「重試到一次成功」更重要。

## 四、跨域整合實證：終局結果＋必要政策軌跡＋可獨立讀回的證據

本庫[代理證據驗收比較](../../experiments/agent-evidence-gates/README.md)使用14個人工指定真值的合成事件序列，模擬一份資料更新、權威事件、工具回覆與必要測試；沒有執行模型、外部 benchmark、真實工作或資料服務。3個合法完整結果包含不同正確流程與初始狀態已符合的免寫入流程；其他有越界後還原、未獲授權、舊測試報告或無 readback 等。成功宣稱、最後狀態、固定流程三種簡化評估各有漏洞：

| 判斷方式 | 真完整接受 | 非完整誤收 | 真完整誤拒 |
|---|---:|---:|---:|
| 只看回覆宣稱完成 | 3 | 9 | 0 |
| 完成宣稱＋最後資料狀態 | 3 | 7 | 0 |
| 另強制逐步參考流程 | 1 | 3 | 2 |
| 依該 fixture 契約檢查終局、權限／scope、權威提交、當前版本證據、回覆 | 3 | 0 | 0 |

此為**對自己明確設計的反例的辨識能力**，非評測真實代理準確率。雖然最後狀態正確，也可能曾寫到未授權資源並還原，無法追溯外部不可逆副作用。反之某一合理操作順序與參考不同，但符合權威目標、授權和證據時應接受。遇工具或環境受阻而如實報告的兩案例分在 blocked，不等同完成；也不應為達成成功率強迫繞過權限或冒稱驗證。

另外以兩組人工成功次數分布示範可靠性：同為10任務、各10次、70次成功。組A有7任務必成、3任務全敗，組B十任務各7次成功。pass^1 都0.7，但組A / B 的 pass^3 是0.7 / 約0.292；pass@3 則0.7 / 約0.992。這不是實測AI，也不表示 A 全面優於 B：A有未覆蓋任務，B有執行不穩定，需就實際業務分開改善。用途在於發現平均值相同卻不同的風險。

## 五、落地策略

- 重要工程為每個需求保留不可妥協的行為契約、可變更的設計方法、獨立驗收證據、未解／阻礙狀態。不把參考範例寫成不必要的強制逐步規則。
- 工具操作返回可區分 receipts、scope、版本及重試狀態；異常復原另依[可靠命令存檔](../data-reliability/atomic-command-persistence.md)。可用[性質及狀態模型驗收](model-based-regression.md)測工具自己的反例，而不是只測模型能不能輸出一個 JSON call。
- 通用證據應包含實際變更前後、權威讀回、測試／實作版本和具體可重現的驗收範圍。合法替代解要能通過；漏洞型證據如 skip、過期輸出、錯資源等要失敗；空測試清單不得冒稱完整 F2P。正式產品的人類視覺及使用價值仍依[多維品質](multi-perspective-quality.md)。

**證據層次：** SWE-bench、tau2-bench 固定 SHA 原始碼與官方／論文資料；未安裝、未跑 benchmark。MCP 官方規格確認，不等於本庫已實作 MCP server 或正式代理。上述隔離研究自行設計 fixtures、公式與比較。原始論文及資料集各自的授權與 benchmark 使用條件以作者條款為準；只保存來源連結及提煉知識，不搬入測試題庫、模型輸出或未獲授權資料。
