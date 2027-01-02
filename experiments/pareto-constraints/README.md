# 離散方案的多目標前緣、限制與界限

2027-01-02 自編 Python 3.10+ 標準函式庫、有限枚舉、整數／Fraction。合成四方案及7個0-1項目，含相依、互斥、最多10成本。完整枚舉51合法組合，計算前緣、逐整數預算ε-constraint（同效益選低成本）及線性加權可否精確支持（求一維λ不等式交集，而非粗略抽權重）。另有三個二維資源最少步數小模型檢驗下界及合法見證。

```sh
python3 experiments/pareto-constraints/pareto.py > /tmp/pareto-results.json
cmp /tmp/pareto-results.json experiments/pareto-constraints/pareto.results.json
```

[程式](pareto.py)、[結果](pareto.results.json)，重跑逐位元相同。四方案中非支配(3,2)、0-1模型中3個前緣向量無法被任何非負線性權重選為最好；逐預算精確取得全部。步數(7,7)及(5,8)下界4等於見證4，(12,0)簡單下界3弱於實際4，不能引用該界宣稱已找到最佳。這些合成成本與效益不是任何產品評分、角色配裝或個人決策權重。詳[通用最佳化知識](../../knowledge/mathematical-methods/constraint-optimization.md)。
