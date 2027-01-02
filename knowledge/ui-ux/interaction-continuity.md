# 複合介面的多輸入操作、焦點連續性與事件所有權

適用於遊戲物品／任務清單、交易、資料表、素材瀏覽器、教育工具及其他長生命週期互動。目標不是讓鍵盤操作勉強成功，而是讓使用者在排序、篩選、重繪、交易與視窗切換後，仍處於原來的意圖與正確功能位置。

進度與非焦點狀態通知另見[低干擾狀態回饋](status-feedback.md)。

## 分離語意、狀態、行動與呈現

- **優先原生語意**：一般按鈕用 button、連結用 anchor、單選／複選用對應表單控制。原生鍵盤、觸控及輔助技術行為通常較自製 div 完整。ARIA 增補語意不會自動實作鍵盤或焦點。
- **先選互動模式，再選元件**：純選擇項目的清單可以用 listbox；包含單獨按鈕、連結、編輯／移除操作的列，不能以 listbox 包住巢狀互動控制；應使用普通語意列表或確實實作鍵盤合約的 grid。小清單未必需要複合元件。
- **識別而非排序位置**：列 ID、已選 ID、焦點 ID、正在開啟的 ID、實際執行的交易 ID、目前可見集合分開保存。焦點移動不一定發出選擇命令，更不代表消耗資源。重新排序、過濾或資料更新時維持仍存在的 ID，而非第 n 格。
- **視窗層生命週期**：模態視窗具明確開啟者、唯一可互動範圍與關閉規則；解除後回到開啟者，如已移除，選擇合理的仍存在鄰居或功能入口。非模態 popover 不一定要困住焦點、也不能預設所有點外即關閉。複數視窗只讓最上層處理關閉事件；關閉動畫、延遲事件、背景切換或舊非同步完成不得誤關另一個視窗。具有強制恢復或不能取消的交易應由正式機制決策，不由 ESC、焦點管理或通用 overlay 偷改。
- **焦點顯示與可見性**：實際目標要在捲動容器與視口內，不被固定 HUD、底部控制或重疊面板遮住。焦點圈不只服務鍵盤，也可能來自輔助技術與程式化移動；不要全站移除 outline。方向鍵留在複合元件，Tab 進出元件，避免鍵盤循環陷阱；表單文字編輯中的方向鍵要留給游標操作。

## 成熟技術的實作拆解

2027-01-02 查閱兩個常用開源無樣式／可組合元件系統；僅原始碼閱讀，沒有安裝、執行或直接移植。

| 機制 | 原始碼及具體做法 | 可重用原理 |
|---|---|---|
| React Aria 選取集合 | [useSelectableCollection.ts L173–213](https://github.com/adobe/react-spectrum/blob/5b5b089cd856dbf76a2b893fb75a588fb381838c/packages/react-aria/src/selection/useSelectableCollection.ts#L173-L213)：以 key 導航，聚焦、連結路由與選擇分支分離；依 selectOnFocus、Shift、選擇模式決定是否變動選取。 | 物件 ID 是操作意圖，視覺座標或索引不是；選擇與焦點是不同狀態。 |
| React Aria 虛擬化列 | [useGridListItem.ts L113–146](https://github.com/adobe/react-spectrum/blob/5b5b089cd856dbf76a2b893fb75a588fb381838c/packages/react-aria/src/gridlist/useGridListItem.ts#L113-L146)：記住上次聚焦的 key，DOM 節點重用成另一筆資料時不錯當原焦點；已有有效列內焦點時不強搶。 | 資料 identity 與 DOM identity 不同；虛擬化、增量重繪要驗證焦點與交易指向。 |
| React Aria 視窗 | [useOverlay.ts L80–160](https://github.com/adobe/react-spectrum/blob/5b5b089cd856dbf76a2b893fb75a588fb381838c/packages/react-aria/src/overlays/useOverlay.ts#L80-L160)：維護可見堆疊，在外部互動開始時記住最上層，再依結束時的條件關閉；Escape 僅處理最上層；焦點移往子 scope 或失去分頁焦點不能直接等同外點關閉。 | close 是範圍化命令，而非每一個視窗都訂閱全域 close。 |
| React Aria 觸控 | [usePress.ts L568–739](https://github.com/adobe/react-spectrum/blob/5b5b089cd856dbf76a2b893fb75a588fb381838c/packages/react-aria/src/interactions/usePress.ts#L568-L739)：追蹤 active pointer ID、開始與離開，保留 click 路徑、處理 pointercancel/dragstart，另照顧輔助技術產生的 virtual click 與部分行動瀏覽器行為。 | 視覺按壓可以開始於 down；真正行動必須處理放開、取消、滑動與非指標啟動，不在 down 一律執行。別盲目重製函式庫的特定瀏覽器 workaround。 |
| Radix Focus Scope | [focus-scope.tsx L156–220](https://github.com/radix-ui/primitives/blob/c86dc05ec93f24ef1a1475d551124abd7335365a/packages/react/focus-scope/src/focus-scope.tsx#L156-L220)：焦點限制可能引發同步再入，使用 guard；relatedTarget 為空可能是切換分頁或 DOM 刪除，不盲目再次聚焦造成循環。 | 防止焦點修復造成新的無窮迴圈與滯留。 |
| Radix Dialog | [dialog.tsx L515–539](https://github.com/radix-ui/primitives/blob/c86dc05ec93f24ef1a1475d551124abd7335365a/packages/react/dialog/src/dialog.tsx#L515-L539)：閉合但仍有離場動畫時停止困住焦點／阻擋外部指標，關閉時聚焦 trigger；右鍵與控制鍵模擬右鍵不視作一般外點。 | 呈現存活、互動存活、交易終止是不同時間。若 trigger 被刪除，應用端需明確指定替代落點。 |

來源版本與授權：[React Spectrum / React Aria 快照 5b5b089](https://github.com/adobe/react-spectrum/tree/5b5b089cd856dbf76a2b893fb75a588fb381838c)，Apache-2.0；[Radix Primitives 快照 c86dc05](https://github.com/radix-ui/primitives/tree/c86dc05ec93f24ef1a1475d551124abd7335365a)，MIT。個別依賴仍需另查；未確認正式產品的 npm 版本、包體、所有瀏覽器及輔助技術。已有原生控制可先用；不因這些成熟架構就指定必須 React、Radix 或新增依賴。

## 多輸入與手機畫面

- 原生 click 對鍵盤和輔助技術較通用；遊戲連續移動、拖曳、畫布手勢與按住技能等另用 pointer events，追蹤 pointerId；配對 release / cancel / lostpointercapture 並在取消後清掉暫態，不將手指滑過按鈕當點擊。capture 只在「拖出控制範圍仍需操作」時使用；按鈕觸控與遊戲拖曳的合約不同。
- [W3C Pointer Events](https://www.w3.org/TR/pointerevents3/) 與 [MDN touch-action](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/touch-action) 說明瀏覽器原生手勢可能取消 pointer；以 CSS 事先劃定手勢所有權，不全頁禁止捲動、縮放。touch-action: none 適合明確需要自管的遊戲區域，不在一般閱讀區濫用。支援 drag 的功能若不是其本質（如整理清單），另提供點按移動等替代。
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) 的 2.5.8 最低目標尺寸一般為24×24 CSS px（有間距等例外），2.5.5 加強級為44×44；不是所有 UI 圖示都必須畫到44px，也不是24px便足夠手遊快速操作。圖示視覺尺寸與 hit area 分開，驗重疊、拇指可達、連續誤觸成本；高頻或高代價操作應更寬裕。
- 同一裝置可能同時有觸控、滑鼠、鍵盤。視口大小是空間條件而不是輸入類型，不能使用「窄版必定手機／寬版必定滑鼠」作為互動假設；hover 不應是唯一的重要資訊入口。長按不能是唯一危險操作確認。焦點不被遮蔽參見 [WCAG 2.4.11](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum)。

## 小型隔離驗證：清單焦點連續性

[原型、操作腳本、資料](../../experiments/focus-continuity/README.md)以同一份48物件合成資料、相同列表布局、原生 dialog，比較一般每列 Tab（沒有重繪後恢復邏輯）、複合 grid 依原序位恢復、複合 grid 依 ID 恢復。六視口的 Chromium headless 實際鍵盤操作18輪：

| 指標（6視口結果一致） | 獨立每列 Tab | 單一入口、舊索引 | 單一入口、物件ID |
|---|---:|---:|---:|
| 篩選工具到下一功能按 Tab 次數 | 49 | 2 | 2 |
| 正常 Escape 關閉回到24 | 6/6 | 6/6 | 6/6 |
| 反轉排序後應回24 | BODY（0/6） | 25（0/6） | 24（6/6） |
| 刪除24後合理鄰居23 | BODY（0/6） | 23（6/6） | 23（6/6） |

測試也核對複合版本篩選後重新進入仍處於23、End 導航至末項01、焦點目標在列表與 viewport 內；沒有水平頁面溢出或 JS error。此為合成控制場景，不是所有自然語意清單都會失焦：對照故意完整替換 DOM 且未修復 opener；使用 keyed DOM、普通列表與 ID 焦點管理也能解決。不證明 roving grid 的真人操作效率、所有 AT 語意或行動裝置原生手勢正確。單一 Tab 的好處與箭頭操作、學習成本一起評估；靜態閱讀材料仍不必 grid 化。

## 拖曳不是唯一移動方式：取消、目的地及等價命令

2027-01-03 查閱：[WCAG 2.2 2.5.7 說明](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements)、[G219 單點替代](https://www.w3.org/WAI/WCAG22/Techniques/general/G219)、[2.5.2 取消指標操作](https://www.w3.org/WAI/WCAG22/Understanding/pointer-cancellation)、[G210 取消拖放](https://www.w3.org/WAI/WCAG22/Techniques/general/G210)、[Pointer Events Level 3](https://www.w3.org/TR/pointerevents3/)；WCAG 固定版 2.2 Recommendation 名目（非所有技術頁面固定版本），W3C 文件授權見[文件授權](https://www.w3.org/copyright/document-license/)，本庫僅自行提煉，未複製原文或程式。拖曳移動與指定路徑手勢為不同條件；鍵盤等價不取代單點指標替代。原生 UA 捲動或真正屬於玩法本質的拖曳依規格分別判斷，不將例外擴大到一般整理、選擇與表單。

- 分清預覽及正式變更。拖曳開始保存來源 ID、合法目的地範圍及資料 revision，pointermove 只更新暫態；放開時驗證實際命中，合法才執行同一個 move 命令。取消、拖出合法區、還原原處、pointercancel、意外失去 pointer capture 皆結束暫態；不可因事件順序重複提交、也不可將舊操作套到新資料。若連續反應本質上需要 down（例如遊戲動作），仍需分辨暫停與取消，不能把所有付款或永久交易類比遊戲。
- 指標 capture 的事件 target 可能永遠是來源把手；放開不代表目前座標仍在該區域。對 DOM 類的拖放可用 elementFromPoint／實際碰撞判斷目的地，避免浮動副本攔截命中。CSS touch-action 要在手勢開始前設定；一般列表保留原生捲動，必要拖動把手局部控制。不能全頁以 preventDefault 或 touch-action:none 取消原生手勢。
- 為不方便拖動者提供可用單點替代：點選物件、點目的位置／欄、選具名目的地，或用上移下移按鈕；需涵蓋原拖曳可達的全部合法目的地。若列表很長，逐步箭頭代價可能過高，直接目的地菜單較好。鍵盤也能使用原生控制，不需依賴指標。利用同一命令及資料版本，避免替代路徑偷偷跳過交易限制或損失玩法選擇。
- 不為追求一致把全部玩法的拖曳都變成點按：連續描繪、精確路徑、動作遊戲需依實際核心玩法、可及性與難度平衡評估。普通裝備／收藏整理、排程看板、編輯器素材分組等通常可保留原本拖曳並增設同一功能的可見入口。
- 移動後恢復合理操作焦點、明確結果及取消狀態，共用生效命令而非多個 UI 事件各寫資料。即使是相同 DOM element，無意義地重新 append 仍可能失去焦點。

[隔離實測](../../experiments/drag-intent/README.md)：三種視口共21/21 項。捕獲中實際 pointerup 事件仍落到把手，座標命中 B 成功提交一次；外部放開、Escape、revision變更、CDP觸控取消均未提交；兩次點按及鍵盤同樣移動一次、回到素材控制。初版「同 parent 仍 append」造成鍵盤焦點流失實際失敗，之後才修正。未實測真機、AT、真人理解、瀏覽器原生捲動競爭、多人交易或完整合規。使用者流程驗收應另外核對長表、CJK名稱、所有合法目的地、取消前後狀態、聲音／視覺回饋、實體觸控及輔助技術。


### 文字組字、快捷鍵作用範圍與持續輸入所有權

2027-01-03 查閱 W3C [UI Events 2026-02-21 WD](https://www.w3.org/TR/2026/WD-uievents-20260221/)（固定草案）、[WCAG 2.2 2.1.4 字元快捷鍵](https://www.w3.org/WAI/WCAG22/Understanding/character-key-shortcuts)、[F99 失敗技術](https://www.w3.org/WAI/WCAG22/Techniques/failures/F99.html)，W3C[文件授權](https://www.w3.org/copyright/document-license/)。原生輸入法可能以組字、語音、手寫、貼上、死鍵等輸入，不必然每個字符各對應 keydown。文字內容依 input/composition 及表單來源處理，不能從物理按鍵猜中文。字元單鍵快捷鍵應可停用、改鍵成帶非印刷鍵的快捷方式，或只在其對應元件聚焦時有效；不可將閱讀、文字輸入與遊戲全域鍵盤混在一起。

- 先識別輸入 owner（例如地圖、盤面、對話、文字編輯、模態），只在有效且合法作用域賦予對應語意；焦點改變即結束舊 owner 的持續移動及按壓。input、textarea、contenteditable、shadow DOM內真正編輯控制等須保留原生輸入。透過 composedPath 與焦點範圍核對，不能只判斷 event.target.tagName === 'INPUT'。按 Enter 選中文字候選與正式提交／使用道具應分開；組字時 isComposing 及 composition session 可供判斷，留意不同 OS/UA 的邊界次序，避免以一項旗標當所有來源真值。
- key 與 code 取捨：前者是輸入語意，受鍵盤布局及 modifier 影響；後者較表示物理位置，適合某些移動方向控制但應允許改鍵與提供替代，不能假定所有鍵盤都使用 QWERTY。尊重瀏覽器與 AT 的正常操作；按住自動 repeat 不等同連續扣款或反覆打開對話。移動等連續遊戲控制可用 held set 與活動時鐘，而非把 repeated keydown 全部作為離散提交。
- 在 owner 卸載、視窗失焦、進模態、背景或取消時釋放舊暫態，不能期待 keyup 一定落在同一頁／目標。無效作用域不處理或吞掉文字按鍵；命令已消費才考慮 preventDefault，不隨意干擾輔助技術、正常表單。

[隔離 Chromium 組字實測](../../experiments/input-ownership/README.md)：CDP 進入注音合成「ㄓㄨㄥ」後 Enter 仍 isComposing=true，beforeinput insertLineBreak 卻為 false；模擬提交「中文」後輸入 w，真正文字仍是「中文w」。未分類全域處理器在進入遊戲前誤觸5次、含重複遊戲鍵共7次；正確 owner/scoped 條件前0、後1次且失焦沒有 held key。此 CDP compositionend 的 isTrusted=false，非真 OS 注音或其他語系／聲音輔助輸入驗收；保存原始證據並應在支援平台重新驗實際組字、取消、焦點轉移與改鍵。

### 有效命中範圍不等於 CSS 宣告、幾何矩形或畫面圖示

W3C [WCAG2.2 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum) 與 [2.5.5](https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html) 之正式條文與說明（2027-01-03查閱）：24×24 CSS px的最低條件包含間隔、等價入口、原生及本質性等例外，44×44為加強級一般條件；不同功能相互重疊部分不可當作兩個控制各自足夠面積，同一命令的可點區域另依實際用途判斷。間隔例外依小控制bbox中心半徑12 CSS px圓與其他小目標圓／實際其他目標的關係，並非兩個 target 各有隨意24px margin。不能只把按鈕 width/height 開發票據當作驗收。

- CSS width/height 與 getBoundingClientRect 可因 transform、clip、父層遮擋、overflow、z-order、透明浮層或細邊界產生差異。先以實際可見/可操作範圍驗證、區分邊界與內部；以 document.elementFromPoint 診斷畫面座標命中者、必要時 elementsFromPoint 找出遮擋來源。參考 W3C [CSSOM View 2025-09-16 WD](https://www.w3.org/TR/2025/WD-cssom-view-1-20250916/)（該規格未完全規定 hit testing 算法細節），[文件授權](https://www.w3.org/copyright/document-license/)。
- 視覺圖示與 hit area 可分離；裝飾可採 pointer-events:none 但不得蓋住重要資訊，也不能讓互動控制假透明而被穿透。固定HUD、浮層、多頁狀態、視角縮放及剪裁尤應注意，點中心一次不足以證明整個操作區。互動項的重疊或相鄰可先從不同視口檢查幾何，再取多點實際指標命中及操作結果；Canvas 類自行比對權威空間幾何與DOM覆層。
- 以一組取樣點診斷可操作性比純矩形檢查有用，但取樣網格不等於精確幾何或實際手指大小、觸控 UA 的 target adjustment，也不能直接證明 WCAG 合規。重要費用、破壞性操作或高頻控制應另驗近邊界誤觸、衝突、拖動取消與拇指可達。

[Chromium 隔離證據](../../experiments/hit-area-occlusion/README.md)：原創5種樣本固定CSS 44×44。實際 1 CSS px 中心取樣：裸按鈕1936/1936、另一互動重疊1012/1936（924命中另按鈕）、非互動遮罩 pointer-events:none 保持1936/1936、被父容器切成24高1056/1936、transform scale .5 的 bbox22×22，484/484（原始樣式仍44×44）。重疊與透明裝飾的同相對座標真鼠標點擊分別執行另一按鈕及原按鈕。樣本中邊緣命中數與理想連續面積可能有1px取整差，保留實測不擬合。未測真觸控、真人成功率、瀏覽器差異或實際玩家介面。

## 驗收清單

從真實使用者流程開始，保留操作意圖 ID、焦點 ID、可見目標、開啟／關閉視窗、執行命令與權威結果；測試排序、篩選、更新、刪除、返回、快速連點、分頁切換、尺寸切換、捲動、Escape、按下後移開／取消及無 hover。使用鍵盤、滑鼠、觸控及必要的實機輔助技術分開驗收，不用自動化生成的焦點序列冒充真人理解或可及性完整合規。

標準與模式來源（2027-01-02讀取）：[WAI APG 鍵盤界面](https://www.w3.org/WAI/ARIA/apg/practices/keyboard-interface/)、[Grid](https://www.w3.org/WAI/ARIA/apg/patterns/grid/)、[Listbox](https://www.w3.org/WAI/ARIA/apg/patterns/listbox/)、[WCAG 2.2](https://www.w3.org/TR/WCAG22/)。APG 模式是可重用參考，實際支援、瀏覽器與 AT 行為仍須驗證；不將符合單一條文視為完整合規。

## 大量內容延後渲染，不可同時消除可查找性

長文件、知識清單、作品細節或大量任務如果只用 viewport 內 DOM 虛擬化，瀏覽器原生搜尋與章節定位可能看不見未掛載內容；但不一定要一律禁止虛擬化。2027-01-03 讀取 [CSS Contain 2](https://www.w3.org/TR/css-contain-2/) 與 [HTML hidden 契約](https://html.spec.whatwg.org/multipage/interaction.html#the-hidden-attribute)、[Chrome官方指引](https://developer.chrome.com/docs/modern-web-guidance/guides/performance/defer-rendering-heavy-content)。區分：

- 全文已合法可讀，只需節省離屏繪製：優先評估 `content-visibility:auto` 與合理 `contain-intrinsic-size`（估計及記憶尺寸），應比直接卸載 DOM 更接近文件閱讀契約。實際瀏覽器的AX、鍵盤順序與螢幕閱讀器路徑仍須驗證，不能因規範預期而保證所有AT。
- 合法折疊內容：原生 `details` 或具能力檢測的 `hidden=until-found` 可提供搜尋／片段定位連動揭露；後者仍有生成盒，不能再套使其不可揭露的 display:none/contents/inline。自訂箭頭、ARIA與開合狀態需隨揭露事件同步；不支援時提供可操作的應用搜尋結果與展開方式。不得用於原本不應揭露的權限資料／答案。
- 確需大量資料窗口化：保留整個合法讀取集合的索引與穩定ID，應用搜尋獨立於目前DOM。選結果後先載入/掛載該目標、展開祖先、等待正確位置與焦點，再顯示成功。瀏覽器原生 Ctrl+F 未必能涵蓋全部；明確提供全內容查找，不能只檢索畫面上的十幾列。穩定位置與結果文字參考[選取映射](../document-publishing/interactive-document-state.md)、[正規化檢索](../information-retrieval/lexical-retrieval.md)。
- `content-visibility:hidden`、hidden 及直接卸載有不同語意於操作失效、離屏效能、合法內容保留與真實權限；CSS不是保密或授權邊界。

[隔離操作與實圖](../../experiments/content-discoverability/README.md) 實跑 Chromium 390×844 四種方法：離屏 auto 初始AX有標題、腳本 window.find 真正選取文字且 anchor 能抵達；hidden 原生片段只捲到空容器，無內容；until-found 原始AX無標題，實點 fragment 觸發 beforematch 並揭露、回復AX；DOM未掛載連 fragment 目標也不存在。until-found 的 window.find() 回 true 卻未揭露/選取，顯示不能用腳本代理搜尋成功來宣稱實際原生 Find-in-Page通過。這是行為反例而非效能量測或完整AT認證。真正比較大量列表時亦須測搜尋結果排序、重新篩選、回到先前閱讀位置、深連結及切換視窗大小後的目標識別，以及估計高度是否造成捲動跳躍。

## 多種輸入隨時可接續：聚合「動作」，不是保存最後事件

同一移動、閃避、選取或遊戲互動如果支援兩個按鍵、螢幕按鈕與手把，不能收到任何一個 keyup/pointerup 就解除整個動作。2027-01-03 查閱 [XAG 107](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/107/) 與 [Godot 4.4 InputEvent官方文件](https://docs.godotengine.org/en/4.4/tutorials/inputs/inputevent.html)，實際讀取固定 [Godot 4.4 stable 4c311cbee68c0b66ff8ebb8b0defdd9979dd2a41](https://github.com/godotengine/godot/tree/4c311cbee68c0b66ff8ebb8b0defdd9979dd2a41)、[MIT授權](https://github.com/godotengine/godot/blob/4c311cbee68c0b66ff8ebb8b0defdd9979dd2a41/LICENSE.txt)。

- [input.cpp L865–899](https://github.com/godotengine/godot/blob/4c311cbee68c0b66ff8ebb8b0defdd9979dd2a41/core/input/input.cpp#L865-L899) 先按裝置與綁定事件更新，再重算動作狀態，僅在全體狀態真正變化才記錄 pressed/released frame；[L1382–1403](https://github.com/godotengine/godot/blob/4c311cbee68c0b66ff8ebb8b0defdd9979dd2a41/core/input/input.cpp#L1382-L1403) 對數位輸入取OR、類比強度取最大值，避免兩個同動作來源相加任意增速。這不是唯一合法聚合，對互斥方向或多軸應依玩法定義，不機械複製。
- [L562–574](https://github.com/godotengine/godot/blob/4c311cbee68c0b66ff8ebb8b0defdd9979dd2a41/core/input/input.cpp#L562-L574) 手把斷線清除該裝置來源並重算；[input_map.cpp L196–228](https://github.com/godotengine/godot/blob/4c311cbee68c0b66ff8ebb8b0defdd9979dd2a41/core/input/input_map.cpp#L196-L228) 新增相同事件會去重，erase單筆時可釋放仍按住的動作，而清空整個映射則另有不同控制流程。故採用引擎API的應用仍需明確定義重綁期間的活動狀態與驗收，不假定任意API組合自動滿足使用者意圖。以上為原始碼證據，未執行Godot、不宣稱特定引擎有缺陷。
- 設定資料可分持久的 action ID、實體輸入映射、顯示文字、操作上下文與替代方式。字元型快捷鍵和實體位置型控制不同；不要把 code=KeyA 無條件顯示成所有鍵盤上的 A。映射及重置後，操作提示、教學、畫面按鈕與原入口應投影同一設定。清理舊狀態時可先釋放並要求重新按鍵，或依玩法有明確重新協調；不可讓解除綁定的原鍵永遠維持動作。
- XAG107倡議降低持續、重複、同時按壓及多點手勢負擔；對非核心控制可以提供單擊切換、同意圖的手勢替代。若玩法刻意依時序輸入，不自行改難度或獎勵，先研究必要的同效替代。尤其不能只替換步驟的某個按鈕仍要求玩家記住複雜組合；應考慮完整使用者意圖。

[隔離實際輸入測試](../../experiments/input-source-aggregation/README.md)：390×844 Chromium 11定點×2組，A與左鍵／畫面按住按鈕同時控制移動，單boolean放開一個會誤停共2種，A持續按住時切換映射還會發生舊keyup失效及殘留；來源集合組兩種替代輸入仍生效，換綁安全停止、J正常開始及停止，已無殘留來源。測試的是鍵盤與滑鼠，不是實體手把、鍵盤排列、手機多點觸控或完整遊戲。實際產品還須驗證上下文切換、焦點移出、pointercancel、多裝置拔除、背景暫停及真正可完成的操作，而不只是設定頁能改按鍵。
