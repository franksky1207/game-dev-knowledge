# 條件數與殘差、精確數學秩

現成本機 Python3.12、NumPy2.3.5及SciPy1.17.0（BSD3），`python check.py` 輸出 `results.json`；重跑cmp一致。原創有理數Hilbert小系統n=3/5/8/10/12，b為原始行和、精確解全1。對有理數原與作binary64輸入後再用Fraction表示的精確系統各以自製Gauss-Jordan驗證解；SciPy solve和對應原/浮點精確解比對，按精確binary計殘差、後向尺度，保存警告。2×2近相依有理數與binary determinant和實SVD秩判定對照；近相依右側與rcond截斷、6×2直接最小平方法和正規方程另行小型驗證。

有理數解僅作本實驗真值，非通用高效解法；條件數由NumPy數值估計，非精確證書。不是實際產品模型或其他 BLAS/版本性能比較。

來源：[NIST DLMF §3.2](https://dlmf.nist.gov/3.2)、[Higham perturbation ch7](https://doi.org/10.1137/1.9780898718027.ch7)、[Higham least squares ch20](https://doi.org/10.1137/1.9780898718027.ch20)、[NumPy v2.3.5 BSD3 source](https://github.com/numpy/numpy/blob/v2.3.5/numpy/linalg/_linalg.py)。
