# 可生成、可驗證的互動評量與題庫資料架構

## 問題：題目可以渲染，不代表題目成立

教育工具、知識遊戲及認證評量共同面對三個不同責任：**呈現、可作答性、正確評分**。譬如「兩點的連線斜率」可由兩個座標及四個選項畫出，垂直線卻未必適用這組選項；同時出現數值相同、文字不同的選項時，畫面沒有錯誤，但題目已不成立。題目資料應先遮斷這類非法變體，而不是等玩家報錯。

### 三個成熟架構的互補做法

| 來源與證據 | 可重用方法 | 不適用／代價 |
|---|---|---|
| [1EdTech QTI 3.0 初學指南](https://www.imsglobal.org/spec/qti/v3p0/guide/)及[實作指南](https://www.imsglobal.org/spec/qti/v3p0/impl)（正式標準文件） | 題幹／媒體、互動和輸入型別、答案宣告、評分規則、結果、回饋分離。每個互動用獨立識別碼對應應答，不靠顯示順序；可分部給分。 | 互通標準不保證實作引擎支援全部互動，也不保證題目有趣、測到預期能力。自訂資料不必全部改用 XML；若宣稱符合QTI，須具體注明版本、Profile、支援範圍與相容測試。 |
| [STACK 4.15.0](https://github.com/maths/moodle-qtype_stack/tree/0197b1406fd37f5faf6374677a4753fdccfaa68a)（Moodle題型插件；直接查源碼） | 題型作者定義隨機變數、題目文字、答案條件、可診斷錯誤及回饋；預部署可作答變體。每個seed跑正反測試；可檢查回答是否進入預期分支，而不只檢查最終分數。 | 電腦代數系統可判等價卻不能代替學科、語意、難度與公平性審查。供使用者輸入任意表達式時，必須限制語法、函數及計算資源；不能直接eval。 |
| [Khan Academy Perseus](https://github.com/Khan/perseus/tree/8f505194cda9e553b1ab77b5782b5a448c4604da)（直接查源碼） | 把互動元件資料模型、渲染器、編輯器、作答狀態及獨立的評分函數分開；多型別評分者從資料選擇合法評分，而不是UI的畫素或選項序號自己結算。可以同時支援圖形、代數式、選擇題等互動。 | 不是現成完整題庫；其套件、翻譯、圖形與數學引擎依賴有整合成本。個別模組的原始碼檢查不等同安裝或實際驗收。 |

## 統一資料模型：不為目前的某個題型寫死

可採下列概念層而不硬性規定產品資料格式：

1. **意圖與語意**：題目唯一ID、修訂版、測量目標、先備資訊、必要觀察、計分與作答規則、可接受的等價答案範圍、作者或來源及授權。區分自足推理、外部知識記憶、開放探索。
2. **變體事實**：固定生成器版本、seed／參數、生成後的正規化事實與選項語意ID、圖像資料／資產版本。限制輸入域與有效候選；可預先產生合格題庫，但不用為了數量保留瑕疵。已回答嘗試保存實際題目事實與判分版本，避免更改生成器後用舊seed重建出另一題。
3. **互動模型**：題幹和各互動先宣告自己可用的操作、可空值、反饋時機與型別，如單選、數值、代數式、圖形點位、配對、排序。內容資料不直接執行任意程式；同一題目的圖、文字或可及性替代內容，從相同語意事實投影，而不是各自手填答案。各互動是否必要、最大時間、重試機會由專案設計決定。
4. **評分核心**：正規化與驗證輸入，再依目標選用精確算術、符號等價、幾何性質、集合／序列等價或人工量表。回傳 `invalid`（無法成立的輸入）、`wrong`（合法而不符合目標）、`correct`（滿足），需要時提供分數及診斷理由。避免將「未作答」、語法錯誤和概念錯誤混同；前端可提示，但正式成績和交易以權威評分者為準。
5. **回饋與學習記錄**：由結果與診斷ID導向解答、錯誤觀念或提示，記錄首次／再次作答、提示前後與嘗試版本；不能把重試後的成績當初次獨立能力，也不能只用最終成功推論學習。學習工具可另見[提取與間隔](retrieval-practice.md)；遊戲不自動套用教學流程。

### 實際源碼確認的細節

STACK：[`question.php`](https://github.com/maths/moodle-qtype_stack/blob/0197b1406fd37f5faf6374677a4753fdccfaa68a/question.php) 的 `start_attempt` 會決定已部署seed或原始variant，寫入 `_seed`；`apply_attempt_state` 讀回後重新初始化同一題。[`stack/questiontest.php`](https://github.com/maths/moodle-qtype_stack/blob/0197b1406fd37f5faf6374677a4753fdccfaa68a/stack/questiontest.php) 的 `test_question` 可指定seed，`process_results` 會排除空白測試，`compute_response` 能依題目變體建構測試回答；它還刻意關掉化簡，使形態要求仍能檢驗。測試結果保存 question/testcase/seed，不只總通過率。[`stack/prt.class.php`](https://github.com/maths/moodle-qtype_stack/blob/0197b1406fd37f5faf6374677a4753fdccfaa68a/stack/prt.class.php) 提供處理分支與答案note的結構。實務上應照[隨機變體部署](https://docs.stack-assessment.org/en/STACK_question_admin/Deploying/)、[測試與品管](https://docs.stack-assessment.org/en/STACK_question_admin/Testing/)對同一修訂的候選逐一測試。輸出可能相同的不同參數，要依[Question Note原則](https://docs.stack-assessment.org/en/Authoring/Question_note/)定義語意重複，不以seed唯一當題目唯一。

Perseus：[`score-radio.ts`](https://github.com/Khan/perseus/blob/8f505194cda9e553b1ab77b5782b5a448c4604da/packages/perseus-score/src/widgets/radio/score-radio.ts)先檢查未知選項ID，再檢查多選規則、None-of-the-above互斥，最後比較選中ID與正解；變換選項順序不必要改評分。[`score-expression.ts`](https://github.com/Khan/perseus/blob/8f505194cda9e553b1ab77b5782b5a448c4604da/packages/perseus-score/src/widgets/expression/score-expression.ts)嘗試解析學習者表達式，依語系處理小數及除法符號；作者答案與學習者語系分開解析。作者可將具體解法或典型錯誤先列，再放一般等價條件；注意條件順序可能衝突，需測交界，不能只測正解。[互動圖形評分分派](https://github.com/Khan/perseus/blob/8f505194cda9e553b1ab77b5782b5a448c4604da/packages/perseus-score/src/widgets/interactive-graph/score-interactive-graph.ts)依回答／rubric型別選擇linear、polygon、circle等評分；display-only 可為零總分。空白、錯誤型別和未改動狀態需有明確行為。

## 隔離實證：參數正確 ≠ 變體可作答 ≠ 公平分布

自建[可重現實驗](../../experiments/assessment-variants/README.md)為整數格點斜率題，預計四個語意選項為斜率、相反數、倒數、負倒數。以精確分數枚舉 ([-4,4]^2) 中任兩點，不假設取到任意兩個座標就能出題。

| 檢查 | 結果 |
|---|---:|
| 81個點的全部無序配對 | 3,240 |
| 垂直、水平、斜率±1不能使用此固定四選項模板 | 324、324、408（共1,056） |
| 合法配對 | 2,184（完整列舉） |
| 以互質斜率 (p/q) 先構造、整數倍位移後平移的合法配對 | 同2,184；集合完全相同 |
| 84種簡化斜率下，每斜率的幾何實現數 | 2～114 |
| 8192 seed獨立選合法點配對，各斜率出現次數範圍 | 5～438 |
| 先選斜率族，再選該斜率下合法點位 | 80～126；1,820種不同點配對 |
| 先驗證輸入、固定內容與順序分流、重新載入同實例 | 32,768項合法選法、24,576項非法輸入、8,192項再生與等價檢查全通過 |
| 作答圖形以直線性質、非指定點座標判分 | 6,144組共線不同點對均正確；2,184組同點退化均無效、2,184組含離線點均錯誤 |

這不是說垂直、水平或斜率±1不應命題，而是**這個干擾選項族有適用條件**；可以為它們獨立設計新模板。隨機性應服務學習目標：均勻抽合法幾何實例，和均勻抽待測的數學性質，是兩個不同政策。後者仍不代表實際難度完全均勻，需要真實作答資料。正確選項的位置分布接近均勻也不足以證明無猜題線索；文本長度、選項順序、語意與解題時間另驗。

## 品管分層與大量內容工作流

- **規格／靜態**：版本化資料結構、允許互動／計分清單、必要來源和授權、資產／替代表示；避免任意HTML／程式碼、不可重現外部媒體、缺失引用。
- **數學／邏輯**：確定參數域、退化情況、唯一性或多解規則、容差、等價、干擾項碰撞、已部署seed合法；用第二種獨立求解或窮舉小域交叉檢查，而非測試直接重複實作公式。保留失敗seed與最小反例；新修訂重驗相關變體。
- **語意／審題**：確認問題自足、量測的是宣稱的能力，避免單位／語系／文化背景歧義、圖示暗示答案、表面改數卻同題、無用字詞。精確判分正確也可能是低品質試題。
- **實際呈現**：手機直橫式、鍵盤、不同文字長度、縮放圖表、合理互動區、錯誤回饋和重整重試；視覺美觀及答題負荷不可只由畫素檢查。
- **真實成效**：第一次獨立作答、延遲保留、轉移、選項分布、題目與整體學生能力的關聯、群體公平性、解題時間；樣本不足不可宣稱已完成統計難度與鑑別度。適當匿名化，勿公開個資。

量產AI可生成題目候選、邊界測試、反例及變體，但應把數學與資料檢驗機械化、把需人類判斷的歧義、知識來源及遊玩價值交由適當者審查。未審候選不進入正式題庫，題庫不同目的不預設固定比例、時限、給分或學習強制性。

## 來源、版本、授權及證據界線

2027-01-02查閱。QTI 3.0文件為1EdTech正式標準；引用規格，不重發標準全文或假稱認證。STACK固定SHA上[`version.php`](https://github.com/maths/moodle-qtype_stack/blob/0197b1406fd37f5faf6374677a4753fdccfaa68a/version.php)為4.15.0（2026111800）、Moodle 4.4+；[授權文件](https://github.com/maths/moodle-qtype_stack/blob/0197b1406fd37f5faf6374677a4753fdccfaa68a/doc/en/About/License.md)區別程式GPLv3或後續版本、文件及大部分範例CC BY-SA 4.0、HELM題材CC BY-NC 4.0、外部媒體另有權利。不直接移植其題庫。Perseus固定SHA根[`LICENSE`](https://github.com/Khan/perseus/blob/8f505194cda9e553b1ab77b5782b5a448c4604da/LICENSE)為MIT，根package metadata version 1.0.1不保證各workspace套件版本；來源程式只讀未執行。本庫實驗原創、未使用外部套件或正式遊戲資料；僅支持小域生成、分布及評分結論，不宣稱相容QTI、STACK、Perseus或人類學習成效。

## 可變題庫與內容創作的結構家族：辨識重複，不刪掉有效變體

要區分三種不同身份：教材題目持久ID與修訂（保存作答及來源）、精確題目事實（確定數值、方向、已知與所問）、依實際教學或遊玩目的定義的結構家族（評估重複及多樣性）。例如斜率題中整體平移或沿同方向換成整數倍位移可得到同一斜率；但若目標是截距、特定點的座標或有向區間，這些變換不能直接當等價。比例相同也不代表數字負擔相同，保留未重複的訓練例，不因家族相同就刪掉；反過來也不將表面換字或換角色視為全新玩法。採內容模型而非僅靠自然語言相似度，辨識角色（已知、目標、可操作、必要限制）、方向、運算／邊類型及具體或正規化值；同一結構家族仍需作者確認實際教育或遊玩價值。

可跨域參考 [NetworkX 同構](https://networkx.org/documentation/stable/reference/algorithms/isomorphism.html) 及 [WL graph hash](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.graph_hashing.weisfeiler_lehman_graph_hash.html)。實讀固定 [765acb5…](https://github.com/networkx/networkx/tree/765acb5e0700103a91c051556346a6a3dc7a0623)、[BSD-3-Clause](https://github.com/networkx/networkx/blob/765acb5e0700103a91c051556346a6a3dc7a0623/LICENSE.txt)：[graph_hashing.py L20–67](https://github.com/networkx/networkx/blob/765acb5e0700103a91c051556346a6a3dc7a0623/networkx/algorithms/graph_hashing.py#L20-L67)、[L200–231](https://github.com/networkx/networkx/blob/765acb5e0700103a91c051556346a6a3dc7a0623/networkx/algorithms/graph_hashing.py#L200-L231) 初始標籤由指定屬性或圖的度產生，將鄰居標籤排序聚合（有向情形區分入出），重複更新標籤並取計數摘要為hash；[L79–90](https://github.com/networkx/networkx/blob/765acb5e0700103a91c051556346a6a3dc7a0623/networkx/algorithms/graph_hashing.py#L79-L90) 記載版本間方向／初始化變動，舊fingerprint應明確保留算法及版本。[isomorph.py L147–177](https://github.com/networkx/networkx/blob/765acb5e0700103a91c051556346a6a3dc7a0623/networkx/algorithms/isomorphism/isomorph.py#L147-L177) 提供node_match、edge_match；若沒設它們則比對忽略相應屬性。選擇數學語意或任務所需的顏色與邊，不能只比拓撲。[nauty/Traces](https://pallini.di.uniroma1.it/)也提供圖正規標記及非同構圖生成，較大圖或正式規模應評估專用演算法，不直接放大暴搜。

[原創實驗](../../experiments/semantic-variant-families/README.md)：6個節點無向環 C6 與兩個分離三角形的5輪鄰居細化hash相同，但連通成分1對2明證不同構；連通K3,3與三角柱圖同樣hash相同，但三角形數0對2。這是1-WL鄰居細化本身的限制，不是雜湊數值偶然碰撞，增加digest長度不能修復此種資訊遺失。將方向反轉或改變回答角色（中心／葉節點）則精確同構正確分開；240種改名保持固定語意、精確canonical及WL式hash均不變。12組斜率題確切座標均不同，依斜率家族只有3組；這不意味刪掉其餘9題或否定不同座標的教學用途。是原創小圖，不使用NetworkX或nauty實際執行，也不代表所有圖的分類正確或效能；精確同色排列最壞為階乘，應限規模。2027-01-03。

實務流程先做資料合法性，再依預期不變量、圖hash或文字指紋縮小候選（非唯一性證明），小群中用獨立精確語意、同構見證或人工審查決定重複；若未確定則保留「待比較」。內容多樣性用精確事實數、結構家族覆蓋、互動及主題差別分開報告；不以家族數或hash數代替真正趣味與學習成效。保留來源、權利及難度證據，即使內容等價也不自動核准複製外部素材。


## 多模態變體：觀測資訊相同不保證測到相同技能

[ETS Evidence-Centered Design簡介（Mislevy等，2003）](https://www.ets.org/research/policy_research_reports/publications/report/2003/hsgs.html) 及 [Assessment as Evidential Reasoning](https://www.ets.org/Media/Research/pdf/gorin_assessment_evidential_reasoning.pdf#page=5) 將欲測能力、由回答/行為取得的證據、能引出該證據的題目情境分開。設計者應說明為何某種表現支持某項知識主張，而不是先比對正解率就宣稱測量構念。[ETS數學CBAL設計及小規模試驗（2009）](https://www.ets.org/research/policy_research_reports/publications/report/2009/hycf.html)本身亦限制小題組、小樣本不足以判定整體效度。[NCEO Universal Design of Assessments](https://nceo.info/Assessments/universal_design)強調需先考慮欲測構念、難度與設計問題，降低無關阻礙不代表每次改寫都適合所有學生。

多模態題可依目的分清：

- 若目標是用已知座標推理斜率，可提供同等座標的文字／表格／清楚圖示；若目標是從坐標圖取讀數據，直接把坐標列成表格會替使用者完成被測操作，不能無條件當相同測項。教學則可刻意先給提示或答案導讀，再逐漸要求完整推理；其用途不同於獨立評量。
- [WCAG2.2 SC1.1.1理解文件](https://www.w3.org/WAI/WCAG22/Understanding/non-text-content)指出一般非文字內容要有等價用途的替代資料；只有測試會因直接轉文字而失效時，另提供至少用途識別。[ETS 2022公平性指南第79頁](https://www.pt.ets.org/pdfs/about/fair-tests-and-communications.pdf#page=79)區分構念所需和非必要的感官阻礙。這類例外並非免除可及性／等效測量的義務，應研究能保留構念的替代題、合理調整，並據實標示能力測量的改變；[DIAGRAM Center數學圖文指南](https://diagramcenter.org/specific-guidelines-g.html)也提示記號本身可為被測對象（如說出上標而非直接稱平方）。技術上能讀不等於內容和構念已驗收。
- 即使圖表與表格數據相同，視覺編碼也會讓某些關係更容易察覺。Braithwaite、Goldstone（2013）[原始研究](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2013.00980/full)兩組大學生 N=127及43，判讀雙因素資料的主效應/交互作用，第二組改變圖的legend及x軸分配；整體圖判讀速度較快，某些任務的正確率差異隨編碼方向改變（第二組單獨交互效果未達顯著，但合併兩實驗的三因子交互有證據）。因此相同原始數據的不同呈現可以帶來不同策略及認知負擔。此是特定大學生／雙因素資料任務，不等同中學生數學題、所有圖表或各種輔具使用的普遍難度關係。

### 原創模型：兩種獨立檢查

對可機械化的有限題，可配對「可能世界資訊」與「預設技能路徑」：

1. 擬定合法候選事實集合W；特定呈現P對應觀察資料。固定觀察後，計算所有相容的世界及待求值集合；若待求不唯一則資訊不足（除非明定多解），並可比較兩呈現對W是否形成相同分割，即每份觀察可區別的世界相同。
2. 另外聲明欲測技能和允許先備操作、公平替代或提示。用小型決定性規則圖檢查去除欲測技能後，是否仍可在已提供觀測及其他允許操作下推出目標。若可以，是證據品質的警訊（可能直接給答案，也可能合理替代解法）；由作者審題，不自動拒絕一切非預期解法。若只有相同答案集合，不足以判斷作答負擔或技能需求。

[隔離可重現實驗](../../experiments/modality-task-contract/README.md)原創25個一次函數 y=mx+b、m,b∈{-2,-1,0,1,2}，指定圖上x=0,2兩觀測，技能圖包含讀圖取兩點、形成上升量/水平量、求比率。比較五種呈現：

| 觀測 | 25題中答案唯一 | 去除讀圖操作仍可推出斜率 | 去除求比率仍可推出斜率 | 與原圖的候選世界資訊分割 |
|---|---:|---:|---:|---|
| 原圖表示 | 25 | 0 | 0 | 相同 |
| 報讀兩點 | 25 | 25 | 0 | 相同 |
| 直接提供上升量/水平量 | 25 | 25 | 0 | 不同（但斜率足以確定） |
| 兩點且描述中直接給斜率 | 25 | 25 | 25 | 相同 |
| 只給一點 | 0 | 0 | 0 | 不同 |

這呈現兩個有價值的反例：答案已在原資訊中可推演，加入斜率事實不會改變可能世界分割，卻直接繞過應測的比例運算；報讀兩點可保有原資訊又繞開讀圖，若讀圖不是測項可作候選，若是則需另考量。直接提供上升量/水平量甚至省掉形成兩差的技能，仍可作只測比率運算的有意義變體。這不是實際認知模型，只在人工指定的技能圖且有限候選世界中成立；人類可以採其他正確策略，資料直接讀取和圖形比較的負荷差異不能由規則數代表。未做視障/真人試答、替代教材效度、統計難度或AT驗收。2027-01-03查閱官方標準、原始研究文及自編標準庫實驗，未重用外部教材。
