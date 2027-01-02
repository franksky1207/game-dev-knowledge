# 校準、拒答與保形覆蓋反例

以現成本機 Python3.12、scikit-learn1.8.0、numpy 執行 `python check.py`，終端JSON保存為 `results.json`，重跑cmp一致。純自編合成資料。實際 sklearn calibration_curve、Brier、AUC、IsotonicRegression；精確有理數統計同分數群誤差、接受率、拒答錯率及非符合度次序統計。固定20筆帶類別紀錄，在交換性的均勻留出索引枚舉所有校準/測試分割；另自建不符合交換性的移轉例。

此結果展示校準、排序、風險覆蓋及 marginal coverage 的差異，不是採用某個模型/人群結果或教育/產品實地研究；合成資料沒有真實學生或敏感資料。未安裝任何套件、未實作通用 conformal predictor。

參考 [Guo et al. 2017](https://proceedings.mlr.press/v70/guo17a.html)、[SelectiveNet 2019](https://proceedings.mlr.press/v97/geifman19a.html)、[Angelopoulos & Bates](https://arxiv.org/abs/2107.07511)、[scikit-learn1.8.0源碼（BSD3）](https://github.com/scikit-learn/scikit-learn/tree/1.8.0/sklearn)。

[正式知識](../../knowledge/ai-engineering/calibration-and-coverage.md)。
