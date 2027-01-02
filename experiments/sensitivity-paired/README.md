# 敏感度與配對情境的精確小模型

2027-01-02 自編 Python 3.10+ 標準函式庫；沒有任何正式遊戲數值、個人資料或外部套件。精確有理數計算125個獨立狀態，以及x=y的25個相關狀態。另用固定seed、200次重複各32組場景估計兩方案均值差。

```sh
python3 experiments/sensitivity-paired/sensitivity.py > /tmp/sensitivity-results.json
cmp /tmp/sensitivity-results.json experiments/sensitivity-paired/results.json
```

[程式](sensitivity.py)、[完整數據](results.json)。兩次重跑逐位元一致。獨立時 y 的局部導數與first為0，但total=16/29；相關時兩個first接近1且total為0，不能當作獨立Sobol分解。獨立隨機、正相關配對與負相關配對差平均的樣本變異分別8.23917、0、17.86819，並非一般配對效果估計；例子故意使用完全相關的兩種極端。

方法及適用條件見[敏感度及配對知識](../../knowledge/mathematical-methods/sensitivity-and-comparison.md)。未驗證實際大型模型、SALib函式庫、現實玩家或任何正式產品。
