# 低基線選擇與回歸平均

Python3.12、現成本機 SciPy1.17.0（BSD3），`python check.py` 輸出 `results.json`；重跑cmp一致。原創等機率有限模型，真能力固定±1，第一次基線、另一獨立基線及後測三誤差獨立±e。每種e枚舉16情境，精確計條件均值、共變異與斜率，實際SciPy linregress交叉核對。選低基線後枚舉獨立二元隨機分派維度，對照真效應0與已知.5兩個反事實生成規則；非實際樣本隨機結果。

沒有真實學生、裝置、遊戲或學習研究；不執行真實基線模型或等化。參考 [Barnett2005](https://doi.org/10.1093/ije/dyh299)及[2015公式更正](https://doi.org/10.1093/ije/dyv161)、[Vickers/Altman2001](https://doi.org/10.1136/bmj.323.7321.1123)、[ETS1981 score change](https://www.ets.org/research/policy_research_reports/publications/report/1981/hvyr.html)。
