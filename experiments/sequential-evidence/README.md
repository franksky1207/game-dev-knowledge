# 序列停止與多重測試

Python3.12、現成本機 SciPy1.17.0，`python check.py` 生成 `results.json`，重跑逐字一致。純自編獨立公平 Bernoulli 合成母體。精確整數動態計數存活路線（各步成功/失敗）和已拒絕路線，所有計數之和每步均2^t。固定分析、任意監看、事前Bonferroni與固定備擇似然比界限；獨立12步全枚舉比對6規則。SciPy binomtest 與 Fraction 尾部機率在545個臨界附近值比對。另真實執行 SciPy BH/BY 調整原創合成 p 向量，未使用實驗產品資料。

本例只比較 null 下到100筆的錯誤拒絕機率，非效力/樣本成本比較；完整序列保證限於事前指定的獨立 Bernoulli 模型。未實作一般 confidence sequence 或 A/B 平台。

來源：[Always Valid Inference](https://arxiv.org/abs/1512.04922)、[Howard et al 2021](https://doi.org/10.1214/20-AOS1991)、[BH 1995](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x)、[SciPy v1.17.0 BSD3](https://github.com/scipy/scipy/tree/v1.17.0/scipy/stats)。
