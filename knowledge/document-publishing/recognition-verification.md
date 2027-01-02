# 掃描、文字辨識與文件語意驗證

數學講義、圖片、PDF、表格、故事稿與舊版資料的轉換不能只把影像變成文字。至少分清原始來源、版面區塊、文字字元、結構與閱讀順序、以及真正需要保持的資料或數學語意。PDF原有文字層若正確，應優先抽取原文字與位置；掃描圖另走 OCR，不能因能選取文字就認定字元或順序可靠。

## 原始工具及隔離實證

[Tesseract 官方品質改善文件](https://tesseract-ocr.github.io/tessdoc/ImproveQuality.html) 指出傾斜、頁面分區及表格等需要適當處理；[API範例](https://tesseract-ocr.github.io/tessdoc/APIExample.html)提供分層 iterator、字詞框及信心值；[固定歷史操作說明的TSV](https://github.com/tesseract-ocr/tesseract/wiki/Command-Line-Usage/cef6e67144471484613966370532bc1711144179)記錄識別輸出座標與信心。Tesseract 程式 Apache-2.0，模型需各自確認版本及授權；本次只執行環境既有5.5.0英語模型（保存模型 SHA-256），未下載任何模型與資料，未採用外部題目或個資。來源查閱2027-01-03。

[小型原創雙欄實驗](../../experiments/ocr-layout/README.md)使用 Pillow+DejaVu Sans 生成原始8行文字，含上標、希臘字母、正負號、相近的字母與數字，約960×500。實際 Tesseract psm3/6/11全頁皆在兩欄間切換7次（原本應閱讀完整A欄再B欄）；明確既知欄區各自辨識後只有1次切換。字元層問題仍然存在：7種重要token中只有1/2 fraction被精確保留，x²、y² 變成 x?、y?，其中 x?、y?的引擎分數95.037與91.833；μ變up、負號及0/O/l/1混淆。全頁與已知欄分區一般詞分數中位數仍約93。縮小到45%再分區中位數約88，沒有修正公式語意。數據不是一般文件字元錯誤率、信心水準校準、繁體中文或數學OCR模型的表現估計。

## 可重用驗收契約

1. 原始影像或PDF與來源版本不覆蓋；如果能抽取既有文字，與原頁圖、閱讀順序、結構及關鍵值交叉檢查。先區分掃描、混合文字層與真數位文檔。
2. 分欄、行、表格、題目、圖說及圖像區域需要分別保存原位置和閱讀順序。必要時以實際對照圖、操作及可重新定位的邊界進行人工複核，不以文字流順暢認定關聯正確。
3. 文字／公式原始辨識結果、校正值、修改原因與來源版次分離；參照[版本化來源定位](../ai-engineering/artifact-provenance.md)與[選擇性校正及復原](../ui-ux/action-discovery-and-reversibility.md)，避免把候選匹配直接覆寫現行資料；對高風險資料（負號、小數、指數、變數、單位、多欄題幹與選項）採明確確認或獨立公式／算術檢查。低信心可用來排序人工複核但高信心不能放行業務權威。
4. OCR結果是候選內容，不是事實；圖形與公式需保留原結構、關係及定義域，另用[符號等價](../mathematical-methods/symbolic-equivalence.md)、[幾何構造](../mathematical-methods/robust-geometric-construction.md)及[量與單位](../mathematical-methods/quantity-semantics.md)判定。檢索正規化與原文映射也要分離，見[分段取證](../information-retrieval/lexical-retrieval.md)。
5. 逐步分離 OCR字元／閱讀順序、文檔結構、數學／業務語意三項驗收；真正中文、手寫、複雜分數及公式、低品質來源需要合適資料與模型實測，不把本英語合成結果當全域錯誤分布或採用決策。
### 數學辨識不是一般文字 OCR：關係、排版、數學語意三層查證

一般 OCR 即使正確辨識大部分字元，仍未必保存上下標、分母範圍、根號範圍、括號、矩陣、分段或對齊結構。數學公式有二維關係及上下文語意；「字元看似一致」、「可重新排成很像的圖」、「對應原題的數學結構及定義域」是不同驗收目標。

實務建議：有原始 TeX/MathML/編輯模型時優先取用，不重新辨識截圖；只有圖像/手寫時保留原圖座標、辨識候選（顯式 `unknown`）、結構樹/關係圖、校對狀態、確定式及定義域。按實際用途檢查：

- **轉錄**：相鄰/上下標/分數/根號/括號的結構與原圖一致，不能僅憑低 token edit rate；保留無語意差異的支援格式同義詞正規化。
- **再呈現**：以可信 renderer 比較實際圖形，檢查重要關係是否維持，不能只看整體圖像相似度。視覺完全相同可以有不同 markup（例 `x^{2}` 和 `x^2`），不能以原字串完全一致作唯一評估。
- **教育或數學運算**：先由校對的結構建立受限數學語意/定義域，再用[符號等價驗證](../mathematical-methods/symbolic-equivalence.md)、數值反例及適當證明。不能把 OCR 結果的自信度、可解析或渲染相似當作內容正確。對分母、指數、負號、不等號、根號涵蓋範圍及圖文引用等高風險關係設明確人工校對入口；「尚未確認」不可直接作為正式題庫答案權威。

[隔離實畫實驗](../../experiments/math-ocr-semantics/README.md)：Matplotlib MathText3.10.8 渲染14個原創式，真實本機 Tesseract5.5.0 eng、PSM6與7各跑14次，SymPy1.14.0 使用獨立手建數學 AST 核對語意反例。一般 OCR 把 x² 和平面 x2 都讀為 x2，上下標 x₂ 讀為 X2；兩個巢狀分數在PSM7均空白，PSM6仍失去分數關係。分數及根號亦出現字元/結構遺失。圖像實際比較已檢視，非專用數學 OCR 模型的對照基準，不能據此評估現有專用模型。

另將符號語意刻意扁平化，四組不同式都會得到相同文字而數值在 x=3 不同：

| 原始關係 | 同一扁平輸出 | 數值反例 |
|---|---|---|
| 1/(x+1) 與 1/x+1 | 1x+1 | 1/4 vs 4/3 |
| √(x+1) 與 √x+1 | x+1 | 2 vs 1+√3 |
| −x² 與 (−x)² | −x2 | −9 vs 9 |
| 1/(x/2) 與 (1/x)/2 | 1x2 | 2/3 vs 1/6 |

此扁平化為自行構造的反例而不是 Tesseract 真實輸出；少量替換即可造成數學意義不同，反例可證不等，但單點相同不能證等價。

成熟資料與方法：
- [Deng 等人 ICML 2017 原論文](https://proceedings.mlr.press/v70/deng17a.html)：image-to-markup 以完整圖像網格對應 LaTeX 結構，注意空間和輸出順序不可一概假設由左至右；研究的圖像/字串評估與實際數學正確性仍不同。
- [CROHME 2016 主辦單位任務資料](https://tc11.cvc.uab.es/datasets/ICFHR-CROHME-2016_1/task_1_1)及[原作者論文](https://www.cs.rit.edu/~rlaz/files/icfhr_crohme2016.pdf)：評估數學符號分割、辨識、空間關係及整式；這種分層評估比只算文字 edit distance 更能診斷錯誤來源。
- 實讀 [MathWriting 固定 SHA c44fd359ce786bf536bf25f1add33835474b1036](https://github.com/google-research/google-research/tree/c44fd359ce786bf536bf25f1add33835474b1036/mathwriting) 的 archive README 與 `mathwriting_code_examples.ipynb`：InkML保留筆畫位置/時間而非符號分割；label/normalizedLabel分開，已正規化語法同義詞與版面無法呈現項目；tokenizer 對 LaTeX command 分組、其他字元逐一分組後算 edit error（命名 CER），本質仍是序列轉錄評估，非數學等價檢查。作者的分割說明為部分書寫者只在驗證/測試出現，同時另依式子分割；不可誤述全部訓練測試書寫者完全獨立。2024資料含不同來源授權 Google資料 CC BY-NC-SA4.0、Wikipedia 來源式 CC BY-SA4.0，程式 Apache-2.0；本次只讀原始碼與資料契約，未下載/使用任何資料或模型。專業模型應另用實際目標（繁中版面、印刷/手寫、掃描品質、題型）且未泄漏的評估集合驗證，不能用本小例代替。
#### 公式互通：呈現樹、內容註解與作者數學權威的契約

數學內容可用 MathML Presentation 樹表達分數/上下標/運算符佈局，Content Markup 表示運算與數學物件語意，並以 `semantics`／`annotation-xml` 的平行標記保留替代表示（[MathML3 第4、5章](https://www.w3.org/TR/MathML3/chapter5.html)）。[MathML4 2026-10-22 工作草案](https://www.w3.org/TR/2026/WD-mathml4-20261022/)另用 `intent`、`arg`輔助表達作者意圖與消歧；它主要改善數學解讀/語音導覽，不能以有 intent 保證 CAS 計算正確或現有輔具支援。草案不是全面相容性宣告。

教材及數位創作可使用同一作者權威 AST（含變數角色、型別、假設、定義域、單位、來源版本），分別產生可比較的呈現、內容、輔助閱讀資料與必要 TeX。若從外部匯入或人工編輯，保留來源及核驗狀態；同一表示重新輸出成功不證明其他表示仍一致。採修訂/摘要綁定、結構與領域驗證、必要視覺及數學差異檢查；`annotation-xml`出現不代表語意已被驗證，也不宜用不可見註解暗藏答案或改變可見式。複製/文字索引需要區分可見表示、可搜尋表示與可計算結構，不能將所有文字或不可見 Unicode 格式符號無條件移除當作中間數學模型。

[小型實際驗證](../../experiments/mathml-authority-roundtrip/README.md)（SymPy1.14.0 實際雙 printer + Python XML，無外部輸入）：

- 實數 x 與正數 x 的 Presentation 均 `<mi>x</mi>`、Content均 `<ci>x</ci>`，但 √(x²) 按原假設分別為 |x| 與 x。形式標記不一定涵蓋 CAS 已知假設；需附作者數學契約。
- `Symbol('x_2')` 與 `IndexedBase('x')[2]` 均呈現 msub、扁平文字 x2（實際標籤mi與mn不同），內容生成結構不同。這不是像素等價或所有TOOL標準相容的聲明；它暴露將普通下標名稱誤認為可索引物件的風險。SymPy這裡的 content 擴展物件不應自動假設每個交換端理解。
- 2x 的 Presentation 實際包含 `&InvisibleTimes;`，在無 MathML entity 定義的嚴格 XML 片段解析器無法直接讀取；對本例明確映射 U+2062 後可正常解析、移除它則只剩「2x」。需依輸入格式與命名空間正規處理，不使用不受限的字串替換匯入未知 XML。
- 以同一可見 1/(x+1) 配正確 content 或舊版 1/x+1 的 content，兩份 XML均 well-formed、可見樹完全相同；作者 AST 重新產生的預期標記比對拒絕舊註解，x=3的數值反例為1/4 vs4/3。這是固定規格的結構核對，不是通用等價判斷或 schema 驗證。

源碼：本機 SymPy1.14.0 `printing/mathml.py`（[固定版本](https://github.com/sympy/sympy/blob/sympy-1.14.0/sympy/printing/mathml.py)，BSD-3-Clause）：兩種 Symbol printer都以 `sym.name`拆上下標，不存完整 assumptions；presentation Indexed printer使用 `msub`，乘法 printer依係數/項目加入運算符。這些是實際印出及本機源碼觀察，不代表驗證了所有 Content MathML 標準、外部匯入、MathML4 intent 支援或實體裝置語音。原始輸出例、重現方式及限制見實驗。
