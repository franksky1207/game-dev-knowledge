# 實數、複數主值及分支契約

現成本機 Python3.12、SymPy1.14.0及mpmath1.3.0；`python check.py` 輸出 `results.json`，重跑cmp一致。以原創精確式、force 化簡和明確負值反例；精確主立方根及實根；反三角主值及log(exp)；mpmath80位設定於負實軸上下ε檢查主對數/平方根差值及獨立解析式；Python cmath在切割上的signed zero實測。

不涵蓋通用複數求解、所有分支或實數有理次方教材習慣的判定、正式輸入解析/安全或任意超越式等價。沒有外部資料、題庫或任何新套件安裝。

來源：[DLMF4.2](https://dlmf.nist.gov/4.2)、[DLMF4.23](https://dlmf.nist.gov/4.23)、[SymPy1.14.0](https://docs.sympy.org/latest/tutorial/simplification.html) BSD3、[mpmath1.3.0](https://mpmath.org/doc/current/functions/powers.html)、[Python3.12 cmath](https://docs.python.org/3.12/library/cmath.html)。
