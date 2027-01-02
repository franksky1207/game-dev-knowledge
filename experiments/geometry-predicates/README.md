# 精確幾何判定與捨入反例

目標：判定作者指定有理數幾何關係；不是一般隨機圖形錯誤率或第三方函式庫效能測試。

重現：Python 3 標準庫，`python check.py > results.json`。固定seed 17，2560組近共線三點（刻意壓力測試），5組圓交點分類，3種尺度、精確構造的float轉碼反例。比較原始Fraction、直接float及固定絕對epsilon。

[程式](check.py)｜[輸出](results.json)｜[正式知識與來源、限制](../../knowledge/mathematical-methods/robust-geometric-construction.md)

進階交叉驗證：python verify-binary-input.py > binary-results.json。用獨立精確整數行列式以及生成真值分開「作者有理輸入→浮點時已失真」與「對二進位輸入做直接浮點行列式時失真」。[結果](binary-results.json)。
