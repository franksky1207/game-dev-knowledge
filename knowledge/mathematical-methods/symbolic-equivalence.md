# 符號等價、定義域與可驗證數學推理

數學工具、AI出題、工程模型及評量系統（見[互動評量設計](../education-learning/assessment-authority.md)與[數學圖文互動](../education-learning/math-visual-interaction.md)）需要區分：兩個式子的外觀相同、數值樣本相同、數學性質等價、兩個函數的定義域一致、原命題被證明。這五件事不能互相代替。

## 從等價條件決定評分／模型檢查

| 目標 | 可靠途徑 | 不可混同 |
|---|---|---|
| 指定數值／整數／分數 | 正規化精確數值、單位、合理容差；教學要求約分時另查形式 | 近似同值不能自動滿足有效數字或指定表示法。二進位浮點不等於十進位數學。 |
| 單變數多項式等價 | 展開或在有理數係數環比較各項係數；有可信最高次數上限 (d) 時，可用 (d+1) 個不同的精確樣本檢查零多項式 | 未知次數、超越函數、浮點近似、固定測點通過不是一般證明。 |
| 有理式化簡／函數等價 | 結構化表達式、精確化簡，記錄原始分母及定義域；檢查值相同且指定域符合 | 不能先約分消去原始不可定義點，再說函數同一。代數上有理函數域的相等，和中學數學的實數函數相等是不同判定契約。 |
| 解方程／不等式 | 明確變數域，求解集合再帶回原題條件；處理未知解集合、根號、平方、乘除、換底及不等式變號 | 有效候選通過不代表全部解都找齊。帶回原題可去贅根，不能找回非法除法所丟失的根。 |
| 開放式證明與複雜推理 | 用明確假設與結論建立可檢查證明、局部步驟、反例；若有必要，用證明助手產生獨立核驗證據。 | 同答案不代表推導成立；小域窮舉不代表無限域定理，形式證明也不自動證明它忠實轉譯了原自然語言。 |

### SymPy：精確CAS及自動化的陷阱

查閱 SymPy 1.14.0 官方[等價及運算注意事項](https://docs.sympy.org/latest/tutorial/intro-tutorial/gotchas.html)、[求解器及域](https://docs.sympy.org/latest/modules/solvers/solveset.html)、本機原始碼。源碼中的差異如下：

- [`Expr.equals`](https://github.com/sympy/sympy/blob/sympy-1.14.0/sympy/core/expr.py#L750)並非只看隨機樣本：先檢查結構，再化簡差式、因式分解、常數判定、數值輔助及局部代數推理；無法判定可返回 `None`。不要將未知強轉成真假，也不要將其當作所有數學函數的完整決定程序。
- [`domain_check`](https://github.com/sympy/sympy/blob/sympy-1.14.0/sympy/solvers/solveset.py#L632) 檢查指定點是否無限、表達式內部是否會變為無限值。上游註解特別指出：如果已先自動化簡，例如 `x/x` 變成1，再呼叫它便不能查到已遺失的限制，因此原題的表達式結構與合法域應保留。它也不是一般所有函數域的萬能檢查器。
- `solveset`依Reals/Complexes等指定求解域，可回傳FiniteSet、Interval、ImageSet及ConditionSet表示結果或未完全解決條件；有未知條件時不要假裝有唯一數值答案。
- [`parse_expr`原始碼及文件](https://github.com/sympy/sympy/blob/sympy-1.14.0/sympy/parsing/sympy_parser.py#L910)明示使用Python `eval`，預設會初始化多項名稱和builtins；[官方解析文件](https://docs.sympy.org/latest/modules/parsing.html)與[`sympify`警告](https://docs.sympy.org/latest/tutorial/basic_operations.html)均指出不能直接使用未處理的外部輸入。`evaluate=False` 是抑制部分自動化簡，不是安全沙箱。正式產品應先有經過獨立檢驗的受限文法及型別化資料、以允許操作構造表達式，限制時間、記憶體、深度、次數和輸入規模，不傳入任意外來Python／LaTeX程式。LaTeX顯示或輸入和數學解析、判分也分層。

**可重用原則：**原始式、顯示式、化簡式、合法變數域及正式判定目的須可追溯。如果題目明定 $x\ne 0$，把 (x/x) 化簡成1可合法；若要求兩個實數函數完全相等則不同。避免把任何解析器當成既有教育慣例的權威。

## 自建實驗：確定定義域，而非依賴化簡結果猜測

[受限一變數有理式檢驗實驗](../../experiments/symbolic-equality/README.md)用本機既有SymPy 1.14.0和自製JSON AST構造表達式，沒有安裝套件、沒有使用外部自由文字解析器、沒有執行未驗來源。

- 自動化簡 `x/x` 得1且 `domain_check(0)` 回True；使用未化簡Mul記錄倒數則False。這是實際CAS行為，不是SymPy缺陷；上游已清楚說明。
- 自製檢驗在原始AST遇負整次方會記錄底項分子的非零條件；既有子式的限制向上保留，不能因後續相消、乘0或約分而消失。比較精確差式為0並檢查在指定域內的排除集合。8組正、反、受限域通過；例如 ((x^2-1)/(x-1)) 與 (x+1) 在全體實數是不同域，限制 $x\ne1$ 則等價；(1/(1/x)) 即使成為(x)，仍保留 $x\ne0$。
- 八組非法AST（未知操作、非法次方、分母0、不合法布林數值、額外符號屬性、零分母表達式、非資料節點和中間多項式超過界線）皆拒絕。此僅小型解析合約，不能當已完成通用安全／資源隔離；複雜度預算宜在計算前攔截且需要外部執行限制。
- 平方前後的方程 $\sqrt{x+2}=x$，平方後候選 ({-1,2})；原式實數解只有 ({2})。數值條件、原式帶回及完整解集合應另核對。
- 七個固定點 -3 至3 的測試全零，卻可能是非零多項式 $\prod_{k=-3}^{3}(x-k)$。在4值為5,040；精確多項式零判定為false。由於此式七次，若事先可信限定最高六次，七個不同精確零點才足以證明。不限次數的固定樣本只是一種反例搜尋，不是證明；容差、隨機性及測試設計需明確。

這些案例也適用遊戲與經濟模型：當數值模擬或測例剛好涵蓋都相同，不能因此假設兩個系統的全部合法狀態相同。先確認有限域是否能完整枚舉、代數結構是否可證等價，否則用反例測試與未驗證邊界的誠實標示。

## 從程式正確到形式證明：Lean 4 的可信核心

Lean是依賴類型理論的證明助手。相較CAS求值及化簡，若要驗證一般定理，證明本身必須讓核心得到可檢查的型態正確證據。[官方Tactic Proofs](https://lean-lang.org/doc/reference/latest/Tactic-Proofs/)把高階tactic與最終proof term分開，而非靠文字看起來合理或某個tactic執行成功；核對原始命題與允許假設必須在證明之外完成。

源碼 [`kernel/environment.cpp`](https://github.com/leanprover/lean4/blob/b0a109a97213947ddbff1a49fe18e8f1b3e1a0f2/src/kernel/environment.cpp) 的 `add_theorem` 在正常啟用檢查下，驗證宣告、定理type確為Prop、proof中沒有未解的meta／free variable、推導出的類型與定理type具定義等價，再加入環境。[`CollectAxioms.lean`](https://github.com/leanprover/lean4/blob/b0a109a97213947ddbff1a49fe18e8f1b3e1a0f2/src/Lean/Util/CollectAxioms.lean)追蹤可達宣告及依賴公理，遇匯入且看不到body的證明需要額外處理，而非看一個檔案沒寫 `sorry` 就確定可信。

開發工具或AI證明流程可借鑑官方[驗證證明方法](https://lean-lang.org/doc/reference/latest/ValidatingProofs/)：
- 先將挑戰命題與正式輸入（定義、變數域、假設、允許公理）鎖定；驗證求解者提供的證明確切是那個命題，不能改成較弱、空洞或不同題目。
- `#print axioms`可揭露 `sorryAx` 或依賴自訂公理；按所需數學基底建立允許清單。官方也提醒：只檢查公理並不足以抵擋惡意程式或變更解釋的語法／定義，必要時獨立kernel、挑戰與解答對照程序、固定版本、可信依賴及安全隔離。
- 「證明助手的公理、運算定義」不等於中學數學慣例。例如[Lean FAQ](https://lean-lang.org/faq/)說明可將除零定義成total function而選擇回0，以簡化定理表述；因此需要非零假設的教材／模型不能因某種形式化定義仍有值就省略。確認數學模型的語意映射、自然語言忠實性，是真正的形式驗證關鍵。

當領域有限、簡單可獨立核查，先用精確代數、窮舉與性質測試，未必值得引進完整定理證明工具。對難以逐案評估且高價值的不變量、一般定理或AI產出證明，再研究是否值得形式化。兩種技術的成本、覆蓋和錯誤類型不同，不能以「AI證明成功」宣稱產品全部正確。

## 逐步解方程的有向關係與可教學回饋

現有等價檢驗應延伸為逐步推理而非只核對終點。原程式在當前指定域的解集 E、下一步解集 F；比較兩個差集 F∖E 及 E∖F 是否已證為空，可分：

| 關係 | 回饋應指出的數學事實 |
|---|---|
| 兩差集空 | 在此域及「只求解集合」契約下等價；不保證形式、重根數、過程合理 |
| 僅 F∖E 非空 | 擴大候選（E⊂F），原解都保留，終點需帶回原式去除贅根 |
| 僅 E∖F 非空 | 丟失候選，不能靠帶回現存結果找回；回到非等價步檢查除法、取主值、分支排除等 |
| 兩差集非空 | 同時新增及丟失候選，不能只修一個終點 |
| 無法證明空／非空 | 未知，回報待檢查；不因工具卡住評判學生錯誤 |

此處解集的等價與重根多重性是不同契約。例如 $(x-3)^2=0$ 與 $x=3$ 解集相同，若任務要求根的重數或完整因式表示，仍需另查。域也應獨立記錄：兩式的解集剛好相同，仍可能默默把不合法點加入指定域。平方或其他單向推論未必是「錯誤步驟」，在清楚記錄需回代驗證的證明策略中可以合理使用；反向推論遺漏原解則需補回全部分支。

[STACK逐行等價官方說明](https://docs.stack-assessment.org/en/Specialist_tools/Equivalence_reasoning/Equivalence_reasoning/)、[評分細節](https://docs.stack-assessment.org/en/Specialist_tools/Equivalence_reasoning/Equivalence_assessment/)區分相鄰步、方程同解及重數；文件明示其設計不評估「步距」，且某些消分母靜默擴域暫被容忍，說明**上游教學工具的容許策略不等於正式數學規格**。另[Potential response trees](https://docs.stack-assessment.org/en/Authoring/Potential_response_trees/)以有向無環圖串接測試、回饋和得分，[解方程](https://docs.stack-assessment.org/en/CAS/Equations/)區分候選都正確及解集合完整。[Answer tests](https://docs.stack-assessment.org/en/Authoring/Answer_Tests/)的測試狀態另有fail，不能把它混當false。可用類似結構建立分層的提示、反例及再次作答；回饋指出已知數學錯誤或證據、保留未知，而非猜測學生心理，保留學生自行推理的空間。未評量真人學習結果。

[本庫逐步解集實驗](../../experiments/algebra-step-relations/README.md)使用既有SymPy1.14.0、11組原創明確域與式、另有一個未完成集合；全部預期關係相符。例如平方使 {2} 擴成 {-2,2}；除以x使 {0,2} 遺失0；清分母保留x≠1時兩步無解，但放大域後得到贅根1；同根不同重數仍同解集；指定域擴大但根仍為2時，解集等價與域已變旗標同時成立。最初直接 is_subset 在實數域挖去0的例子返回未知，改對差集及空集合狀態判斷成功；這是所查SymPy版本下的實際行為差異，不是所有未知都能如此消除。原型不解析任何學生自由輸入、只處理可由工具求集合的有限測資；未執行STACK，非通用逐步證明器、未做數學教育的真人或安全驗收。來源2027-01-03查閱官方文件，沒有重製外部題目。結合[題目權威](../education-learning/assessment-authority.md)，作者應把所測數學性質和允許推論策略明寫在題目資料中。

### STACK 原始碼補證：診斷、數學域與最後得分各有契約

固定[maths/moodle-qtype_stack 0197b14…](https://github.com/maths/moodle-qtype_stack/tree/0197b1406fd37f5faf6374677a4753fdccfaa68a)，[version.php](https://github.com/maths/moodle-qtype_stack/blob/0197b1406fd37f5faf6374677a4753fdccfaa68a/version.php) plugin version 2026111800、程式檔頭標明GPLv3或更新版。實際核對 [assessment.mac L2010–2045](https://github.com/maths/moodle-qtype_stack/blob/0197b1406fd37f5faf6374677a4753fdccfaa68a/stack/maxima/assessment.mac#L2010-L2045)：保留原始式副本給自然域顯示，另外準備多項式正規型和求解式；[L2103–2130](https://github.com/maths/moodle-qtype_stack/blob/0197b1406fd37f5faf6374677a4753fdccfaa68a/stack/maxima/assessment.mac#L2103-L2130) 首先比較正規求解結果，再借多項式及不同根的因子形式說明同根的特殊情形；[L2153–2191](https://github.com/maths/moodle-qtype_stack/blob/0197b1406fd37f5faf6374677a4753fdccfaa68a/stack/maxima/assessment.mac#L2153-L2191) 對可比較集合，依包含方向分成兩種不同蘊含符號。自然域在[L2501–2516](https://github.com/maths/moodle-qtype_stack/blob/0197b1406fd37f5faf6374677a4753fdccfaa68a/stack/maxima/assessment.mac#L2501-L2516) 依設定控制顯示；不能把自然域標註當已強制最終解集不擴域。

[學生輸入類別](https://github.com/maths/moodle-qtype_stack/blob/0197b1406fd37f5faf6374677a4753fdccfaa68a/stack/input/equiv/equiv.class.php#L41-L52) 的 hideequiv／hidedomain及 assume_pos／assume_real 是各自設定；[實際測試](https://github.com/maths/moodle-qtype_stack/blob/0197b1406fd37f5faf6374677a4753fdccfaa68a/tests/input_equiv_test.php#L431-L484) 固定案例證明啟用正數假設影響蘊含診斷。整段評定[L2550–2571](https://github.com/maths/moodle-qtype_stack/blob/0197b1406fd37f5faf6374677a4753fdccfaa68a/stack/maxima/assessment.mac#L2550-L2571) 依各步結果求合取並有unknown特殊政策；明確區分產品評分政策與數學診斷，不把本庫合成原型的unknown處理宣稱等於上游既有政策。這是唯讀固定版本的實碼／測試內容觀察，沒有執行Maxima、Moodle或其測試。2027-01-03。

## 來源／證據限制

2027-01-02查閱。SymPy 1.14.0使用本機既有安裝（BSD授權 metadata），讀本地對應源碼、參考[官方版本原始碼](https://github.com/sympy/sympy/tree/sympy-1.14.0)；外部授權依其正式發布套件及依賴，未下載安裝。Lean 固定來源b0a109a97213947ddbff1a49fe18e8f1b3e1a0f2，[Apache-2.0](https://github.com/leanprover/lean4/blob/b0a109a97213947ddbff1a49fe18e8f1b3e1a0f2/LICENSE)，官方Theorem Proving in Lean 4讀到4.33.0說明文字，不將固定HEAD當成同發布版本。本輪只閱讀source、未安裝或執行Lean、未驗證形式化定理。2027-01-02的自建實驗有小型定義域、文法及多項式限制；後續補有特定一元根隔離、複數分支案例（見下文），仍不涵蓋任意變數多項式、通用超越式等價決策、一般證明及正式不可信輸入隔離。

## 根的存在、隔離及重數：單一找根器不是所有根的證明

數學圖形交點、切線、代數題、自製數值模型中，需先分清「找到一個近似根」、「已知區間存在根」、「已列出所有相異根與重數」。符號變換後要保留原定義域；圖形顯示及根的數學合法性不應由畫面像素/固定取樣密度決定。

連續函數在端點異號時有至少一根，可用括區法（如Brent）精煉；同號不表示無根：偶重根相切而不變號，極近兩根也可能同處兩個網格點間。變號不保證唯一；不連續函數甚至可因斷點而假變號。普通Newton、固定掃描及浮點多項式根分解等都不是完整性證明。

對非零、精確有理數一元多項式，先由 gcd(f,f′) 或平方自由分解分離重數，再用適當實根計數/隔離策略。Sturm序列 f₀為平方自由部分、f₁=f₀′、後續負Euclidean餘式；若 a,b非根，忽略序列值中0後的符號變換數 V(a)−V(b) 是 (a,b) 相異實根數。端點可能為根時需另行明確納入，不用開區間公式直接代替閉區間。每個隔離區間應驗恰一根、互相分離且計數涵蓋所需範圍，重數另核驗。多項式為零恒等時有無限根，不走有限根表流程。上述不直接推廣至任意超越式/含參數式、浮點量測係數或複數幾何。

[隔離實驗](../../experiments/polynomial-root-isolation/README.md)：SymPy1.14.0真正使用 Poly.intervals（VAS實根隔離）、count_roots；自己用 Fraction 實作多項式Euclidean除法、平方自由部分及Sturm符號差，獨立核對8組原始有理多項式相異根數、分離區間及有理根重數。範圍[0,2]，另以0、.1、…、2的**精確**採樣值形成數值括區並實際執行 SciPy brentq：

- a=1.037，(x−a)² 有一個二重根但網格沒有0值或變號，(x−a)²−10^-12 在a±10^-6有兩根也完全漏掉。這是掃描完整性問題，與浮點誤差無關。
- (x−a)²−10^-18、單一切根、(x−a)²+10^-18 分別2、1、0個原作者相異實根；展開係數轉binary64後三者**確切係數完全相同**，此例的精確binary多項式無實根。NumPy roots亦回傳同複根對，若把小虛部一律裁0，反而可能造假實根；高精確處理輸入也無法復原已遺失的原式。
- (x−1)^6 的展開係數本身都是小整數，binary輸入並未改變實根一個、重數6；此實際 NumPy根算法卻輸出6個非零虛部的近似值（虛部約.00169～.00340），不能直接依虛部為零作相異實根計數。不是泛化為算法缺陷，而是重根擾動敏感。
- 奇數三重根在掃描中確有異號括區，真Brent於預設100步未達收斂（回傳接近1.037的候選，但仍需看狀態），明確提高至400步上限後在106步收斂；正常sqrt(2)例6步。閉區間[0,2]端點0、2及中點二重根的控制例獨立確認API含兩端、相異3根。

實際應用若作者給出精確多項式/幾何條件，應保留有理數或適當的代數結構，不將圖形或浮點展開反過來定義題目；先計數/隔離及域合法性，再近似顯示或進行已驗證的數值運算。當係數本為量測/近似，可依實際誤差及條件分析標示根的可能區間或未定，而非假裝原式精確。參考[穩健幾何建構](robust-geometric-construction.md)的原輸入/浮點判定、[數學圖像互動](../education-learning/math-visual-interaction.md)的定義域和斷點。

來源及範圍：[Akritas & Strzebonski 2005 實根隔離原論文](https://doi.org/10.15388/NA.2005.10.4.15110)、[SymPy1.14.0原始碼](https://github.com/sympy/sympy/blob/sympy-1.14.0/sympy/polys/rootisolation.py)（BSD3），本機實讀 `dup_sturm` 先作平方自由部分、`dup_count_real_roots` 以符號變換數且補左端根；`dup_isolate_real_roots` 清有理分母到ZZ、作平方自由因素分解及VAS有理區間隔離，並保存重數。獨立Fraction Sturm只是核對，不宣稱實作VAS。[SciPy brentq及括區條件](https://docs.scipy.org/doc/scipy-1.17.0/tutorial/optimize.html)，[SymPy官方根查找指南](https://docs.sympy.org/latest/guides/solving/find-roots-polynomial.html)也提醒近似根可能帶不實虛部。無大型求根/真人題庫或正式產品測試。

## 實數域、複數主值及反函數分支不可默默互換

根號、分數次方、對數與反三角函數會把「哪一個值、哪一種分支、什麼定義域」帶進數學語意。實數教材中的平方根是非負主根，負數奇次根在實數有唯一實根；複數 n 次根要區分全部 n 個根和特定主值。複數主對數以指定幅角分支（通常 −π<arg≤π 的主值慣例；解析分支及切割邊界另需說明），複數次方可用 exp(a Log z) 指定主值，並不沿用所有正實數代數恆等式。不要把 CAS 的預設實作反過來當作題目的數學定義。

| 運算關係 | 常見足夠條件或反例 |
|---|---|
| √(x²)=x | x≥0 時成立；x實數一般為|x|；複數另依主值分支 |
| √z√w=√(zw) | z,w非負實數時成立；z=w=−1 複數主值左−1、右1 |
| Log z+Log w=Log(zw) | z,w正實數時成立；複數z=w=−1 主值左2πi、右0。對數分支可能有2πi差 |
| Log(exp z)=z | z實數時成立，複數z=2πi 時左0、右2πi |
| arcsin(sin x)=x、arccos(cos x)=x、arctan(tan x)=x | 實數各自反函數選定區間內成立（[-π/2,π/2]、[0,π]、(−π/2,π/2)）；區間外需依週期及對稱；反方向的輸入域亦另定 |

上述為常見充分條件及明確反例，不主張列出恆等式成立的所有可能複數域。尤其把 log 的乘法條件、平方根的實數主值、複數主次方合併時，不應靠一般化簡消掉先備條件。對求方程全部解，使用所需域與解集，而不是只取 principal inverse 當全部解。

[隔離實際實驗](../../experiments/math-branch-semantics/README.md)：
- SymPy1.14.0 真 `powdenest`、`powsimp`、`expand_log`、`logcombine(force=True)` 在一般符號下強制轉換，代入負數所列4組精確反例不等價；工具的 force 是強制/假設性操作，不是已證一般等價。refine √(z²) 在實數、正數、負數假設下分別 |z|、z、−z。
- SymPy對(-8)^(1/3) 複數主值精確為1+√3 i、`real_root(-8,3)`為−2，兩者三次方均−8，但平方分別−2+2√3 i與4；不可把實數題的奇次根權威導成另一分支。實做 arcsin(sin(3π/4))=π/4、arccos(cos(5π/4))=3π/4、arctan(tan(3π/4))=−π/4。
- mpmath1.3.0 80位設定對z±=−1±iε（ε=10^-4、^-12、^-30、^-50），輸入距離2ε趨0，複數主log差的大小趨2π、principal sqrt差趨2；log虛部差與獨立解析式2(π−atan ε)吻合。切割附近不可假設小的輸入差必有小輸出差。Python3.12 `cmath.log(complex(-1.0,+0.0))` 與 `...(-0.0)` 實際為+πi與−πi，官方以 signed zero 區分切割兩側；不同工具的「正好在切割上」如何選邊要明確，不盲目抹除浮點符號零。

導入：正式題目/數學模型保存實數或複數、允許的分支/正域、是否需要所有根、函數定義及逆函數限制；只在假設足夠時套用等式。高風險自動評分另保留反例及不可判定入口；數值測試選在分支內及分支/切割邊緣，不能以強制化簡輸出或近似值當全部證據。不提供通用超越式等價決策程序。

來源：[NIST DLMF §4.2](https://dlmf.nist.gov/4.2)、[§4.23](https://dlmf.nist.gov/4.23)複數主值／逆三角分支；[SymPy1.14.0公式化簡官方文件](https://docs.sympy.org/latest/tutorial/simplification.html)及本機同版 [powsimp.py](https://github.com/sympy/sympy/blob/sympy-1.14.0/sympy/simplify/powsimp.py)、[simplify.py](https://github.com/sympy/sympy/blob/sympy-1.14.0/sympy/simplify/simplify.py)實讀（BSD3）：powdenest force 使用posify後再替回符號，powsimp據條件或force合併，logcombine依正域及force設定；並非無條件定理引擎。[mpmath1.3.0 官方 powers/logs](https://mpmath.org/doc/current/functions/powers.html)，[Python3.12 cmath branch cuts](https://docs.python.org/3.12/library/cmath.html)。真工具執行原創小例，不涉正式題庫或產品。
