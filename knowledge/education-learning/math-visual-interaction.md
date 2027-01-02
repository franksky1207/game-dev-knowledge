# 數學圖文內容、動態幾何與多輸入互動

近退化幾何的判定、構造與座標精度另見[穩健幾何判定](../mathematical-methods/robust-geometric-construction.md)。

## 從同一個數學事實產生所有呈現

圖形若只是一張漂亮圖片，容易出現文字說三角形直角、圖上的三角形卻不是直角、標註與座標不一致或縮放後破壞比例。可重用的教育內容與數學工具不應由圖像像素推斷權威條件。

- **模型**：數值、單位、幾何物件及約束，例如三點、線的方程式（含定義域）、切點、角度、等長、平行條件或資料表。不要求每個畫面使用複雜通用CAS；有限題型可先提供幾個明確模型。
- **投影**：SVG／Canvas／印刷向量、語意文字、數據表、必要公式標註。靜態平面幾何可先使用同一模型輸出的SVG，方便標示點、線、弧、直角符號、尺度及標籤。需拖曳、相依構造或探索才加入互動幾何；不把所有題目都做成重型互動。
- **評分及約束**：對原始模型的整數、分數、允許容差或幾何性質判分；不同畫面大小、不同輸入方式與同義做法應得到同一結果。只限制點位於有效域，並避免兩點重合、共線退化、除零及浮點誤差；見[互動評量](assessment-authority.md)。不要把移動后的圖像像素當作答題真實座標。

若作為傳統講義，先固定資料模型和樣式，由程式輸出圖、題幹與答案，再檢查實際PDF／Word／列印尺寸、字型及剪裁。AI可以協助選擇適當幾何模型與標註，但不讓純生圖負責數學條件正確性，亦不可隨意重製特定第三方題目。

## 不等比例拉伸：視覺可能看似正確，而數學形狀已改變

畫面中心為 $(c_x,c_y)$，將數學座標 $(x,y)$ 映射為 $(c_x+s_x x,c_y-s_y y)$。負號因螢幕Y向下。同一組數學點不重建或重算，而是反解這個變換處理滑鼠、手指及畫布縮放。當圖的長度、角度、圓及斜率視覺本身有幾何意義，$s_x=s_y$ 才可保持比例；固定容器寬高比並不必然等比例，還需考慮數學域寬高。

- 指定必顯示域後，選 $s=\min((W-2m)/\Delta x,(H-2m)/\Delta y)$，其中 (m) 是畫面邊緣留白。若空間多出，可擴展可見域、將合法作答域另加邊界或留空，不仿造新的權威數據。座標轉換後點位與標籤再分開布局，不用縮小整張圖使文字過小。
- 對統計圖、時間序列與不同物理單位的XY資料圖，**不一定要1:1**；應明確標軸與單位。避免把縮尺造成的視覺變化冒充數值變化。
- 容器隱藏、旋轉、字型載入、設備像素比變化或從寬版變窄版時，保持模型／作答及合法域不變，等有非零容器尺寸再算投影；標籤及指標命中區以CSS像素設計，另設縮放、手勢及資源清理策略。

此類設計可參考JSXGraph 1.14.4。[固定SHA `src/base/board.js`](https://github.com/jsxgraph/jsxgraph/blob/b9e4ea3ccdea20f3b2433ccbd8258f7e603e7c5b/src/base/board.js) 的 `setBoundingBox` 先檢查是否超出最大域、非零視口，必要時保留待用bounding box；在初始不指定專屬單位情況下用較小尺度並將多出空間分配到左右／上下。留意其設定也允許既有比例或zoom延續，不能假設所有配置都會從頭強制1:1。[`freeBoard`原始碼](https://github.com/jsxgraph/jsxgraph/blob/b9e4ea3ccdea20f3b2433ccbd8258f7e603e7c5b/src/jsxgraph.js)移除事件、停止動畫、關閉更新再清理物件，並避免舊board刪除正在重用的容器內容；這是切換題目／關閉工具時的資源生命週期範例。其[官方API](https://jsxgraph.org/docs/JXG.Board_.html)還警告容器缺少尺寸約束時resize可能與CSS互相放大而無限循環。

## 選擇數學文字、輸入與幾何技術

| 需求 | 具體成熟實作 | 判斷條件 |
|---|---|---|
| 顯示大量靜態公式 | [KaTeX 0.19.8](https://github.com/KaTeX/KaTeX/tree/4b17ac0ef1737398e62fd3946dccb0c23f39dfe0)，可輸出HTML、MathML或兩者。 | 對已驗證的公式、固定樣式與有限命令，預渲染或較簡潔的數學呈現可列入候選；本輪未測相對載入效能，不聲稱最快。 |
| 需要公式細粒度報讀、點讀及更多可及性能力 | [MathJax 4.1.2](https://github.com/mathjax/MathJax-src/tree/df47dee9b6f0dac7f677cd3784da3445f2a28270)，[4.1數學可及性](https://docs.mathjax.org/en/stable/basic/accessibility.html)說明語音、Braille、子式探索、放大等功能。 | MathML不等於完全語意正確或閱讀器覆蓋；需要相應語言、實際瀏覽器及輔具組合驗收。大型公式需按需載入，測量CPU及記憶體，不能只靠功能表採用。 |
| 需要允許使用者編輯數學運算式或分數根號 | [MathLive 0.112.1](https://github.com/arnog/mathlive/tree/94a552714057e5a2fb2325f5105812be7ba6f67e) 的互動mathfield、[可配置虛擬鍵盤](https://mathlive.io/mathfield/guides/virtual-keyboard/)；可使用數學輸入、LaTeX／MathJSON等序列化。 | 顯示器不等於數學輸入器，輸入器也不是評分正確性保證。手機軟鍵盤占畫面，允許物理鍵盤、合法符號、選取、退格、輸入錯誤回復。分開解析、正規化與評分，若只需整數勿引入整套輸入器。 |
| 靜態圖解、印刷、簡單數值拖曳 | SVG、原生HTML及少量幾何算術。 | 小型模型依賴低、印刷及可目視驗證，跨裝置及語意需自己處理。大量互動、依賴關係、三角形構造和函數探索可比較JSXGraph或其他專用工具，而非持續堆疊手工方法。 |
| 互動題目（可編輯觀察及評分） | [Khan Perseus固定版本](https://github.com/Khan/perseus/tree/8f505194cda9e553b1ab77b5782b5a448c4604da) 將不同幾何互動、資料、圖形視圖、作答及評分分開。 | 可以學習元件責任，但產品需要自己的內容規格、已判定數學條件及安全邊界。 |

### 原始碼實際核對的工程細節

- KaTeX [`Settings.ts`](https://github.com/KaTeX/KaTeX/blob/4b17ac0ef1737398e62fd3946dccb0c23f39dfe0/src/Settings.ts)提供 `strict`、`trust`、`maxSize`、`maxExpand`，包含macro展開上限。[`安全文件`](https://katex.org/docs/security)明示不可信輸入須限制會改HTML屬性或載入外部資源的命令、處理巨型內容及巨集，錯誤訊息中的原始TeX也可能未轉義。不要容許任意HTML、共用跨使用者可突變巨集或無條件允許URL；顯示成績必須與解析／評分狀態分離。
- MathJax [`semantic-enrich.ts`](https://github.com/mathjax/MathJax-src/blob/df47dee9b6f0dac7f677cd3784da3445f2a28270/ts/a11y/semantic-enrich.ts)在編譯與排版之間增強語意MathML結構；[`speech.ts`](https://github.com/mathjax/MathJax-src/blob/df47dee9b6f0dac7f677cd3784da3445f2a28270/ts/a11y/speech.ts)利用 worker 協調非同步語音／Braille，結果附至元件且有錯誤或detach處理。可借鑑**視覺與可及性衍生狀態分開計算、卸載後忽略過期工作**。這不是所有內容都應交worker；先測跨執行緒成本。
- MathLive [`mathfield-element.ts`](https://github.com/arnog/mathlive/blob/94a552714057e5a2fb2325f5105812be7ba6f67e/src/public/mathfield-element.ts)提供 `getValue(format,range)` 型別與 `setValue`，處理model初始化前的延後狀態及相同value不重寫等細節。當旋轉或切換題目，不必每次重建輸入元件；保留答案及選取位置，確切恢復契約需針對產品測試。

## 互動可及性不能只加 alt

Perseus 的 [`use-draggable.ts`](https://github.com/Khan/perseus/blob/8f505194cda9e553b1ab77b5782b5a448c4604da/packages/perseus/src/widgets/interactive-graph/graphs/use-draggable.ts)依逆視圖／使用者變換處理畫面與數學座標；同一拖曳邏輯可收到方向鍵，用事先允許的目標或snap找合法點，並避免keyup重複移動。來源的MIT註記亦指出部分衍生自Mafs，因此移植需保留相應授權。[`accessible.ts`](https://github.com/Khan/perseus/blob/8f505194cda9e553b1ab77b5782b5a448c4604da/packages/perseus-core/src/widgets/interactive-graph/accessible.ts)對量角器、特定背景圖、無描述的固定圖形有不同可及性判斷。官方[screen-reader實作及記錄](https://github.com/Khan/perseus/blob/8f505194cda9e553b1ab77b5782b5a448c4604da/packages/perseus/src/widgets/interactive-graph/__docs__/notes/screen-reader.md)清楚分開已交付和未完成項目，列Windows／Mac的報讀器與瀏覽器矩陣，當時仍不支援移動端報讀器手勢衝突。不能把上游功能當本產品無障礙驗收。

多輸入共用資料：拖曳可快速探索，鍵盤、可聚焦精確控制或原生數字欄讓不能拖曳的人操作；圖形位置和其語意關係需要實際文字描述、圖例及有意義的更動通知。依 [WCAG 2.5.7 Dragging Movements](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html) 提供不必使用拖曳的單指替代方式（除非拖曳是本質要求），鍵盤可操作另外驗證。不要為了「可及」直接揭露答案；若任務要求從圖形自行判斷，補充文字須對應原圖可取得的觀察資訊及量測目標，不偷偷多給推導，亦不因題目顯示MathML便假設身心障礙者具相同資訊。

對評量內容，等價資訊不是將待求結論說出。[WCAG 2.2 SC1.1.1](https://www.w3.org/WAI/WCAG22/Understanding/non-text-content.html)區別一般替代文本的等價目的與特定感官測驗例外；[ETS公平性資料](https://www.pt.ets.org/pdfs/about/fair-tests-and-communications.pdf#page=79)提醒分辨構念必要的特性與無關障礙；[DIAGRAM Center Mathematics](https://diagramcenter.org/specific-guidelines-g.html)提醒符號朗讀方式可涉及待測技能。一般幾何推理給相同已知點與關係，不直接揭露待求答案；真正測視覺辨識／符號解讀的題目需另研究等效題或合理調整，不能假稱兩者構念相同。以上為來源及方法推導，未做真人公平性或效度研究。

## 本庫隔離實證：圖形不失真、答題不失效

[幾何視圖原型及實測](../../experiments/geometry-view/README.md)使用同一組原始數學點、簡單圓及直線，測原生輸入及拖曳，兩種投影各六視口（12 Chromium context）。等比例投影的圓寬高比全部1.0，包括旋轉；分別延展X、Y在實測一般視口結果為0.859375～2.688965（旋轉後可至0.661920）。兩版本同一實際斜率判分；等比例視圖不是因改評分而成功。

首輪透明SVG手柄觸控拖曳實際出現pointercancel，位置不更新；改用同步座標的局部透明HTML命中區，該區禁止捲動手勢、非命中區不全域禁手勢，再加原生數字及按鍵替代。12場景重新通過Chromium滑鼠、CDP合成觸控、按鍵、數字及旋轉后模型保留。截圖也暴露另一取捨：等比例版短橫式圖形區保留左右空白且控制需垂直捲動，並未全面解決小螢幕UX，未驗所有標籤互撞及近距幾何。對可閱讀性應比較顯示區在實際實作中的安排，不用拉伸重要幾何填滿畫面。

## 作者圖可畫出，不代表題目有唯一答案

[OpenStax Algebra and Trigonometry 2e §10.1](https://openstax.org/books/algebra-and-trigonometry-2e/pages/10-1-non-right-triangles-law-of-sines) 的SSA三角形說明了同一組兩邊與非夾角可以有0、1或2種形狀；反正弦的主值不足以枚舉另一個可能角。更一般地，單一合法圖就是存在性見證，並不能證明唯一性、題目沒有贅解、所有條件必要、或答案列表完整。

一種可重用的題型設計流程：先依目標能力產生參數，獨立求解與驗證所有可能分支，再逐題檢查所問量的值集合及顯示精度。**構造解唯一與所問量唯一不同**：鏡射構造可能有兩個不同座標，卻同樣滿足所求長度；反之固定一張圖可能隱藏另一個合法的答案。多解題可保留全部解；原本要求唯一答案的題不能任意加隱藏條件，應讓參數重新取樣或明寫新條件。選擇題還需檢查干擾選項是否也合法、取整後是否相同，以及替代圖文不得暗中限定分支。

原創[SSA作者驗證實驗](../../experiments/ssa-authoring/README.md)：令已知角方向有 cos α=c, sin α=s>0，已知 b 為 A 到 C 長度，未知 x 為 A 到 B 的長度。取 A=(0,0)、B=(x,0)、C=(bc,bs)，已知 a 為 BC。由距離平方得到

$$(x-bc)^2=a^2-b^2s^2.$$

判定非負的判別量及根的正負即可，不必先算反三角函數或實際開根。正切點只算一次、x=0不構成三角形。作者用正弦／餘弦為有理數的六方向、a,b∈1..30，得到5400組候選；圓交點根符號與獨立高度分類完全一致。其中345組為二解，單用asin主值全漏第二解。在銳角 cos=12/13,sin=5/13 的900組，雖嘗試β與π−β兩分支，浮點直接以角度相加判斷仍有30組不一致（零第三角的退化邊界）。不意味所有float演算法會有此錯，僅指本實驗的直譯策略。這些為合成原創驗證，沒有正式教材或施測。一般代數數構造可考慮帶隔離區間的精確表示：[SageMath官方代數數文件](https://doc.sagemath.org/html/en/reference/number_fields/sage/rings/qqbar.html)說明用近似區間先證不等、必要時再精確計算；區間含根及其唯一性本身也要有效，不能把未驗證區間當證據。此次只查文件，沒有執行Sage；任意角、三角超越數、一般多變數約束仍需不同且有證據的求解器。

資料來源2027-01-03查閱官方教材及文件；未複製教材題目、圖或第三方程式。與[精確幾何構造](../mathematical-methods/robust-geometric-construction.md)及[符號等價及定義域](../mathematical-methods/symbolic-equivalence.md)交叉使用，保留構造分支而非僅依賴視覺。


## 函數圖的拓撲不能由取樣自動猜出

原始函數的定義域、極點、分段區間及端點歸屬，必須進入圖形模型。直接算有限取樣點再畫連續折線，會跨越未抽到的極點、可去不連續或不相等的左右極限；把小數距離或高度差超過門檻的段落切掉也會錯刪陡峭但連續的圖。對原本是離散時間資料，像同樣「缺失」的點也可能有不同語意：沒有觀測、確定為0、尚未到時間、依法不允許顯示等應分開。

參考 [Wolfram Exclusions 官方文件](https://reference.wolfram.com/language/ref/Exclusions.html)（2007／2016更新）設計把顯式排除條件與可自動分析的不連續／奇點分開，品質及效能模式可能改變自動排除行為；[SageMath 2D plotting 官方文件](https://doc.sagemath.org/html/en/reference/plotting/sage/plot/plot.html)分開adaptive refinement深度、指定exclude及偵測極點等策略。[Matplotlib官方缺值範例](https://matplotlib.org/stable/gallery/lines_bars_and_markers/masked_demo.html)則說明NaN或mask會打斷折線，刪除點再連線不會產生斷點。這些是官方方法，不是任意函式、取樣版本或輸出圖都保證正確。

建議順序：
1. 有明確模型，先解析求出定義域及各連續分支（原始式未化簡的分母限制也要保留，見[符號等價](../mathematical-methods/symbolic-equivalence.md)）。
2. 在各分支內獨立取樣並按螢幕誤差做自適應細分，設定深度／資源上限。到達不確定區時可中斷並標記未知，不自稱不存在奇點。分支內取樣密度與跨分支禁止連線是兩種不同契約。
3. 端點包含／排除以實心／空心點及必要文字或資料語意呈現。若端點接近或超出視域，可放大、局部圖、另列條件，不把空點塗成實心。漸近線若必要另有樣式，不冒充函數值。
4. 驗證向量路徑真正有斷開、縮放維持域、端點恰好在視窗邊界、教師與學生版都從同模型輸出；若未知黑箱函數只做有限觀測，不能聲稱證明連續性及全部極點。

[本庫隔離實驗](../../experiments/function-domain-plot/README.md)，使用既有 Matplotlib 3.10.8，四組原創函數生成實際[比較圖](../../experiments/function-domain-plot/comparison.png)。11點直接折線讓極點、空點及跳躍三種各出現一條錯誤跨切分點線段；固定Δy>3限制消除了極點跨線，卻仍錯畫空點、跳躍，並把真正連續的60(x−0.17)全部10條線段刪光。明確定義域分支及端點標記的三個斷例跨切點線段全0、連續線保留全部10段。實驗中的斷點由作者明確提供而非自動尋找；分段圖用較密取樣，不是效能公平比較或通用解析算法。已目視實際成圖；無真實學生、印表、輔具或正式產品驗收。查閱2027-01-03，未執行Wolfram或Sage，Matplotlib本機既有套件；未複製教材或來源圖。

本機實碼補查：Matplotlib 3.10.8 的 [Line2D.recache](https://github.com/matplotlib/matplotlib/blob/v3.10.8/lib/matplotlib/lines.py#L686)、[cbook._to_unmasked_float_array](https://github.com/matplotlib/matplotlib/blob/v3.10.8/lib/matplotlib/cbook.py#L1347) 將mask轉NaN再組浮點路徑；[Path.iter_segments](https://github.com/matplotlib/matplotlib/blob/v3.10.8/lib/matplotlib/path.py#L367)、[Path.cleaned](https://github.com/matplotlib/matplotlib/blob/v3.10.8/lib/matplotlib/path.py#L490) 在remove_nans開啟後由清理器採MOVETO跳過缺失處。其子範圍優化會為搜尋用x擷取索引另建插值數組，不能因此以為渲染頂點皆應被插值：[原始碼行為隔離驗證](../../experiments/function-domain-plot/path-results.json)用實際Path.iter_segments(remove_nans=True,simplify=False)比較，NaN／mask均2 MOVETO、0 LINETO；刪樣本則1 MOVETO、1 LINETO；兩側支各兩點加斷點後2 MOVETO、2 LINETO。這是實際清理路徑指令交叉證據，與前一實驗原始有限頂點的比較互補；不驗證其他瀏覽器或所有轉換／插值模式。來源為本機套件原碼及版本對應連結，未下載安裝。

## 來源、授權及限制

2027-01-02查閱。JSXGraph 1.14.4 [package](https://github.com/jsxgraph/jsxgraph/blob/b9e4ea3ccdea20f3b2433ccbd8258f7e603e7c5b/package.json)為MIT或LGPL-3.0-or-later雙授權；KaTeX 0.19.8 [LICENSE](https://github.com/KaTeX/KaTeX/blob/4b17ac0ef1737398e62fd3946dccb0c23f39dfe0/LICENSE)為MIT；MathJax 4.1.2 [LICENSE](https://github.com/mathjax/MathJax-src/blob/df47dee9b6f0dac7f677cd3784da3445f2a28270/LICENSE) Apache-2.0；MathLive 0.112.1 [package](https://github.com/arnog/mathlive/blob/94a552714057e5a2fb2325f5105812be7ba6f67e/package.json)記載MIT（此次另嘗試取得根LICENSE路徑404，正式導入仍須查看完整授權與相關字型、依賴）。Perseus固定SHA MIT已核對。引用設計原理與源碼位置，未安裝或執行上述外部程式；本庫原型完全獨立、無外部內容或題庫。真實Safari/Android/報讀器、教育成效、實際教材匯出及遊戲整合未驗證。
