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

## 來源／證據限制

2027-01-02查閱。SymPy 1.14.0使用本機既有安裝（BSD授權 metadata），讀本地對應源碼、參考[官方版本原始碼](https://github.com/sympy/sympy/tree/sympy-1.14.0)；外部授權依其正式發布套件及依賴，未下載安裝。Lean 固定來源b0a109a97213947ddbff1a49fe18e8f1b3e1a0f2，[Apache-2.0](https://github.com/leanprover/lean4/blob/b0a109a97213947ddbff1a49fe18e8f1b3e1a0f2/LICENSE)，官方Theorem Proving in Lean 4讀到4.33.0說明文字，不將固定HEAD當成同發布版本。本輪只閱讀source、未安裝或執行Lean、未驗證形式化定理。自建實驗有小型定義域、文法及多項式限制；不涵蓋任意變數多項式、複數分支、超越函數、一般證明及正式不可信輸入隔離。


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
