# 數學模型的敏感度、互動效應與配對比較

## 先區別設計目標、確定規則與未知因素

模型不是越複雜越好；可證明、可重現的簡單模型應作基準。如果需求已有正式約束，這些約束是不可變的條件，不把它混入任意抽樣的「調整範圍」。對未知參數、環境噪音、不同操作策略及不確定未來，明確區分不確定性來源、實際單位、分布、彼此相依及輸出指標。需保護的輸出（等待上限、可行解、低端及高端案例、錯誤風險）不能由平均成效或平均效能抵消。

| 問題 | 實際方法及限制 |
|---|---|
| 目前基準附近哪個方向變化 | 局部差分、導數；其他條件固定，適合快速檢錯或小幅調參，不代表全域貢獻。 |
| 多個因素同時變動有何重要性 | Morris elementary effects可先篩選（大小與非線性／互動線索），再用必要樣本深查。變數有明確聯合分布時應避免獨立亂抽。 |
| 量化全域變異貢獻 | 對獨立因素，Sobol first／total-order揭示直接及互動相關變異；成本依模型運算與樣本矩陣，不是任何問題都需要。 |
| 比較同樣一批隨機情境下兩個方案 | 配對模擬與共同隨機數可降低差異估計變異，前提是方案輸出有正相關及同義事件可對齊，不必然優於獨立抽樣。 |
| 評估尾端、界線與實際可行性 | 分位數、最差場景、已知反例、閾值、合法可行見證、不可行證明；變異貢獻不是風險本身。 |

## Variance-based 分解

對有有限非零變異、獨立輸入的 $Y=f(X_1,\ldots,X_d)$，first-order 指標 $S_i=\operatorname{Var}(E[Y|X_i])/\operatorname{Var}(Y)$，total-order 指標 $S_{Ti}=E[\operatorname{Var}(Y|X_{-i})]/\operatorname{Var}(Y)$。first只看該因素的單獨貢獻，total還含它與其他因素的交互；相差大表示不能只做單因素百分比結論。若因輸入相關，條件變異仍可計算，卻不能直接解讀為獨立Sobol歸因或加總成100%。隨機內生的模型輸出另需處理隨機種子和重複，估計誤差不能當作真正參數敏感。

本庫[精確有限實驗](../../experiments/sensitivity-paired/README.md)用 $Y=5x+4xy+z$，三因子各在−2至2五個整數獨立均勻。基準0的單因素差分為5、0、1，卻有變異116，其中y的first=0、total=16/29≈55.17%。它雖不在基準點產生一階影響，和x交互作用仍然非常重要。刻意令x=y時兩者的條件first都變為237/242、total都變0；若硬套獨立的解釋會導致矛盾。不是兩者都「沒有影響」，而是已知另一變數可完全知道自己。改以聯合合法因子、群組或適合相依分布的方法；辨別觀察相關與可干預效果。

## 配對情境與估計精度

比較 $B-A$ 時，$\operatorname{Var}(B-A)=\operatorname{Var}(B)+\operatorname{Var}(A)-2\operatorname{Cov}(A,B)$。讓兩方案體驗同一批合法情境、玩家路徑或輸入事件常能抵銷情境噪音，特別是演算法只改策略而情境相同時。不要只設定相同seed卻讓事件次序改變而使後續亂數流錯配；以情境、事件ID及性質建立可追溯子流，分開初態、外生情境、策略內生選擇及估計不確定性。

自編實驗兩個邊際平均分別100與103，200次各32情境：獨立擾動差平均的樣本變異8.23917；相同擾動完全抵銷為0；負相關配對則17.86819。後兩例刻意選極端相關性，示範同一seed及配對本身不保證估計改善，不能用此數值宣稱任何正式經濟／競賽模型的變異。實際先比較配對差分、相關性、可信區間及重要尾端；條件不適用時選獨立或其他抽樣方法。測試重播樣本、調整時用的樣本及最終未調整留出樣本要分開，避免反覆找「最佳種子」。

## 原始來源與實務驗收

2027-01-02 查閱；未安裝／運行外部函式庫或重跑原研究。

- [SALib v1.5.2固定快照55e7079](https://github.com/SALib/SALib/tree/55e7079a93c05b216e3b4dac99977be788a08cb2) MIT（[LICENSE](https://github.com/SALib/SALib/blob/55e7079a93c05b216e3b4dac99977be788a08cb2/LICENSE.md)）。[sample/sobol.py](https://github.com/SALib/SALib/blob/55e7079a93c05b216e3b4dac99977be788a08cb2/src/SALib/sample/sobol.py)建立2d維Sobol準隨機序列及交錯A/B/混合矩陣，考慮scramble及樣本次方；只取first＋total需N(d+2)，再估second-order需N(2d+2)。[analyze/sobol.py](https://github.com/SALib/SALib/blob/55e7079a93c05b216e3b4dac99977be788a08cb2/src/SALib/analyze/sobol.py)依序拆交錯輸出、中心化/標準化、不同估計式及bootstrap重抽樣；不能拿任意未依要求生成的資料直接交給analyzer。[analyze/morris.py](https://github.com/SALib/SALib/blob/55e7079a93c05b216e3b4dac99977be788a08cb2/src/SALib/analyze/morris.py)對 elementary effects 作均值、絕對均值及標準差摘要，標準差提供交互／非線性的線索而非專屬歸因。
- Saltelli等 2010 [Variance based sensitivity analysis](https://publications.jrc.ec.europa.eu/repository/handle/JRC52955)、Saltelli與Annoni 2010 [How to avoid a perfunctory sensitivity analysis](https://doi.org/10.1016/j.envsoft.2010.04.012)：原始研究入口與摘要，分別比較全域估計設計及單因素法局限；未複製全文或跑論文數值。
- Glasserman與Yao 1992 [Some Guidelines and Guarantees for Common Random Numbers](https://business.columbia.edu/faculty/research/some-guidelines-and-guarantees-common-random-numbers)提供共同亂數適用條件的理論研究，強調事件時序、單調性與連續性；非每一模型有理論保證。授權為論文原出版規範，非可直接重用原程式。

實務上先列目的及合法場景；小模型能解析或有限枚舉時優先建立獨立見證；有高昂成本才做設計抽樣、預算敏感度和可階段停止的運算。保存模型版本、參數來源／分布、seed、情境配對、樣本量、局部與全域觀察及未覆蓋交互；報告實際效應與不確定性，而非只輸出排序。結合[長期經濟首達時間](../game-systems/economy-progression.md)、[事件切點與離線精度](../game-systems/deterministic-time.md)及[多維品質證據](../ai-engineering/multi-perspective-quality.md)，並保持數值模型與真正行為、視覺、趣味、教育成效的證據區隔。
