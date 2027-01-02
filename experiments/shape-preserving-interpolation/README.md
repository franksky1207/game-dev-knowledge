# 保形內插與三次樣條的段間過衝

現成本機 Python3.12、SciPy1.17.0、NumPy2.3.5、Matplotlib3.10.8；`python check.py` 輸出 `results.json` 並產生 `comparison.png`，JSON重跑cmp一致，原圖已實際檢視。

比較同一3組單調有界人工資料，皆分段線性、PCHIP與預設CubicSpline；計算後者兩種每段直接係數、np.roots一二階導數臨界點、端點，與獨立10,001點密集採樣對照；輸出範圍、局部過衝、負步進及二階導數跳躍。另檢外插與duplicate x。線性局部保持可由凸組合直接推導，未額外以數值程序證明。浮點根和密集樣本皆非嚴格數學證書；只驗本固定原例，不聲稱其他插值/所有形狀或真實動畫效果。

來源：[Fritsch/Carlson1980](https://doi.org/10.1137/0717021)、[Fritsch/Butland1984](https://doi.org/10.1137/0905021)、[SciPy1.17.0 PCHIP docs](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.interpolate.PchipInterpolator.html)及[原碼 BSD3](https://github.com/scipy/scipy/blob/v1.17.0/scipy/interpolate/_cubic.py)。

[正式知識](../../knowledge/mathematical-methods/shape-preserving-interpolation.md)。
