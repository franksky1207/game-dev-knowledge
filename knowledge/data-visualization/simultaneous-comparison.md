# 同時對照的資料結構、差值語意與響應式比較

## 比較不是閱讀三份獨立詳情

產品規格、研究方案、學生數據、角色裝備或其他候選選擇常要求使用者同時找出相同度量下的差異；把桌機表格轉成手機三張各自完整的垂直卡片，雖可正常捲動、無文字截切，卻可能摧毀比較資訊的可見關係。若真實任務要求「A與B各是多少、差在哪、誰在何項有取捨」，應讓同一度量的共同基準、候選與差值自然對齊；不能把任務變成閱讀、記住上一張、再捲下一張。

## 資料權威與差異的實際含意

- 比較使用同一 metric ID、型別、單位、精度、時間或狀態條件。對多個候選採同一固定 baseline；更換基準是明確操作，而非每次排序偷偷換掉。
- 原始資料和比較顯示分離：表示百分比的資料可用整數 basis points（依精度選擇），比較時以相同尺度取差，顯示「百分點」；83%→91.25% 是+8.25百分點，不等於相對增長8.25%。不同單位須換算至同量綱、保存原始單位及對照條件。日期／資料版本不同則先區分，不取出任意合成差值。
- 零、無資料、不適用、尚未取得、失敗、非法值是不同狀態。不能以0代替 null，也不能給不存在的資料計算「提升百分比」。新增有0值的資料仍可以是「新增資料」，不能混同原本0。
- 正負差值不必然是優劣：費用、延遲與時間可能越少越好，成功率可能較高更好，也有越接近某範圍越好的量、不具評價方向的統計。除非有領域既定語意，不要全部綠升紅降與綜合排名；先呈現實際數值、差異與條件。比較全身／全局效果與個別部件值也要維持各自範圍與上限。
- 可選「只看差異」必須有清楚篩選狀態及顯示全部的方式。隱藏的是呈現，不是正式資料、候選、擁有或選擇狀態。操作中的已選 ID、欄位 ID、目前可見順序、排序、提交命令是不同責任；不得使用目前第 n 列當實際 ID。

## 成熟 headless 實作與語意規範

2027-01-02 查閱 [TanStack Table fd32d8e](https://github.com/TanStack/table/tree/fd32d8eaf8140fc2c1eba45fa923d50c171a0cf4)（MIT，package.json 9.3.8）；僅原始碼與官方文件，未安裝或執行其程式。

- [Rows Guide](https://tanstack.com/table/latest/docs/guide/rows) 區分 row.original、accessor、row.id 及 display index；資料顯示依排序、過濾、分組而改變時，穩定 ID 應獨立於陣列位置。[rowSelectionFeature.utils.ts L110–157](https://github.com/TanStack/table/blob/fd32d8eaf8140fc2c1eba45fa923d50c171a0cf4/packages/table-core/src/features/row-selection/rowSelectionFeature.utils.ts#L110-L157) 依 row.id 更新選擇 map，未符合條件的子項也有特別處理。對動態清單、資料表及比較候選而言，選擇本身不應由 DOM 可見列決定。
- [columnSizingFeature.utils.ts L66–107](https://github.com/TanStack/table/blob/fd32d8eaf8140fc2c1eba45fa923d50c171a0cf4/packages/table-core/src/features/column-sizing/columnSizingFeature.utils.ts#L66-L107) 以欄 ID 的 sizing 狀態與設定求 pixel 寬和 min/max，並前後累積 offset；[L253–285](https://github.com/TanStack/table/blob/fd32d8eaf8140fc2c1eba45fa923d50c171a0cf4/packages/table-core/src/features/column-sizing/columnSizingFeature.utils.ts#L253-L285) 遞迴加總 leaf headers。邏輯欄寬必須與實際 CSS 幾何一致，否則 pinned columns、header、cell 會移位；設計寬不是實測文字或欄寬。
- [columnPinningFeature.utils.ts L45–76](https://github.com/TanStack/table/blob/fd32d8eaf8140fc2c1eba45fa923d50c171a0cf4/packages/table-core/src/features/column-pinning/columnPinningFeature.utils.ts#L45-L76) 以欄 ID 與 leaf 群組分配起始/結束 pin region；[L195–266](https://github.com/TanStack/table/blob/fd32d8eaf8140fc2c1eba45fa923d50c171a0cf4/packages/table-core/src/features/column-pinning/columnPinningFeature.utils.ts#L195-L266) 生成對應可見 cell。headless 的狀態及 geometry helper 並不自動提供符合 WCAG、不同字型或不同裝置的表格呈現，使用端仍需實作正確語意與互動。
- [W3C WAI Table Tutorial](https://www.w3.org/WAI/tutorials/tables/)、[Two Headers](https://www.w3.org/WAI/tutorials/tables/two-headers/)、[Multi-level Headers](https://www.w3.org/WAI/tutorials/tables/multi-level/) 強調 row/column header 的關係、複雜群組的 id/headers 或適當重新組織，以及不應以視覺格式假裝存在資料表語意。[Tips and Tricks](https://www.w3.org/WAI/tutorials/tables/tips/) 提醒響應式需保留資料、不可單純 overflow:hidden 裁掉表格。可用橫向捲動維護真二維關係，但要確認核心比較真的可同時進行。

不必因這些原理新增 TanStack 依賴；原生 HTML table 能涵蓋大量非互動式比較，有複雜編輯、排序／選擇／虛擬化才考慮對應能力。

## 空間方案與實際 Chromium 驗證

[原型、腳本、三張390px比較畫面及數據](../../experiments/simultaneous-comparison/README.md) 以三方案×11度量的合成資料，在6視口比較三策略，保留16px共同字級、baseline、精確數值／差值及同一個「只看差異」操作；每次將同一度量的基準欄捲動到畫面中，再確認三個資料格是否實際在視口，以及三方案標題是否仍可見。主張幾何及資訊識別證據，沒有真人閱讀測試。

| 實際可同時看到三值的度量 (11項) | 三份卡片（窄屏逐張） | 固定四欄（度量＋3方案、內部可橫捲） | 自適應共享比較（窄屏度量標題置上、三值並排） |
|---|---:|---:|---:|
| 390×844 | 0/11 | 0/11 | 11/11 |
| 320×720 | 0/11 | 0/11 | 11/11 |
| 1280/1440寬、844/1024短橫 | 11/11 | 11/11 | 11/11 |

在寬螢幕三值可同時顯示卻不一定知道該值是哪個候選：當捲動到較後度量，普通卡片可同時看到三值及三標題的數量，桌機僅5/11、短橫向2/11；固定矩陣的桌機11/11但短橫向3/11及2/11。自適應版 sticky heading 改置於適當可捲區作用域，六視口各11/11兩者同時可見。固定矩陣在窄屏不產生外頁 overflow，但有內部橫向捲動，說明「零外頁溢出」完全不足以驗收比較任務。此差異源自各候選明確不同呈現和 scroll container 設定，不表示所有卡片或固定表格都不能補強標題。大矩陣如果確需橫捲：pin 重要對照、保留列頭與欄頭、標示有更多欄、驗 sticky offsets 及焦點遮蔽，不必勉強全欄同屏。

三種布局共18輪；全量33格、只看差異時27格（9度量），返回全部33格；實際值／差值由同一資料程式生成。null/0、百分點差值與未知資料不被篩選邏輯混同；沒有整頁水平溢出、欄值局部水平溢出或 JS error。自適應候選窄時逐 metric 區塊，較長垂直閱讀但每一列保持共同參照；未證明真人操作速度、輔助技術、極端長文字/任意欄數或高頻交易。CSS 改 table display 可能影響某些 AT，即使保有 HTML/role/scope，也須實際驗證，不可宣告全面合規。

交叉連結：[自適應多面板](../ui-ux/adaptive-pane-architecture.md)；[混排與語意原子](../ui-ux/cjk-typography.md)；[焦點連續性](../ui-ux/interaction-continuity.md)。
## 統計比較的分母與資料血緣

能重新匯出同一張表、圖或成功率，並不保證計算對象正確。從原始研究、問卷、教學評量、事件記錄或遊戲實驗產生比較資料時，記錄兩類依賴：直接參與數值計算的欄位（例如成功結果），以及間接決定哪些資料被計入的欄位（資格、篩選、聯結、分組、排序後去重）。[OpenLineage 1.52.0欄位血緣](https://openlineage.io/docs/1.52.0/spec/facets/dataset-facets/column_lineage_facet/)明確區分直接轉換/聚合與間接JOIN、GROUP_BY、FILTER等。它提供欄級描述，不是個體成員正確性、資料真實性或統計適切性的保證，也不必為小型研究導入整套平台。

- 先明寫觀測單位、穩定ID或複合鍵、觀測時間範圍、資格規則、實際分母及未知結果政策。空值不得默認等同0、未符合資格或不存在；無人與有人但無觀測是不同狀態。比例至少保存分子/分母及必要排除計數，分母0應標示不可計算。
- 聯結前申明1:1、1:m、m:1或有意m:m及鍵的唯一性、空鍵匹配規則；聯結後核對匹配/未匹配/新增或流失ID，不要只對比列數。對有意展開的一對多資料，在事件、個體或權重適當層級計算分母；不能讓某個體因連到更多資料列被重覆計入。
- 以人／事件加權的整體率等於分子總和除分母總和；各組率等權平均是另一個合法指標，但不等於整體個體率。兩者及空組策略都需預先定義，不可因某個數字更好看才改口徑。
- 對可查證的研究結果，保存來源固定版本或原始內容摘要、實際解析/型別設定、轉換程式版本、關鍵參數、套件版本、階段筆數、成員指紋和排除原因、產物檔案摘要。若排名、去重或第一筆依順序決定，另保存順序契約；集合指紋不能驗證順序。涉及私人記錄，限制明細及識別碼存取；公開表只保留必要聚合，不將低熵資料雜湊當匿名化。
- 相同來源SHA與相同結果可以是必要證據，不足以證明方法正確；同數量甚至同均值也可能換了不同成員。檢查明確反例、實際join基數、分子分母、無觀測和真零的個別預期，必要時用獨立方法交叉比對。將[型別化交換及公式重算](../document-publishing/structured-document-conversion.md)和[資料來源追溯](../ai-engineering/artifact-provenance.md)與統計口徑分開。

依本機 pandas 2.2.3 原始碼（BSD-3-Clause，2027-01-03實讀 `pandas/core/reshape/merge.py` 1632起 `_validate_validate_kwd`、942起 `_indicator_post_merge`；`pandas/core/groupby/groupby.py` 3082起 `sum`、2985起 `size`），merge的validate主要檢查指定側鍵是否唯一，indicator依兩側是否存在生成分類；m:m不做唯一性檢查，空鍵匹配另有自身語意。[2.2.3 SQL對照](https://pandas.pydata.org/pandas-docs/version/2.2.3/getting_started/comparison/comparison_with_sql.html)及[2.2.3 groupby契約](https://pandas.pydata.org/pandas-docs/version/2.2.3/reference/api/pandas.DataFrame.groupby.html)記載空鍵及dropna預設，observed預設也曾宣告變更，不依賴未指定預設。groupby.sum程式亦對categorical重新索引填0，實際結果須按群組條件與型別驗證；size是總列數、count只計非空結果。

[隔離實證](../../experiments/denominator-lineage/README.md)：8筆合成個體、pandas 2.2.3及SQLite實跑。重複lookup令8→9列，m:1拒絕；pandas空鍵相配、SQLite等值聯結不相配。分組dropna保留5/6名合格個體，明確保留未知分類可回到6/6。4人有已知結果，成功2/4=50%；把未知填0變2/6約33.3%。A/B合併2/3、兩組率等權平均3/4。C組1人但結果全未知、預設sum=0，min_count=1得null；單類別未觀測組得null，兩類別組合的未觀測組反而為0，故仍需核對size/count。相同4個ID成員數偷換一人時指紋改變，保留合成資料投影摘要、具名排除及成員清單摘要的簡易收據，第二次執行輸出位元相同。此為工具行為及工程驗收證據，不是缺值統計處理、因果推論、真實學習成果、OpenLineage運行或資料匿名化驗證。

### 衍生數值的展示契約：精確、估計及不足資料不可同樣著色或排名

以上分母及來源檢查應帶入使用者真正閱讀的表格、圖表、評量報告及研究比較，而非只留下內部稽核。可在同一個metric ID下保留：數值或未知狀態、單位、觀測期間、觀測/資格人數與必要排除摘要、來源修訂、計算方法、數值種別（精確規則計算、實測摘要、抽樣估計、模型推估）、可比較的口徑ID、適用的區間種類或品質限制。資料來源狀態及測量範圍、格式化與證據明細各自獨立；不可把來源未更新、資料不足、統計估計及數學精確值歸成一種「不確定」。

- 例如正式資源帳或規格中的8.25百分點差值可為精確規則運算；一段裝置實測的平均延遲、抽樣成功率或假設模型輸出則不應靠增加小數位營造確定感。精確數字不一定可靠：錯口徑或漏掉成員也能精確計算。比較運算用未顯示取整前的正式值；若畫面四捨五入讓兩值看似相同但實際差異會影響合法門檻或判斷，提供足夠精度或適當提示，不能只用排序悄悄揭露。
- 變異／標準差反映觀測分布；標準誤、信賴區間、預測區間、模型情境範圍及硬性數學界線意義不同。不得因圖形語法相同就混用，不得把95%信賴區間描述成95%個體落在其中，或僅看個別兩個區間有無重疊來宣告兩方案效果差異顯著。需比較差值時，以適當差值估計及支持方法為準；小樣本或未知偏誤不可用任意繪出的窄區間掩蓋。
- 區間、來源更新、實測條件等若會改變使用者判斷，放在主要數值附近或共享表頭而非完全藏在tooltip；完整方法及不影響立即決策的細節可展開。利用點與線段或帶狀範圍呈現估計及區間，直接標示界線含意；關鍵不能只靠顏色。少量重要估計可同時提供文字摘要與上下界；若資料品質不足以支持趨勢或排名，應明確呈現不足、不可比或暫不解讀，而非勉強畫出最優者。以適當數位資源或服務為依據判斷使用者所需層級，不將所有案例變成統計儀表板。
- 圖表、表格、文字結論及下載使用同一已核可統計產物。機器可讀上下界、缺值原因、是否申明差異、暫定/已更新狀態及精度應保留為結構化欄，避免把「50% ± 5%」當唯一原始字串。不另估或不知區間時不要捏造0寬；原始資料未發布時只連向允許的來源摘要。若來源後續更正，原發布版本與新版本、修改理由以及相關依賴應可追溯，不能只更新圖上的數字。[修訂內容與知識來源](../ai-engineering/artifact-provenance.md)及[公開最小化](../security-privacy/bounded-import-and-data-minimization.md)另有相關原則。

[英國ONS不確定性圖表指引](https://service-manual.ons.gov.uk/data-visualisation/guidance/showing-uncertainty-in-charts)提出在影響解讀時才必要呈現不確定範圍，並偏好易辨識的點與區間而非柱形疊誤差線；[英國政府試算表發布指引](https://gss.civilservice.gov.uk/policy-store/releasing-statistics-in-spreadsheets/)建議統計值、上下界及差異狀態放入分開欄位，避免只靠符號；[OSR儀表板規範](https://osr.statisticsauthority.gov.uk/guidance/regulatory-guidance-dashboards/pages/4/)也重視品質說明及暫定→更新的修訂溝通。這些是官方統計設計參考，不是對所有遊戲數值、算式或私用研究的強制視覺模板。

[Vega-Lite errorbar](https://vega.github.io/vega-lite/docs/errorbar.html)、[errorband](https://vega.github.io/vega-lite/docs/errorband.html)本身能從原始值聚合多種範圍，也可接受已計算的上下界；[aggregate](https://vega.github.io/vega-lite/docs/aggregate.html)說明編碼欄位會影響分組及型別推斷。需要由正式研究模型提供統計區間時，優先傳入已驗證上下界，不讓圖表套件預設的聚合、標準誤或信賴區間取代既定方法；若由視覺層從原始值計算，應明確鎖定分組、方法、型別、缺值及測試見證。此輪僅查官方契約並提出整合設計，未執行 Vega-Lite、實際測試讀者理解能力或驗收產品。已完成的[分母實證](../../experiments/denominator-lineage/README.md)和[數值組合實證](../../experiments/mergeable-metrics/README.md)支持資料與運算風險，但本身不能證明畫面理解成效。
