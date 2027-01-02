# 聚群與重複觀測的推論單位

現成本機 Python3.12、SciPy1.17.0、NumPy2.3.5；`python check.py` 輸出 `results.json`，重跑cmp一致。合成X=U+E群效應±2、殘差±1。解析計算不同群數/組內測次均數方差；3群×2筆用512獨立符號場景精確枚舉比對。

合成8群×20筆的同一個平衡實現（每群10筆−1及+1殘差），比較行級與整群均值 bootstrap；另8個配對A/B觀測比較paired true/false。各4096次fixed seed百分位重抽樣，非母體覆蓋驗證，無真實性能或學生資料。小群數、不同群大小、交叉依賴、時間序列及其他估計量不在本例支持範圍。

來源：[Hurlbert1984](https://doi.org/10.2307/1942661)、[Kish公式模型說明 StatisticsCanada1999](https://www150.statcan.gc.ca/n1/en/pub/12-001-x/1999001/article/4718-eng.pdf)、[Cameron/Miller2015](https://escholarship.org/uc/item/1jq5d0pq)、[SciPy v1.17.0 resampling](https://github.com/scipy/scipy/blob/v1.17.0/scipy/stats/_resampling.py)。
