# 自適應圖表、標籤碰撞與重要資訊保留

適用於時間序列、遊戲地圖／成長圖、數學教學圖、數據儀表板、過程時間線。不應用「縮小字」「藏掉每兩個標籤」「把畫布拉成另一比例」套用所有圖。資料、座標映射、資料點與文字呈現要分離：減少不必要的軸標籤不代表刪除資料；但名目類別或重要事件名稱被刪除，可能真的喪失理解所需資訊。

## 可重用的資料／尺度／標籤流程

1. 先根據使用目的定義資料與尺度（線性、對數、時間、名目類別等），區分確切觀測、估計、推導、遺失資料及觀測單位。數學圖須尊重資料座標及必要等比例，不能用 CSS 任意壓扁後誤讀斜率或形狀。
2. 依可用空間、資料範圍及精度要求計算主要刻度及候選文字；數值不要因視口而改，格式可能改（小數、千分位、單位）。以可讀刻度約1、2、5×10的整數次方為起點，不要求精確刻度數量。零值、界點、臨界值與任務要求需另保留；對數尺度不可將0放入定義域。
3. 以實際字型、字級、格式化輸出及目標渲染器量測邊界（SVG getBBox、Canvas measureText 或 DOM 幾何），區分實際字形、包絡及可點範圍；保留留白。中文、符號、大單位／負號／小數位改變可能令「同樣數量」需要不同空間。
4. 數值軸的等間距刻度通常可減少重覆標籤；類別／非連續關鍵事件通常不可任意省略，因為使用者無法從相鄰刻度推回消失文字。必要時改直向、兩層標籤、分頁、摘要加資料清單等方式，但不因此改變數據。
5. 具衝突時不能一律追求最多個標籤；先確認裝飾、一般參照、事件名稱、回答所需資料、端點等資訊權重。若必須同時顯示的資料本身不能容納於一列，明確改用其他構圖，而非默默隱藏。重要事件與原始點間距近時允許以引線解決，不任意改資料位置。配合色彩之外的形狀、標註、文字及替代資料。

## 原始碼確認：D3 與 Vega 系列

2027-01-02 查閱固定快照，沒有安裝或執行其程式庫，也未測試整套圖表引擎。

- [d3/d3-array 24c015e](https://github.com/d3/d3-array/tree/24c015e4d894ee44af6cf6a2cc9e300b1885b0d9)，該 SHA 的 LICENSE 文字允許使用、複製、散布但要求保留版權告示與授權（ISC）。[src/ticks.js L1–43](https://github.com/d3/d3-array/blob/24c015e4d894ee44af6cf6a2cc9e300b1885b0d9/src/ticks.js#L1-L43) 先由 (stop-start)/count 猜步長，依 log10 與幾何中點 sqrt(2)、sqrt(10)、sqrt(50) 選擇1、2、5、10倍率；小於1的刻度用負逆步長表示，透過整數 index 生成而非反覆相加浮點，並校正邊界。處理逆序及相同端點。刻度數是近似需求，格式化另處理；不是所有幾何座標都該自動取整。
- [vega/vega-lite e433b8f](https://github.com/vega/vega-lite/tree/e433b8f5db0b4e3e5873ccfaef2f6cf60895dc07)，依快照 LICENSE 的 BSD-3-Clause 條件。[src/compile/axis/properties.ts L278–340](https://github.com/vega/vega-lite/blob/e433b8f5db0b4e3e5873ccfaef2f6cf60895dc07/src/compile/axis/properties.ts#L278-L340) 的 defaultLabelOverlap 不自動省略一般 nominal／ordinal 標籤；log/symlog 使用 greedy；未指定刻度的連續非 log channel 在一般情形採 ceil(size/40) 的尺度自適應表達式，bin、time unit、整數格式有特殊處理。這是其編譯器預設，不是普遍最佳40px 間距。
- [vega/vega b6d05c9](https://github.com/vega/vega/tree/b6d05c97373244f87c3908ba7349715868a79a6b)，BSD-3-Clause。[Overlap.js L7–54、L116–141](https://github.com/vega/vega/blob/b6d05c97373244f87c3908ba7349715868a79a6b/packages/vega-view-transforms/src/Overlap.js#L7-L54) 用 scenegraph bounds（加 separation）測碰撞；parity 每隔一個刪減、greedy 比對上一個可見標籤；後處理可刻意保留第一與末端附近項目，即使仍有碰撞，[L116–141](https://github.com/vega/vega/blob/b6d05c97373244f87c3908ba7349715868a79a6b/packages/vega-view-transforms/src/Overlap.js#L116-L141) 另作 boundScale 裁切及更新 mark bounds。故不能把這類 overlap 開關視為「任何空間中保證零碰撞」。

[官方 Vega-Lite Axis](https://vega.github.io/vega-lite/docs/axis.html) 與 [Vega Axes](https://vega.github.io/vega/docs/axes/) 的可調 labelOverlap、labelSeparation、labelFlush、tickCount、values 亦說明呈現與資料尺度的介面契約。是否使用 Vega、D3、SVG、Canvas、原生表格或其他方案須按圖表複雜度、包體、機能與原架構另議。

## 自行推導：優先資訊固定的單列區間排程

對素材地圖、關鍵事件時間線或較長圖表，標籤衝突可抽象為一維帶間隔區間 [left,right]。先驗必保留標籤均互不相交；若不成立，回傳不可行及原因，改構圖。將與必保留標籤相撞的非必保留項排除，其他項依右端排序，標籤具有用途權重（一般文字／實驗要顯示的關鍵、資料精度需求）。可用加權區間排程 DP：

- 對第 i 項找最後一個相容項 p(i)；
- 最佳子問題 F(i)=max(F(i−1), weight(i)+F(p(i)))；
- 回溯得到無碰撞且該權重假設下最有價值的單列集合。

一維、已排序區間與確定間距時正確；可用二分搜尋 p(i) 提升成本，非強制需要。**這是幾何最佳化，不是玩家閱讀或資訊價值的客觀評分**。若權重不合理，仍可能出現無用、語意不連續的結果；依場景訂定必保留條件、不引入內容偏誤。多行文字、旋轉、引線、2D 任意圖形、動態視角另需解法。本法未直接套用到遊戲場景或正式題目。

[隔離實驗](../../experiments/chart-label-placement/README.md)以4種合成資料（線性刻度、對數刻度、具名時間線、兩必要項太接近），4寬320／390／844／1280、實測 Chromium SVG 字寬、6px 間隔，比較全部標籤、簡化 parity、greedy 與上述加權法。刻意保留有不可行情境的樣本，共16種布局×4策略：

| 方法 | 16布局的實際相撞對數 | 隱藏必要標籤數 | 宣告不可行布局 |
|---|---:|---:|---:|
| 全部文字 | 139 | 0 | 0 |
| parity 簡化 | 0 | 20 | 0 |
| greedy 簡化 | 0 | 12 | 0 |
| 硬性必要前提＋加權排程 | 0（可行12布局） | 0（可行12布局） | 4 |

390px對數案例：greedy 與加權法都保留12個標籤，但 greedy 僅保留2/3必要刻度，加權法保留3/3；具名時間線兩法都保留5個，greedy 3/4，加權 4/4。不可行案例應採另一種呈現；尚未實作該完整設計。實驗用自造 parity/greedy 簡化比較，未測 Vega 原套件，也未宣稱其必保留行為與本實驗相同。這是標籤排程的實際幾何證據，不是數據完整性、學習成果、遊戲可玩性或所有裝置的可讀性證明。

## 教育、可及性與資訊責任

[WAI Complex Images](https://www.w3.org/WAI/tutorials/images/complex/) 提醒圖表需等價短描述與適當長描述、圖例／數據關係及可操作的替代資訊；[WAI Tables](https://www.w3.org/WAI/tutorials/tables/) 說明語意表頭/資料對應。圖表的 alternative 可使用原始資料表、描述及互動點，不只是一段「這是圖表」。若題目本身測量某關係，描述必須提供等價觀測資料而非直接洩漏推理答案，區分視覺辨識與通用知識題；參見[首次體驗與內容閱讀](../ui-ux/first-time-experience.md)。保留不靠 hover 的數值查詢、鍵盤/觸控、必要精度與比例；驗證使用者能用相同資料達成閱讀任務，不能只量零碰撞。


## 二維圖解的局部布局：固定數學物件，求完整標註見證

一維加權區間排程無法直接解二維點標籤問題。對所有必須保留的幾何點名、邊長、角度符號，可把每項候選位置視為離散選擇，為其分配實測文字邊界、畫面內位置、相對錨點，排除遮擋點／線／區域的候選以及互相衝突的候選對。每項必要標註恰選一個，不移動數學圖的固定錨點；其餘可選樣式（候選排序、引線長度、左右平衡、離原位置的位移）才是最佳化目標。若無完整解，重新擴充距離、標籤區域、引線路徑或改呈現（例如局部圖），不可把任一必要標註悄悄省略。

經典研究 [Christensen、Marks及Shieber，1995，An empirical study of algorithms for point-feature label placement](https://dash.harvard.edu/entities/publication/73120378-7f0c-6bd4-e053-0100007fdf3b) 探討點標籤自動排版的組合演算法與品質／成本；對固定候選位置的任務，完整見證與低成本求解有不同取捨。此處以獨立實驗推導簡易分支搜尋：先對候選少的標註分配，遇衝突可回溯；找到全套合法見證後，以候選順位總和等明定目標比較，有目前最好合法解可裁去不可能改善的分支。候選數及互斥很大時，可再研究布林／整數求解、空間索引或近似方法，不把簡單暴搜擴為無上限執行。有限候選集無解不等於所有連續布局不可能。

[隔離實驗](../../experiments/diagram-label-layout/README.md)使用本機 Matplotlib 3.10.8 的實際renderer量測6個含下標符號的字寬高、每個點8方向候選並留安全邊界，100組刻意密集的點、280×180px畫面；固定所有數學錨點，排除遮擋點、標籤重疊及越界。普通greedy完整64/100、先選候選最少的greedy 82/100、完整分支搜尋96/100，最大143搜尋節點（僅小樣本）。四個未解應標記此候選集無解，再改構圖。輸出[實際圖](../../experiments/diagram-label-layout/comparison.png)、[數據](../../experiments/diagram-label-layout/results.json)；逐個核驗已繪出的文字真正落在其預留框內，並目視代表性布局。這些是原創點群的幾何實驗，沒有證明引線不相交、不遮擋任意幾何邊、真人閱讀能力，沒有重用外部圖或程式，也沒有在真遊戲／正式試卷使用。2027-01-03；與[數學圖形](../education-learning/math-visual-interaction.md)、[幾何構造](../mathematical-methods/robust-geometric-construction.md)共同使用。

進一步加入數學圖的真實邊線約束：沿用100組點群，每6點連成兩個三角形，以文字盒擴張1px防止遮擋線段，用兩種獨立表示（slab裁切、方向符號和邊線交點）交叉核對77,322次。[實證](../../experiments/diagram-label-layout/edge-results.json)：原96個點標記解中74案仍遮擋邊線（195處），加硬條件後原距離候選僅70/100可行；不縮圖、不移點、不藏字，增加標籤三層候選距離7/20/34px後100/100可行。[實際比較畫面](../../experiments/diagram-label-layout/edge-comparison.png)以同視域顯示只看點的解如何遮住邊、近候選無解、擴展候選完整解，12個實際文字盒量測亦通過。此處擴展候選只避免文字／點／邊衝突，沒有檢驗引線與邊線／其他引線相交、三角形填色、視覺上歸屬是否明確、角度符號，不能據此宣稱完整數學圖面品質。它說明硬性保留與「允許更遠標籤」是可先後決定的兩層契約；如果仍無解應改布局，不讓作者事實遷就畫面。
