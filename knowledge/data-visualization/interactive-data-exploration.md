# 互動圖表：查詢狀態、可及探索與多視圖一致

## 圖表不只是靜態的數值出口

探索資料通常要看整體、改範圍、比較局部、找一個特定值、回上層繼續追問。資料檢視、分布圖、關聯圖、地圖、報告及教材的互動不能只從各自繪圖元件保存顏色或點選索引；這會使其他圖、摘要與明細的篩選語意互相失聯。

[Satyanarayan 等 Vega-Lite 原論文（IEEE TVCG 2017，DOI 10.1109/TVCG.2016.2599030）](https://vis.csail.mit.edu/pubs/vega-lite/)把選擇抽象成事件、關注資料與符合條件的predicate，並讓相同選擇驅動資料篩選、編碼、座標範圍及多視圖連動。[官方選擇參數](https://vega.github.io/vega-lite/docs/selection.html)、[Predicate](https://vega.github.io/vega-lite/docs/predicate.html)對全域或多視圖各自選擇的聯集、交集有明確resolve模式，選擇庫空時預設predicate成立，可指定空時不成立；因資料篩選引起比例尺自動調整，也可能干擾比較。

實讀 [Vega-Lite 固定 e433b8f5](https://github.com/vega/vega-lite/tree/e433b8f5db0b4e3e5873ccfaef2f6cf60895dc07)（[BSD-3-Clause](https://github.com/vega/vega-lite/blob/e433b8f5db0b4e3e5873ccfaef2f6cf60895dc07/LICENSE)，2027-01-03唯讀，未安裝或執行套件）的 [parse.ts L115–120](https://github.com/vega/vega-lite/blob/e433b8f5db0b4e3e5873ccfaef2f6cf60895dc07/src/compile/selection/parse.ts#L115-L120)，predicate有不同的空store處理；[assemble.ts L90–100](https://github.com/vega/vega-lite/blob/e433b8f5db0b4e3e5873ccfaef2f6cf60895dc07/src/compile/selection/assemble.ts#L90-L100)依resolve進行連動查詢。空選擇是產品必須裁決的查詢狀態，不是資料結果必然為零。

- 區分未篩選（全體）、有效篩選無結果（0筆）、資料正在載入、非授權或未取得資料等；不能以 `rows.length ? rows : all` 判定有沒有篩選。
- 一個查詢狀態可從滑鼠刷選、觸控、鍵盤表單、非圖形介面或合法明確篩選命令更新；圖表、摘要、可存取明細及匯出共享所選資料與權威版本。可在圖上保留淡化全體作參考，但摘要須說明目前選了什麼，不能讓使用者把淡化標記當查詢仍包含。
- 顯示清除篩選、返回整體，以及多視圖條件如何組合；拖曳圖表可提供方便的連續範圍操作，以直接輸入上下界／明確選項等非拖曳途徑達成同等意圖。若比例尺可變、圖表重排或更新，選擇保存於資料域而非原畫面像素、顏色或點的排序。
- 需要比較實際數值、觀測口徑及區間時，應獨立於視覺映射維護，詳[同時對照與分母](simultaneous-comparison.md)。不能用同一查詢架構證明計算方法、資料與推論一定正確。

## 可及性應讓讀者能自己追問，不只有一張表

[Zong 等 Rich Screen Reader Experiences（EuroVis 2022，DOI 10.1111/cgf.14519，作者HTML全文）](https://vis.mit.edu/pubs/rich-screen-reader-vis-experiences/)以結構、導航與語意描述為三個維度。13位盲或低視能使用者（7 Windows Chrome / 6 Mac Safari，搭配JAWS、NVDA或VoiceOver）依固定順序看不同資料的HTML表格、多視圖、直接導航原型，共90分鐘；探索式研究而非反平衡控制。表格最易開始，多視圖比表格顯著較難操作（整體易用性差異p<.01，Kendall W=.58），其他量測未呈現顯著差異；定性回饋顯示多層探索、已知座標、直接跳到興趣範圍可幫使用者建立自己的資料心智模型、驗證假設。不能用這個結果推論所有讀者偏好同一快捷鍵。

[W3C複雜圖片說明](https://www.w3.org/WAI/tutorials/images/complex/)提供靜態圖的簡述、必要詳細描述及資料表。[Highcharts accessibility module](https://www.highcharts.com/docs/accessibility/accessibility-module-feature-overview)、[tables](https://www.highcharts.com/docs/accessibility/tables)、[dynamic data](https://www.highcharts.com/docs/accessibility/accessible-dynamic-data)則說明鍵盤與輔助技術導覽、資料表路徑、動態更新及可調公告頻率；只是第一方功能文件，未實跑或採納Highcharts（採用前需另查商業／使用授權）。

自行整合：先有清楚圖名、尺度及必要概況，提供可信資料表；如果主要產品價值在交互探索，讓使用者從各個維度摘要進入細節、選取範圍、跳到指定群組及回到已知位置，不必逐點朗讀上千數值。保留熟悉表格和自己查證的自由，不只讓助手宣布「這張圖顯示什麼」。可以附文字摘要，但其條件必須和圖表當前查詢、有效資料一致。高頻刷選及串流更新採適量通知、必要操作完成後發佈；詳細值可按需閱讀，不能每幀朗讀全部表格或偷換使用者所在項目。[共用狀態回饋](../ui-ux/status-feedback.md)與[焦點連續性](../ui-ux/interaction-continuity.md)負責跨元件更新。

## 隔離實證

[原創瀏覽器原型](../../experiments/linked-chart-query/README.md)使用6筆合成分數及兩種模式，在兩視口各操作實際圖表拖曳30–60、清除、鍵盤輸入等價界線、有效篩選45–50（0筆）、再清除。4輪中兩種輸入均返回 b/c/d；但把空結果當無篩選的對照模式在0筆摘要時明細仍顯示6筆，而共用篩選狀態的版本顯示0筆、清除後回到6筆。測試期間也發現SVG元素上的普通hidden屬性不能假定與HTMLElement反映相同狀態，已改明確顯示控制並斷言清除時刷選區域消失；不把這當通用SVG/瀏覽器相容結論。

測試只驗證語意結果、實際瀏覽器滑鼠與鍵盤操作、焦點、圖表名稱跟摘要更新，以及兩個手機模擬視口的畫面。不是真實輔助技術、真機觸控、多維大資料、套件實跑或讀者分析成效。圖表為最小單維度示例，不是完整正式圖表UI。
