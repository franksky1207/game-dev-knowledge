# 預測校準、選擇性輸出與保形覆蓋

### 分數排序不等於可信機率，可信機率不等於肯定答案

OCR、檢索、分類、生成內容審查與學習狀態估計的 score 或 confidence 可能只是排序/模型內部分數，不具機率語意。分類校準指在輸出機率為 p 的適用資料母體中，相應事件的長期頻率約為 p，而非該單一輸出必然正確。多分類 top-label calibration 與 classwise calibration 亦不等同。須先定義實際事件（例如公式**完整結構**正確，不只是文字字元）、結果來源、模型與資料版本。

評估應將排序/區辨力（如 ROC-AUC）、機率誤差（Brier、log loss）、校準曲線和不確定性、拒答覆蓋率與已接受項目錯率、實際業務代價分開。分箱校準受 bins 與樣本影響，空 bin 不應當正確。Brier 同時反映校準和區辨能力，不能僅用低 Brier 判斷校準較好。

可採保序校準或 sigmoid/temperature scaling 等，但需以**與模型訓練及最終驗收不混用的代表性校準資料**，測新版本/情境及校對失敗群；嚴格單調變換在同一二元資料集可保留排序，保序迴歸可能產生 ties，分類閾值處理會改變接受範圍。多類別正規化後的排序不能直接套用二元推論。

### 拒答（selective prediction）不能只調高分數閾值

合適策略是回傳可候選項目並允許「未定、需校對」，依實際風險容忍度、核驗成本和結果錯誤類型設置門檻，在獨立資料檢驗 risk–coverage 曲線：
- coverage = 接受比例；
- selective risk = 接受項目內的失誤比例或實際指定損失。
拒絕者不可從分母消失後直接宣稱整體效能；未接受時 selective risk 未定義，不是零錯誤。需檢查是否特定合法內容、罕見題型或合理使用者群體被過度拒答；資料不足需標註而非把未知化為可接受。

### 保形預測（conformal prediction）有條件的邊際保證

在獨立訓練後、校準與新樣本可交換的標準 split conformal 形式，取 n 個校準非符合度分數的第 k=ceil((n+1)(1−α)) 小者作閾值（k>n 時使用無窮閾值的保守處理），接受非符合度≤閾值的候選形成集合；通常保證新樣本的**邊際**覆蓋至少1−α，連 ties 的處理方式一併定義。這是針對新樣本抽取與校準集的重複頻率，不是指定任一樣本的正確機率，也不保證每個題型／群體、每個時間區段或上線後分布移轉仍滿足。
- 分類預測集合可能多個候選、空集或全類別，須適當顯示/處理；全集覆蓋很好卻幾乎無選擇價值，故同時報集合大小、覆蓋與工作成本。
- 時序飄移、同一作者大量重複、近似題目/使用者跨資料集洩漏、資料挑選及事後策略變更可能破壞校準/交換性；群體條件覆蓋需要額外設計、足夠資料或相應假設，不能由整體保證直接推演。

### 自製精確反例和實際工具

[隔離實驗](../../experiments/calibration-and-coverage/README.md)（全部人造，未使用真實學生、玩家或OCR練習資料）：

| 情境 | 實測／精確結果 |
|---|---|
| 兩群各100筆皆預測0.8，真頻率0.95與0.65 | 整體精確同分群校準誤差0，分群各0.15；sklearn校準曲線吻合 |
| 常數0.5校準完美 vs 區辨型0.2/0.8、真0.1/0.9 | Brier 0.25 vs 0.1，而同分群校準誤差0 vs 0.1 |
| 對二元分數 p→p² | 實測 AUC 都0.9，不能從AUC判校準；保序校準4例實測兩分數可合併為0.5 |
| 兩群相同大小，score0.7真正確90%，score0.95真正確70% | 全部接受錯20%；閾值0.8接受一半，錯30%；全拒時錯率未定義 |
| 合成20筆（18普通、2稀有），每次等可能留出1筆、其餘19筆校準，90% marginal split conformal | 校準19筆取第18，整體90%，普通類別100%，稀有類別0%；移轉至21的測試分數0% |

上述 conformal 固定20筆帶事前類別與非符合度的合成紀錄，均勻輪流留出的情境讓交換性可獨立枚舉；稀有類別剛好皆為大誤差，由建模構造，不是對現實少數群體推論。19筆校準要99%覆蓋時 k=20>19，不能硬取最後一筆仍聲稱有限樣本標準保證。此反例只驗證分位數原理，未建立實際預測器、覆蓋區間或應用採用判準。

來源與範圍：
- [Guo 等人 2017 ICML 原論文](https://proceedings.mlr.press/v70/guo17a.html)（神經網路校準與 temperature scaling）；[Geifman & El-Yaniv 2019 ICML](https://proceedings.mlr.press/v97/geifman19a.html)（reject option 與 risk–coverage）；[Angelopoulos & Bates 教學論文](https://arxiv.org/abs/2107.07511)（split conformal及有限樣本覆蓋假設）。只讀研究方法，未下載其資料或模型、未重跑論文。
- 實際本機 sklearn1.8.0（BSD-3-Clause），[固定版本源碼](https://github.com/scikit-learn/scikit-learn/tree/1.8.0/sklearn)；讀本機 `calibration.py` 的 `calibration_curve`：quantile/uniform分箱、正類計數與機率平均，空bin不輸出。讀 `isotonic.py` 的 `_build_y`：同X合併、加權保序迴歸與重複區段處理。實際執行 calibration_curve/Brier/AUC/IsotonicRegression，其餘 Fraction 原例。可參考[官方校準文件](https://scikit-learn.org/stable/modules/calibration.html)，線上 stable 不冒充本機同版。


應用連結：[辨識](../document-publishing/recognition-verification.md)、[學習歷程](../education-learning/knowledge-tracing.md)、[檢索](../information-retrieval/lexical-retrieval.md)。
