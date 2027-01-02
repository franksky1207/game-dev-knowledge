# MathML 片段與作者數學語意

現成本機 Python3.12、SymPy1.14.0，`python check.py` 輸出 `results.json`，重跑cmp一致。實際呼叫 SymPy 兩種 MathML printer：符號假設、下標符號 vs 索引物件、隱含乘法、分數平行註解。以標準庫 XML讀自製片段及結構比對；獨立的原作者表達式作 x=3 數值反例。只針對本例輸出的 InvisibleTimes 明確轉成數字參照，不是通用 XML 淨化或解析程式，不執行不可信公式。

檢測是重新產生權威表示和受限結構比較；兩份文件 well-formed 不是 MathML schema、語意等價或可及性合格證明，未測跨工具 roundtrip／瀏覽器或輔具。MathML4 工作草案未視為現有產品支援承諾。

來源：[MathML3 parallel markup](https://www.w3.org/TR/MathML3/chapter5.html)、[MathML4 WD 2026-10-22](https://www.w3.org/TR/2026/WD-mathml4-20261022/)、[SymPy1.14.0 MathML printer](https://github.com/sympy/sympy/blob/sympy-1.14.0/sympy/printing/mathml.py) BSD3。
