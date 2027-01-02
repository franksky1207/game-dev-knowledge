# 學習歷程的機率估計：BKT與識別性

題目正答率和IRT可以描述一定測量條件，但若目標是隨練習提供適當難度或回饋，可能需考量能力在歷時中變化。[Corbett與Anderson 1994](https://doi.org/10.1007/BF01099821)的原始研究在程式學習中的規則知識建立逐步追蹤；[pyBKT原作者2021論文](https://arxiv.org/abs/2105.00385)介紹兩狀態隱馬可夫模型、參數擬合、個別變體及驗證。模型是對特定知識構念在給定假設下的估計，不是直接看到學習者的內在狀態，更不能從一個數值評價人的能力或潛力。

令p為下次作答前已掌握的先驗機率、g為尚未掌握仍答對的機率、s為已掌握卻答錯的機率。則P(答對)=p(1−s)+(1−p)g，不是p。答對後的後驗為 p(1−s)/[p(1−s)+(1−p)g]，答錯後則 p·s/[p·s+(1−p)(1−g)]；若該次確是定義的學習機會，令後驗 p' 按學習率t、遺忘率f轉移至 p'(1−f)+(1−p')t。沒有觀測、沒有學習機會、空白、重試、提示後作答、實際學習活動須各有清楚事件定義，不因資料列存在便自動追加一次學習或完整正答證據。這裡的時間以作答機會為離散單位，不等於經過的日數或自然記憶衰退。

固定 [CAHLR/pyBKT 4906ea6](https://github.com/CAHLR/pyBKT/tree/4906ea66cc5af74eebb633bf08c36f70da36f9cd)，setup.py版本1.5.0、[MIT授權](https://github.com/CAHLR/pyBKT/blob/4906ea66cc5af74eebb633bf08c36f70da36f9cd/LICENSE)。讀原始碼 [source-py/fit/predict_onestep.py L34–74](https://github.com/CAHLR/pyBKT/blob/4906ea66cc5af74eebb633bf08c36f70da36f9cd/source-py/pyBKT/fit/predict_onestep.py#L34-L74)：先驗狀態分布、轉移矩陣與觀察正答率各自計算，答題群組索引可選不同的guess/slip。[EM_fit.py L24–49](https://github.com/CAHLR/pyBKT/blob/4906ea66cc5af74eebb633bf08c36f70da36f9cd/source-py/pyBKT/fit/EM_fit.py#L24-L49)、[L167–208](https://github.com/CAHLR/pyBKT/blob/4906ea66cc5af74eebb633bf08c36f70da36f9cd/source-py/pyBKT/fit/EM_fit.py#L167-L208)以參數迭代的log likelihood變化作停止條件，前向步使用轉移再乘觀測似然；這份pure-Python版本在明確的非缺失觀測仍會把零emission值當乘1，在[另一C++ E_step.cpp L343–374](https://github.com/CAHLR/pyBKT/blob/4906ea66cc5af74eebb633bf08c36f70da36f9cd/source-cpp/pyBKT/fit/E_step.cpp#L343-L374)亦觀察到跳過零emission的乘法。若允許精確0/1的邊界參數，需實際查清此實作約定及回歸結果，不能預設成熟庫在所有邊界等同原始機率模型。這是只讀到的特定實碼，不宣稱已驗證所有pyBKT執行路徑或正式缺陷；採用時應試合法參數域及極限。另[Roster.py L11–41](https://github.com/CAHLR/pyBKT/blob/4906ea66cc5af74eebb633bf08c36f70da36f9cd/source-py/pyBKT/models/Roster.py#L11-L41)的0.95掌握門檻是程式可調策略，非研究證明適用所有領域的常數。

[原創精確實驗](../../experiments/knowledge-tracing/README.md)將每個六次序列的前向後驗和似然用Fraction與全部2⁷個隱變量歷程完整枚舉交叉核對，兩組共128/128相符：

- 人造先驗0.2、學習率0.1、guess0.2、slip0.1、無遺忘時，六次四對的結果按順序下一次掌握率約0.777–0.990；改遺忘率0.2後約0.134–0.741。這不是任何人實際學習的數值。
- 同樣前三筆1,0,1後，將已經有的正答重複當成兩次新證據，假設模型的估計0.617→0.976。正式事件需要唯一次數、提示、重試及獨立性政策（見[互動評量事件](interactive-content-events.md)），不可讓重送紀錄、記熟同題或複製作答冒充精通。
- 若g=1−s，知道或不知道的觀測分布相同，兩組明顯不同先驗及轉移在所有64個長六序列具有完全相同的似然；同一序列下掌握率仍分別0.338、0.692。單一觀測正答率7/20也可由不同狀態、emission參數構成，但正答後掌握率為3/7或6/7。這是模型識別性反例：再好的最佳擬合演算法也不能僅從無鑑別觀測找回隱變量真相。
- 精確模型中g=0、slip=.1、p=.2且本次答對，後驗應為1；若將不掌握狀態的零似然改當中性乘數1，會得9/49。此小型反例說明為何應明確定義並測試零似然，而非單看模型已收斂。

依用途分開預測品質（下一次真實已知觀測的預測）、參數識別與可信度、對學習的實際輔助成效。需真實、合法、經同意的資料及狀態模型，用學生/時間切割留出驗證、避免相同人的後續或重試資訊洩漏至過去預測、查機率校準及模型失配；不足時以透明紀錄及教師觀察取代過精細掌握率。即使擬合與預測良好，也不自動宣稱已證實技能內在掌握、教學因果成效或公平性，亦不據此排除學習機會。2027-01-03唯讀原碼與論文；未執行pyBKT、沒有接觸任何真人資料或部署。實驗僅精確模型示例。


與[單次題目診斷與IRT](item-diagnostics.md)互補；不能把模型估計當真實學生認知或干預效果；正式政策效益另見[因果介入](../mathematical-methods/causal-policy-evaluation.md)。
