# SSA 題目唯一性及完整分支反例

Python 標準庫，`python check.py > results.json`。六個正弦／餘弦可用有理數指定的角度方向（含銳角、直角、鈍角），兩側長各1–30，5400組合法與非法題目候選。兩種精確分類相互校驗：由射線與圓交點的二次方程根符號，以及獨立的幾何高度分類。另比較單次asin及嘗試兩分支的float判定。

[程式](check.py)｜[結果](results.json)｜[教育題目模型](../../knowledge/education-learning/math-visual-interaction.md)

獨立表示交叉驗證：用既有SymPy1.14.0執行 python verify-symbolic.py > symbolic-results.json。311組獨立選樣，其中197組邊界（a=b或a=b sin α）；直接對具體二次方程用正實數域求完整根集，確認每根帶回為0，與幾何分類311/311相符。[交叉驗證結果](symbolic-results.json)。未執行外部依賴安裝、未將非抽樣的全部5400組宣稱CAS驗收。
