# 精確多項式實根隔離與掃描反例

現成本機 Python3.12、SymPy1.14.0、NumPy2.3.5、SciPy1.17.0，`python check.py` 輸出 `results.json`，重跑cmp一致。8原創精確有理多項式，範圍[0,2]，實際 SymPy Poly.intervals/count_roots；自製 Fraction polynomial divmod、squarefree、Sturm 檢查相異根數/非點區間一根/有理點的重數。另閉區間端點控制。以精確網格符號形成括區，已知括區才實際 SciPy brentq，記收斂狀態及一次明確較長上限重試。展開係數轉binary64，獨立精確Sturm再查binary多項式；執行NumPy roots對照。

無外部依賴安裝。不覆蓋一般函數或超越方程、多項式參數不確定性、任意閉區間Sturm端點處理、高階/大量效能或正式內容。Fraction核對不是VAS實作。

來源：[Akritas/Strzebonski2005](https://doi.org/10.15388/NA.2005.10.4.15110)、[SymPy 1.14.0 fixed rootisolation](https://github.com/sympy/sympy/blob/sympy-1.14.0/sympy/polys/rootisolation.py) BSD3、[SciPy1.17 scalar root finding](https://docs.scipy.org/doc/scipy-1.17.0/tutorial/optimize.html)。
