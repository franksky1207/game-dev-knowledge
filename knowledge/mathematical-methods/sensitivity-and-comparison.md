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

## 分批、並行與增量統計：合併摘要不是直接合併顯示值

研究量測、效能監控及多批資料分析常無法保留整個原始資料於記憶體。先選定能組合的中間狀態，再由它產生顯示值。平均值保存總和與計數；比例保存分子、分母與排除條件；最小/最大及固定相同邊界直方圖可按其規則合併。平均值本身、分片百分比、分片中位數等一般不可等權直接平均，且局部摘要過度精簡後可能欠缺重建全體所需資訊。近似分位數需要有明示誤差條件的相容sketch或保留足夠原始值，不把分片中位數平均當全體中位數。

[Chan、Golub、LeVeque 1983變異數算法及數值誤差研究](https://www.cs.yale.edu/publications/techreports/tr222.pdf)比較一次平方差、雙遍歷及穩健更新法。適合分片合併的狀態為(n, μ, M₂)，其中M₂=Σ(x−μ)²。兩片A、B均非空，δ=μB−μA、n=nA+nB，合併μ=μA+δ·nB/n，M₂=M₂A+M₂B+δ²·nA·nB/n；母體變異數M₂/n，樣本變異數M₂/(n−1)，分母不足不產生合法值。此式可用分組均值與偏差平方展開驗證，前提仍為不重疊且同觀測口徑，不能把同批重試重覆累加。線上演算法保存狀態可節省記憶體，但各序列、不同分片及合併樹形成不同浮點取整順序，穩健不代表位元一致。

NumPy[2.3 sum](https://numpy.org/doc/2.3/reference/generated/numpy.sum.html)及[cumsum](https://numpy.org/doc/2.3/reference/generated/numpy.cumsum.html)說明累加精度、整數溢位及不同演算法可能得到不同浮點結果；本機CPython3.12.16 `statistics.py` 第208行起 `_ss` 以輸入的精確比例與整數部分累積、最後用 Fraction取得結果，故公式即使對浮點直接算有抵消問題，改為精確有理運算仍成立。這是所讀版本的實作，非所有語言統計函式保證。

[隔離實驗](../../experiments/mergeable-metrics/README.md)用4096筆合成大共同位置10^12、小幅波動且輸入可由binary64精確表示的整數：確切母體變異數738480103/16777216≈44.016844213，直接平方差得0；雙遍歷、stdlib pvariance、NumPy2.3.5 var與此例參考值一致。自行實作的局部(n, μ, M₂)摘要，分片1/17/256/4096及順/逆向合併8案最大絕對誤差約2.613e−5，17分片改順序也有細微差異。另3個float64同成員重排sum為0/1，math.fsum得1；兩筆int64加總溢位為負、Python任意精度整數得到正確值。兩組各3分片中位數同為5/10/20，且各片均3筆，合併後中位數卻6/10，證明單靠數量及中位數無法重建全體分位。第二次同環境重跑輸出一致；未推演跨硬體、任意資料的誤差界線、統計代表性或效能。

正式驗收應先定義哪些結果要求精確（資源帳、筆數、ID、等級門檻等，使用足夠範圍的整數/精確十進位及明確轉換），哪些估計允許有證據的誤差容限（量測摘要、浮點科學計算等）。記錄單位、dtype、算法版本、資料分片及合併樹、ddof、缺值及成員口徑，避免將格式一致當數值一致。若要求跨執行一致，固定順序／演算法並用具代表性的高精度見證檢查，必要時測試邊界及不同分片，不預先宣稱跨平台位元可重現。與[來源分母與比較](../data-visualization/simultaneous-comparison.md)及[數值語意](quantity-semantics.md)合用。
## 先探索再驗證：避免挑到看似顯著的方案

自主研究可以在初始失敗後改假設、深入、比較新方向，但如果用同一資料逐次挑最好的指標、子群、參數或停止時點，不能把最後一個好結果冒充事先指定的獨立驗證。這不表示禁止探索；恰好要把探索性候選及最後確認性驗收分開。

[Simmons、Nelson、Simonsohn (2011)](https://doi.org/10.1177/0956797611417632)以模擬與真人研究指出多種資料分析自由度可能增加假陽性，建議透明記錄選擇；[ASA 2016 聲明](https://doi.org/10.1080/00031305.2016.1154108)區分p值、效應量、實際意義、完整報告與研究設計，不能以單一閾值當真偽裁決。查閱2027-01-03，未重新執行原研究。

獨立且各自真的滿足零假設的20個檢定，若每個的第一類錯誤率 .05，挑「有一個通過」的機率是 1−.95²⁰≈64.15%，而非5%；若這20個檢定高度相關，數值不同，不能直接套公式。這是解析假設例，不是本庫測試或任何作品的假陽性估計。類似地，從許多隨機種子、效能重跑或評分權重挑出最佳結果，需要保留嘗試過的設定和限制，不能只報最佳樣本。

可重用驗收：探索期容許修正方案；保留有效反例、主要候選及選擇理由，預先定義確認性目標和最小實際改善（不只有統計顯著），用新的獨立題組、情境／種子或真實玩家樣本比較，記錄必要成本及不確定性。針對已知缺陷的確定性回歸可以精準重跑；不必把軟體斷言當統計檢定，也不能為增加可信度無限制重複。與[成對效能回歸](../performance-resources/paired-performance-regression.md)、[因果介入](causal-policy-evaluation.md)、[變更影響選測](../ai-engineering/changed-impact-testing.md)互補。
### 重複監看與多方案推論：有效早停不是任意重試

固定樣本 p-value 或信賴區間通常只在預定分析時點具有相應的長期錯誤率。若邊收資料邊觀察、達到顯著就停，或從許多候選中挑最好再以同一資料宣布效果，已改變推論過程。這與完全確定性的功能測試、精確恒等式證明、修正真正缺陷後進行受影響回歸不同；後者應照常做必要驗收，並不自動適用統計多重比較修正。

對同一個統計問題可預先固定樣本與停止條件；確需分階段提前判斷時，事先規劃正式中期分析及錯誤預算（簡單 Bonferroni 按時點分配可保守控制）；更靈活的監看可採合適 sequential design、anytime-valid p-values 或 confidence sequences，需核對資料生成、假設、停止和多重決策條件。不可從固定時點的 CI 重新命名為 confidence sequence。固定備擇的 likelihood-ratio 可透過 Ville inequality 控制序列邊界，在簡明 null 下其非負 martingale 的首次越界有機率上限；但任意事後換備擇、餘資料分布或挑指標會破壞此保證。

[精確隔離實驗](../../experiments/sequential-evidence/README.md)：獨立公平 Bernoulli、正向單尾二項精確檢定，預設上限100筆，虛無假設為真。利用存活路線動態計數求「任一次報顯著」機率，不用抽樣近似。結果：

| 分析方案 | 完全無效果時仍拒絕的機率 |
|---|---:|
| 只在100筆時分析，α=.05 | 4.4313% |
| 10、20、…、100各自沿用.05 | 12.5010% |
| 10到100每筆沿用.05 | 18.4342% |
| 10次分析各用.05/10 | 1.3571% |
| 91次分析各用.05/91 | 0.3801% |
| 每步監看 LR=(1.4)^success×(.6)^failure，≥20即停止 | 4.1200% |

最後一列是**事前固定簡單 null p=.5 與 alternative p=.7** 的序列 LR，無限時域在 null 下越界機率至多1/20；表中數值只到100筆，與其他方案的效力、成本尚未比較。精確二項有離散性，Bonferroni可能很保守。程式與6種規則的12步獨立完整枚舉一致，545組臨界附近實際 SciPy1.17.0 `binomtest` 比對精確機率一致。非真實產品/教育介入結論。

不同假設的多重比較則先定義研究族、目標與錯誤種類。FWER 控制至少一次錯誤拒絕的機率（適合保守的關鍵決策族）；FDR 控制錯誤發現所占比例的期望，適合多個探索發現，不等於每個通過結果有95%為真，也不等同 FWER。Benjamini–Hochberg 依賴獨立或適當正依存；Benjamini–Yekutieli 對更一般的依存使用保守修正。這不是事後選一種能通過的程序。

本機真實 SciPy `false_discovery_control` 對預先合成 p=[.001,.012,.020,.060,.150]：BH在.05有3個，BY有1個，Bonferroni有1個。實讀本機源碼，BH 依序將排序後p乘 m/i、從右向左累積最小後還原原序；BY加調和數因子。不要把無效 p（例如未處理的停止偏差）交給修正器後宣布合法。候選探索與最終證據分離，保留全部決策族與測試歷史、效應大小、不確定性及無效/失敗結果；使用者價值不能只由統計顯著性決定。

來源：[Johari、Pekelis、Walsh 等 Always Valid Inference 原論文](https://arxiv.org/abs/1512.04922)；[Howard 等 Time-uniform confidence sequences，2021](https://doi.org/10.1214/20-AOS1991)；[Benjamini–Hochberg 1995原論文](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x)；[SciPy1.17.0源碼](https://github.com/scipy/scipy/tree/v1.17.0/scipy/stats)（BSD3），實際本機同版工具，只執行原創微小精確反例，未重跑原論文或比較真實介入政策。
