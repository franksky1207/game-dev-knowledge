# 因果政策識別反例

執行 `python check.py`，純 Python 3.12 標準函式庫（Fraction），輸出為 `results.json`；重跑比對一致。原創人工合成機率模型，沒有學生、遊戲或外部資料。

- 例一：自然分派 A=U, U 均勻二元。模型甲 Y=A；乙 Y=U。兩者觀察分布完全相同、強制介入效果不同；亦枚舉缺失反事實的四個確定性填法（允許個體隨機潛在結果時可為更細的範圍）。僅憑觀察無法辨別模型。
- 例二：弱/強組各一半；原本成功率 0.2/0.8，提供介入兩組均 +0.1，獨立 10 個等機率狀態產生結果。四個已知分派機率情境，直接介入結果以全狀態枚舉；標準化及正規化反向機率加權由觀察分布獨立計算。機率裁切反例比較同一母體。
- 例三：介入 A 與先備狀態 U 獨立均勻，Y=U，因此無介入效果；完成條件 A or U。只分析完成者則產生選擇偏差。

來源：Hernán/Robins [What If (2025-01-02)](https://miguelhernan.org/s/hernanrobins_WhatIf_2jan25.pdf)；DoWhy [固定 SHA（MIT）](https://github.com/py-why/dowhy/blob/95ceb7a4296d1236699c8fd7c60b2072b4ac1491/dowhy/causal_estimators/propensity_score_weighting_estimator.py)。未執行 DoWhy。程式中的兩群、分派與 ATE 都是演示，並非特定產品/學習政策的測量或建議。完整機率世界不呈現有限樣本的估計變異、未測混雜敏感性、實際人類行為或長期動態政策。

[正式知識](../../knowledge/mathematical-methods/causal-policy-evaluation.md)。
