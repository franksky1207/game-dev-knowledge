# 離散最佳化：硬條件、見證、界限及多目標取捨

## 先確定要找的是可行、最佳還是合適的方案

排課、資源配置、關卡設計、產品任務排序和運算預算都可能是離散最佳化。先明確定義變數、真實單位、依存規則、合法集合、硬條件、柔性目標以及使用者價值。若只需找到合法解，就不必求最大綜合分數；如果不可違反條件，應是constraint而非負權重懲罰（否則其他高分可能把違規抵消）。若使用者未同意加權模型，將有意義的多個非支配選項與其取捨保留，不暗中以單一綜合指標代替裁決。

可行解附見證：精確變數、每項硬約束、實際目標值與可重播的原始合法行動；最佳性還需要獨立的下/上界證明或可信求解器的狀態與條件。找到目標很高的方案不是證明沒有更好；求解逾時未找到不是證明無解。可驗證的最小證明常比再跑大量近似更節省成本。

## 整數約束模型的實作與邊界

[OR-Tools v9.14 固定快照0d60e8a](https://github.com/google/or-tools/tree/0d60e8afe450ec817f510aae965ab8898310cb41)，Apache-2.0（[LICENSE](https://github.com/google/or-tools/blob/0d60e8afe450ec817f510aae965ab8898310cb41/LICENSE)）；2027-01-02 查閱 [cp_model.proto](https://github.com/google/or-tools/blob/0d60e8afe450ec817f510aae965ab8898310cb41/ortools/sat/cp_model.proto) 710起狀態列舉、761起 objective_value/best_objective_bound、688起 assumptions、794起 sufficient_assumptions_for_infeasibility；[官方CP-SAT說明](https://developers.google.com/optimization/cp/cp_solver)、[時間及方案限制](https://developers.google.com/optimization/cp/cp_tasks)。CP-SAT的約束需整數，若精確分數以共同分母化為整數可保持等價；若使用浮點四捨五入、巨大LCM或超出整數範圍，可能改變合法集合或導致模型無效，應核對原始條件。官方狀態包含OPTIMAL、FEASIBLE、INFEASIBLE、MODEL_INVALID、UNKNOWN等；有界時間下保留最佳可行見證與合法界限，不把FEASIBLE當OPTIMAL。版本、gap限制、沒有目標的可行求解及狀態語義都需具體核對。Assumptions回傳的是使不可行的一組足夠假設，不保證是最小衝突；應再用原模型核對並縮減。此輪讀取API契約與proto未安裝或執行OR-Tools。

自行推導一種易核對的下界：若每個行動的非負產出向量為 $a_j$，要求達成門檻 $b$，找非負 $\lambda$ 使所有 $\lambda^\top a_j\le1$，則任一合法的n步方案必滿足 $n\ge\lceil\lambda^\top b\rceil$。若某合法見證達此界，便證明最少步數；未達只表示該界未夠緊。若有負向效果、解鎖相依或額外限制，不能直接使用不適用的放鬆界；仍可在明確較寬鬆的模型求合法界，但不冒充可執行方案。

## 多目標不等於加權平均

當成本越低、效益越高，一個方案若有另一合法方案成本不高且效益不低、至少一項嚴格更好，便受到支配。Pareto 前緣是所有未被支配的目標向量。加權和對連續凸問題可為有效方法，但離散或非凸前緣會漏掉unsupported解，而且單位與權重本身代表偏好。對兩個目標可把成本逐一限制在合理ε預算內、最大化效益，並以更低成本作同值tie-break；有限整數預算枚舉及去重能得到完整前緣。巨大範圍或多目標則考慮跳至下一有效門檻、branch-and-bound或代表性 front，明確是近似或精確，不求無價值的一長串同質方案。

來源：[Bérubé、Gendreau、Potvin 2009](https://doi.org/10.1016/j.ejor.2007.12.014)兩整數目標的精確ε-constraint方法與實作成本；[Mavrotas 2009](https://dspace.lib.ntua.gr/xmlui/handle/123456789/19533?show=full)augmented方法處理弱Pareto解、冗餘迭代及互動決策。查閱原始論文摘要及原始入口，未重跑論文、未複製圖表或實際運用其求解器；授權依出版頁。

## 本庫精確小模型

[離散方案與界限實驗](../../experiments/pareto-constraints/README.md)用原創有限合成資料，對0–1選擇、必要前置、互斥、預算上限，全面列可行見證後比較真正未被支配向量及ε-constraint。刻意設A(0,0), B(3,2), C(4,4), D(5,2)（cost, benefit）；B不受支配，但max benefit−λ·cost 中B要勝A需λ≤2/3、勝C需λ≥2，故任意非負權重均無法讓B最佳。另有51個合法功能組合的模型共7個前緣向量，其中(2,3)、(5,8)、(8,13)無法由線性權重支持，逐預算解精確保留全部。這是**合成價值指標**，不是評估實際功能品質的數值公式。

在產出(3,0)、(0,3)、(2,2)的步數模型中，目標(7,7)有4步(2,2)的可行見證並達下界4；目標(12,0)同一界只能證明至少3、實際小枚舉確認4。較弱下界不能當最佳性證明。實驗均採有理數／整數，不重做既有正式求解器。

實務導入：先用小模型獨立枚舉或數學證明交叉核對，輸出實際見證、邊界／例外，視需要才用成熟求解器求大模型。將計算最適與產品設計／體驗取捨分開；參考[敏感度與配對比較](sensitivity-and-comparison.md)、[模型式回歸](../ai-engineering/model-based-regression.md)、[多維品質證據](../ai-engineering/multi-perspective-quality.md)。
