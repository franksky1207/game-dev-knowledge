# 多誤差源測量信度

以現成本機 Python3.12、NumPy2.3.5，`python check.py` 輸出 `results.json`，重跑逐字cmp一致。沒有真實學生、評分者、模型或產品資料。

1. 兩個獨立均勻二元構念A/B，完全重複題/兩個構念重複組。Fraction原分數變異 α，獨立 NumPy共變異矩陣公式與秩核對；另含總分零變異案例。
2. 四個測量對象兩評分者固定偏差，人×評分者二因子均方、ICC consistency/absolute 單評分，並比較及格數（明確合成任意臨界點）。
3. 自製全交叉隨機效應的已知方差模型；對最多2題2評分者的設計，直接枚舉每個獨立±效應所有可能，精確核對均數的相對/絕對誤差方差。較大設計依已知方差解析計算。不是估計未知方差、CI或真實G-study。

方法來源與限制：[Cronbach1951](https://doi.org/10.1007/BF02310555)、[Sijtsma2009](https://link.springer.com/article/10.1007/s11336-008-9101-0)、[Brennan2001](https://link.springer.com/book/10.1007/978-1-4757-3456-0)、[Shrout/Fleiss1979](https://pubmed.ncbi.nlm.nih.gov/18839484/)、[psych2.6.9 GPL≥2](https://github.com/cran/psych/tree/f0e9e6f5beeaf5206c2b846f45a94edabb294d76) 實碼只讀。
