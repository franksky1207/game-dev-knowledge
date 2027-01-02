# 量綱、語意類別、絕對點與差值

Python標準庫，python check.py > results.json。原創小型明示單位表（Fraction縮放／位移、量綱、種類、點/差值標記）不解析任何外來字串指令，獨立溫度公式2883次、反轉換1922次、8組已知值、6種錯誤拒絕，另有顯示取整與判定門檻反例。

[程式](check.py)｜[結果](results.json)｜[正式知識](../../knowledge/mathematical-methods/quantity-semantics.md)。不是通用UCUM/Pint實作、不是完整單位表、未測量測誤差或真人解題。數值代數檢查以exact author data為前提。

另以本機既有SymPy1.14.0真實單位引擎交叉驗證：python verify-sympy.py > sympy-results.json。實際觀察其能源與力矩同量綱且可互轉、未知符號+公尺不被check_dimensions拒絕、秒+公尺拒絕、錯的無量綱係數不被量綱檢查偵出；250cm精確為5/2m，與自建模型一致。[結果](sympy-results.json)。
