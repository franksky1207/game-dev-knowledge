# 逐步解方程的合法關係檢驗

重現：本機既有 SymPy 1.14.0（BSD），python check.py > results.json。11組原創明確表達式／域和一組未完成集合，使用已知形式直接構造SymPy表達式，不能讀入任何外部自由文字。解集差集及空集合判斷識別等價、增加候選、丟失候選、兩者皆改變及未知。另保留定義域是否改變的旗標，不以解集等價代替多項式重根數或表達式形式。

[程式](check.py)｜[結果](results.json)｜[正式知識](../../knowledge/mathematical-methods/symbolic-equivalence.md)
