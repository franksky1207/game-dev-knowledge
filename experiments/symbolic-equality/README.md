# 受限符號等價與原定義域保留

本機既有 SymPy 1.14.0＋原創Python實驗，不執行外來程式或安裝依賴，參見[符號等價與數學驗證](../../knowledge/mathematical-methods/symbolic-equivalence.md)。

## 重現

在已有可信SymPy 1.14.0的隔離環境：
```sh
python3 symbolic-equality.py --output /tmp/symbolic-equality.results.json
cmp symbolic-equality.results.json /tmp/symbolic-equality.results.json
```
本輪Python 3.12.16；不同版CAS集合字串格式可能不同，需比較語意。

## 實際結果
- 安全的受限JSON結構只接受一個實數變數、小範圍有理常數、加、乘、有限非零整數次方，不讀外部自由文字或eval；樹節點／深度／指數／中間多項式次數與係數有演示界線。中間複雜度檢查部分在計算后；不宣稱已抵擋DoS或所有惡意輸入。
- 只針對有理式相等與實域排除集合，使用原始次方引入的非零限制，保留在子式向上的合併。相消或乘零不可讓原始不可定義點消失；在明確受限域內可移除已排除點。8案例結果皆預期；8非法AST符合拒絕。
- 本機CAS可把x/x直接化為1，0點域查詢True；用未簡化的結構則False。平方可將根號方程產生贅根（實際原式解僅2）。
- 固定7個取樣點的反例：七次多項式在 -3 至3全部0，但在4為5040，精確多項式不等於0。
- [JSON結果](symbolic-equality.results.json)。此為有限資料驗證及反例說明，不是完整CAS、安全解析器、學科教育、任意函數定義域或證明助手的驗收。
