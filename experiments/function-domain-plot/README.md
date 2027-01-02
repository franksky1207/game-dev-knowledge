# 函數圖上的斷點及定義域

重現：使用既有 Matplotlib 3.10.8、NumPy，`python check.py > results.json`，生成[實際比較圖](comparison.png)和[幾何結果](results.json)。不安裝依賴，不需要網路。

原創四組案例：極點、可去不連續、跳躍、快速變化的連續函數。同一視域比較11個等距取樣、11點加固定高度差閾值、明確分段及端點標記。明確分段採較密取樣以呈現形狀，非等成本效能比較；跨切分點的有限線段數直接由實際Matplotlib Path量測，並目視最終圖。

[正式知識](../../knowledge/education-learning/math-visual-interaction.md)
