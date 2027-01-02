# 幾何構造可靠性：精確拓撲、分支及可讀呈現

教育圖、互動繪圖、地圖、CAD及遊戲碰撞的共同陷阱，是把浮點座標或繪出來的像素當成幾何事實。既有[數學圖文與互動](../education-learning/math-visual-interaction.md)確立模型／投影／評分分離；此處深入處理運算本身、構造選擇與可證明性。

## 三層判定不能混用

1. **拓撲／關係**：順逆時針、共線、相切、交點數、內外、相交。輸入是作者指定的精確有理數時，保留原字串／分數或構造樹，而不是先經浮點再猜還原；物理量測資料若本來就有不確定度，則不能憑精確計算把量測變成精確的真值。
2. **構造**：兩直線交點的分母不得為零；圓與圓交點可先用圓心距離平方排序。正半徑 r,s、距離平方 d²；先處理同心，再比較 (r−s)² 和 (r+s)²，可分離內含、相切、兩交點、不交。要保存兩點分支，例如有向基線左側／右側；拖曳跨退化點不能悄悄切換原有物件身分。相切時兩點合一，分離時可無實解，應保存參數及選擇策略而非硬補一點。
3. **視覺／可操作性**：近退化而合法的構造可能小於1像素仍有兩個交點。可用局部放大、標註、分解圖或更好的合法初始配置；不得為可讀性竄改題幹所述的數值。使用者拖曳吸附容差是介面規格（視口CSS像素），不等於數學共線的容差。

對精確有理數三點 A、B、C，orientation 是 det(B−A,C−A) 的符號。零才共線；相對尺度擴大 k 倍時 determinant 擴大 k² 倍，因此固定絕對 epsilon 不能跨不同尺度代表同一幾何意義。適應式浮點過濾器應有可證錯誤界限；不確定時提高運算精度，而不是將所有小值宣告為零。已轉為二進位浮點的座標即使使用精確符號，也只能保證該組浮點輸入的正確關係，不能找回先前丟失的作者數字。

## 成熟技術原理與選擇

- [J. R. Shewchuk，Adaptive Precision Floating-Point Arithmetic and Fast Robust Geometric Predicates，1997](https://www.cs.cmu.edu/~quake/robust.html)：orientation／incircle 的行列式符號，具不確定性即採更多精確運算的自適應策略。作者提供1996-05-18修訂的C實作並聲明為public domain，另提醒舊CPU額外內部精度會破壞假設；Triangle不等於該公開領域實作。小型有理數講義可直接精確運算，不一定需要移植整套C；高度效能需求再以真實數據比較。
- [CGAL 6.1 beta2 2D/3D Geometry Kernel](https://doc.cgal.org/6.1-beta2/Kernel_23/index.html)：區分 exact predicates / inexact constructions 與 exact predicates / exact constructions 兩類。方向判斷精確，不代表先前交點構造沒有捨入誤差。先保留構造依賴，能直接對原始輸入做判定時避免經不精確中間物件；需要根號的精確構造不能假定一般有理數型別已適用。實際庫採用時需按套件版及授權選擇（[CGAL授權](https://www.cgal.org/license.html)），此處僅閱讀官方手冊。
- [Penrose，SIGGRAPH 2020](https://penrose.cs.cmu.edu/siggraph20) 以數學領域語意、陳述、樣式分離，透過受約束最佳化生成多種圖示；[官方約束與目標文件](https://penrose.cs.cmu.edu/docs/ref/constraints)把必須滿足的約束、鼓勵改善的排版目標表示為能量函數，數值求解尋找局部極小。適合探索抽象集合、關係、表示法或多候選布局，但局部極小或低能量不等於證明每個數學條件成立。先用確定幾何構造固定主體座標、對剩餘標籤／留白／視覺分隔等自由度最佳化，最後逐個獨立核驗硬條件與畫面。若解不出，不代表命題不可能；應明確回傳未知、重取合法初態或請作者修訂。

## 隔離實驗與反例（2027-01-03）

[幾何判定實驗](../../experiments/geometry-predicates/check.py)僅Python標準庫，原創生成2560組刻意接近共線的有理數點（平移偏移量1、10⁴、10⁸、10¹²、10¹⁶共五組，每組512）；[結果](../../experiments/geometry-predicates/results.json)可重現。精確Fraction為作者語意的比較基準。一般float去求行列式符號，在五組分別出現103、196、240、304、327不一致；固定1e−9容差為132、141、240、304、327。數據不是隨機日常圖形的一般錯誤率，特意取極端及共線樣本暴露缺陷。另有三個反例：

- 單位圓的圓心距離 2±10⁻¹⁶，精確分別有兩交點或無交點，float把兩者皆判成相切。
- A=(0,0)、B=(3,1)、C=(1,1/3)，精確共線；先把1/3編成float再轉Fraction，連精確運算亦報非共線。
- 同樣非共線的三點等比例縮至0.001倍，固定epsilon=1e−9使其從非零變零；精確符號不變。

這些是原創有理數／float反例，不是Shewchuk、CGAL或Penrose執行結果；未安裝或運行其程式，未測效能、真人閱讀及正式產品。Python任意精度仍有成本；限制作者數字位數、構造深度及輸入量，不能把精確算術當不可信輸入沙箱。

### Penrose 實碼補證：求解器收斂與硬條件通過不可畫等號

固定 [penrose/penrose d46d92b7…](https://github.com/penrose/penrose/tree/d46d92b7b39c6ef6539a38e8a8f7472ebb5d0502)，[MIT授權](https://github.com/penrose/penrose/blob/d46d92b7b39c6ef6539a38e8a8f7472ebb5d0502/LICENSE)。實讀 [Optimizer.ts L5–30](https://github.com/penrose/penrose/blob/d46d92b7b39c6ef6539a38e8a8f7472ebb5d0502/packages/core/src/engine/Optimizer.ts#L5-L30) 的優化函數介面，將不等式正部違約平方乘有限權重加入目標；[L76–147](https://github.com/penrose/penrose/blob/d46d92b7b39c6ef6539a38e8a8f7472ebb5d0502/packages/core/src/engine/Optimizer.ts#L76-L147) 使用梯度範數、外層狀態差或能量差判收斂，[L243–282](https://github.com/penrose/penrose/blob/d46d92b7b39c6ef6539a38e8a8f7472ebb5d0502/packages/core/src/engine/Optimizer.ts#L243-L282) 外層至少兩輪，未收斂提升約束權重。這些是該固定版本的演算法特性，不是一般數學證明器的硬條件判定。

自行推導反例：最小化 (x−1)² 且要求 x≤0，採平方懲罰 λmax(x,0)²。每個有限 λ 的最佳解 x=1/(1+λ)，仍大於0、必違反硬條件；λ越大越靠近0。即使梯度正好為零，或連續兩次的位移小，亦不足以宣告已合法。此反例只分析有限平方懲罰，不宣稱實跑Penrose會得到同一狀態。

[Constraints.ts L194–223、L267–289](https://github.com/penrose/penrose/blob/d46d92b7b39c6ef6539a38e8a8f7472ebb5d0502/packages/core/src/lib/Constraints.ts#L194-L289) 的 overlap／disjoint沿用shapeDistance及近似包絡警告，包含形狀在一般 fallback [L401–412](https://github.com/penrose/penrose/blob/d46d92b7b39c6ef6539a38e8a8f7472ebb5d0502/packages/core/src/lib/Constraints.ts#L401-L412) 用形狀的外接盒檢驗並標記BBoxApproximationWarning。應用時可利用這類 warning 暴露視覺近似，不能把「bbox包含」當成任意凹多邊形的幾何包含證明；若模型真正只要求軸對齊文字盒不重疊，則可使用該盒作權威並獨立驗收。先前本庫點標籤分支搜尋的「無解」也只限其有限盒、候選及不變條件，不能誤報連續所有圖形無解。2027-01-03唯讀原始碼，未執行上游程式。

### JavaScript 精確符號的真實契約及獨立數值交叉檢查

[robust-predicates 3.0.3，固定4b3c742…](https://github.com/mourner/robust-predicates/tree/4b3c7422fd0ba299e0cff05e81374c211a746932)，[LICENSE](https://github.com/mourner/robust-predicates/blob/4b3c7422fd0ba299e0cff05e81374c211a746932/LICENSE)為Unlicense。實讀[src/orient2d.js](https://github.com/mourner/robust-predicates/blob/4b3c7422fd0ba299e0cff05e81374c211a746932/src/orient2d.js#L1-L64)：先以輸入差的乘積計算行列式及相對錯誤界，足夠確定就直接回傳；不確定才進入自適應展開，額外處理乘積、相減低位與剩餘誤差。[src/util.js](https://github.com/mourner/robust-predicates/blob/4b3c7422fd0ba299e0cff05e81374c211a746932/src/util.js)提供對二進位雙精度的數值常數及展開工具。注意此實作座標差交叉乘積的前後方向與本文使用的 (B−A)×(C−A)「向上為正的數學座標」約定相反；接入產品前必須以三個已知方向及屏幕Y軸反向的案例校驗，而非只比零與否。讀取原碼未執行或安裝該庫。

對原2560組已知作者有理數，再以[獨立表示](../../experiments/geometry-predicates/verify-binary-input.py)求三點整數化後的均質行列式，由點的生成方式得真值 sign(dy)，三者一致。接著把實際轉碼的浮點用Fraction精確重建其二進位有理值、再次使用整數行列式，便可拆開「作者輸入轉碼後已改變關係」與「float自身運算不準」。[結果](../../experiments/geometry-predicates/binary-results.json)中五組輸入偏移的前者154/196/240/304/327，後者73/0/0/0/0（每組512）。在第一組59次float計算誤差甚至偶然恢復原本作者符號，不能把這種偶然正確當作可靠性。相對於二進位輸入的精確判定，即使完善，仍無法修復前一類154/196/240/304/327的輸入轉碼錯誤。這使資料契約的優先級明確：講義作者要保留精確資料／構造，而作業螢幕滑鼠點等若本來由雙精度輸入，才以該輸入的精確拓撲為合理契約。未測真實幾何資料之分布或上游庫實際執行表現。雙精度乘積在極端量級仍可能下溢／溢位（例如 1e−170 平方為0、1e170 平方為無限），本實驗不涵蓋任意浮點極限；需先檢查有限值與合理尺度。

## 作者工具的驗收管線

- 用型別資料記錄命名的點、線、圓、構造、自由度、精確值及合法分支，由同一資料生成圖、文字、解答；原始預設和目前探索狀態分開。
- 在作者提交時逐一核對每個硬條件（包括不重合、不共線、非零分母及有向分支）。近似或超出可證範圍的構造須標示證據狀態，不能一律核准。
- 邊界及反例：整體平移、旋轉或等比例縮放應保留關係（反射時有向符號反轉）；同心圓、內外相切、三點共線、越過退化點、極短邊、同名標註及縮小閱讀；同一反例用不同視口／印刷輸出查看。
- 以[標籤布局](../data-visualization/adaptive-labels.md)區分固定錨點和可調標註，以[符號等價與定義域](symbolic-equivalence.md)的原始資料原則保留不可刪除的先決條件；[導航拓撲](navigation-topology.md)的拓撲契約也可借鑑。但教育判分的精確門檻、視覺吸附及遊戲碰撞容差仍各自有不同權威。

來源查閱日期2027-01-03（官方文件頁與論文專案頁，未查外部原始碼或重用任何圖／程式）。所有新增文字及實驗為本庫自行綜合與推導。
