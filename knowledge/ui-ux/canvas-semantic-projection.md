# 動態 Canvas 的語意投影、合法目標與獨立輸入

適合地圖、互動遊戲盤面、圖形編輯器、資料視覺化及教育工具。高品質 Canvas 渲染並不自然提供可聚焦控制、文字閱讀或等價輸入。無障礙介面也不意味著替使用者改寫遊戲規則、暴露未知目標或自動完成挑戰。

## 三種可行呈現邊界

2027-01-03 查閱 WHATWG [HTML Standard Canvas](https://html.spec.whatwg.org/multipage/canvas.html)、[焦點及互動](https://html.spec.whatwg.org/multipage/interaction.html)，為 Living Standard（查閱日如上，非固定版本），[WHATWG 授權](https://whatwg.org/ipr-policy)；Microsoft [XAG106 Screen Narration](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/106)、[XAG112 UI Navigation](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/112)，官方遊戲可及性最佳實務，非法律判準及完整真人驗收；其文檔授權依 [Microsoft Learn](https://learn.microsoft.com/en-us/legal/termsofuse)。以下採自行推導、實驗，沒有重用第三方素材或實作。

| 方式 | 特性 | 取捨 |
|---|---|---|
| Canvas 全自繪、單一元素 | 自管畫布座標、高效且可充分呈現複雜場景 | 單一可及名稱只能說明整體，不會讓內部各個功能成為按鈕；自製完整鍵盤、焦點、文字、AT及其他輸入成本大。普通文字／表單與選單優先原生 DOM。 |
| Canvas 內含語意 fallback | HTML 標準建議圖中互動區域與 fallback 可聚焦元件一對一。支援 Canvas 的瀏覽器仍可能讓 fallback 參與鍵盤。 | 需同步真實焦點與 Canvas 重繪；2D context 可 drawFocusIfNeeded，WebGL或其他上下文需自有方法。fallback 與 Modal 的 AX 邊界需要實測（見下），不可只因規格存在就通過。 |
| Canvas 旁的原生操作區（同一投影） | 真正可見、具名的列表、控制、選擇與狀態；原生語意及裝置輸入，不為每次畫布刷新重建 | 需要合理空間、焦點與圖中高亮同步；不應無限制新增重複控制或多一套權威，視情境放在 HUD、列表或展開區。 |

## 單一資料權威、語意投影的最小契約

- domain ID、合法操作、資訊揭露範圍、已知目標及 gameplay authority 與渲染位置分離。Canvas 及可及操作區只能投影當下合法公開資訊：隱藏探索目標不能因全部資料經 AX 語意化而提前洩漏；同樣不能因功能有輔助替代而被改成不同勝利條件。遊戲專屬可及輔助規則仍需裁決、跨系統評估。
- 語意節點名稱、role、可操作性、焦點 ID、狀態由有效資料 ID 更新；列表依當前資料及穩定邏輯順序，非每幀坐標排序。Canvas 提供空間視覺提示、投影可提供方向或距離等公開狀態（若本身為玩法必要資訊且可合法知道）。語音訊息依情境及重要性聚合，不每幀讀全部座標；參考[動態狀態](status-feedback.md)。
- 指標命中以正確 CSS 位置及內部繪圖座標轉換（DPR、縮放、相機、變換都須分開）。鍵盤或 AT 使用原生 click 的目標 ID，不重製滑鼠座標去猜哪個元件。提交前查合法狀態與資料版本，畫布及替代皆透過同一命令；競態參考[焦點及事件所有權](interaction-continuity.md)。
- 若原目標移出已公開集合、失效或被刪除，先決定可讀的替代焦點，再更新語意節點；不讓隱藏或已關閉控制接受指令。描繪焦點標示應清楚，視覺高亮只是結果；AX 焦點與視口內位置都應檢驗。
- Modal 的互動生命週期及語意生命週期均須隔離。用 native dialog showModal 屬合理起點，但不要只檢查普通 Tab 及指標，還要檢查背景 AX 樹是否有多餘可操作控制。Canvas fallback 若出現特定瀏覽器異常，考慮可見同權威 DOM 控制或在適當世代卸載 fallback 並於解除後按原資料合法復原。移除 fallback 需保持焦點、合法資訊與非同步狀態，不能單以 aria-hidden 掩蓋仍可執行的控制。

## 隔離實證：可聚焦不等於模態語意隔離

[實驗全資料](../../experiments/canvas-semantic-projection/README.md)：原創兩個公開位置與一個隱藏位置，兩視口、每視口五個方案，實際 Chromium 鍵盤／指標、CDP Accessibility.getFullAXTree、native dialog。

| 結果（兩視口相同） | 純 Canvas | 內 fallback | 同頁 DOM | fallback + canvas.inert | fallback + modal 暫卸語意節點 |
|---|---|---|---|---|---|
| CSS/畫布不同尺寸仍指標前往東門 | 是 | 是 | 是 | 是 | 是 |
| 鍵盤 Tab 到東門、Enter 執行同 ID | 否 | 是 | 是 | 是 | 是 |
| 移除東門後焦點到仍合法書房 | 不適用 | 是 | 是 | 是 | 是 |
| Modal 中 AX 非 ignored 按鈕仍有背景書房 | 否（本來無語意） | 有 | 無 | 有 | 無 |
| Modal Tab 未進到背景目標、Esc 返回開啟者 | 是 | 是 | 是 | 是 | 是 |

此處關鍵反例為 native dialog 正常限制 Tab，但 canvas fallback 在被測 Chromium AX tree 仍有背景按鈕，直接在 canvas 設 inert 亦未排除；等待100ms再讀仍一致。語意節點暫卸可消除 AX 投影，但須重建及焦點復原成本；同頁 DOM 本例維持較簡單的語意生命週期。無證據證明實際 AT 會聚焦該漏出按鈕，不能視為所有 Chromium 版本或跨平台缺陷。未以碰巧的瀏覽器差異直接制定所有產品介面架構；AX tree 不等同真人使用螢幕閱讀器。本實驗也未測完整遊戲時間限制、WebGL或多人玩法，不能宣稱複雜遊戲已可及。

驗收仍需以真實裝置及輔助技術測進入、設定、遊玩、關閉、視窗切換、相機變換、旋轉、背景活動、遊戲內狀態、未知資訊與相同規則；按適用玩法比較聲音、語音、視覺及替代輸入，避免用全量文字列表淹沒遊戲美術及重要決策。

獨立複核補強：初次測試只檢查 Esc 後焦點返回，尚不足以保證 close callback 已重接語意控制；已等待模態解除且合法書房控制存在，重讀其 AX 節點，再 Tab、Enter 執行同一合法 ID。修正後兩視口10案例全數重跑符合。這揭示語意恢復、DOM 元件聚焦及視窗關閉為不同觀察切點，不用單一焦點成功當作全部恢復。
### 成熟 Canvas 框架對照：PixiJS v8.14.0 的 DOM 代理

2027-01-03 確實唯讀取得 [PixiJS v8.14.0 commit 4cfcbc08446c1cc2480f00124474e892dd6a4e4b](https://github.com/pixijs/pixijs/tree/4cfcbc08446c1cc2480f00124474e892dd6a4e4b) 的 [AccessibilitySystem.ts](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/accessibility/AccessibilitySystem.ts)，MIT 授權同 [既有渲染研究](../rendering-vfx/retained-rendering.md)，未安裝或執行框架。這不是自行實驗的 fallback DOM 路線，而是實際框架透過外部圖層與事件代理承接無障礙操作。

- [L288–363](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/accessibility/AccessibilitySystem.ts#L288-L363) 建立 position:absolute 的根容器，設定 pointer-events:none；使用 CanvasObserver 同步 Canvas，等實際 DOM 接入後再訂閱 postrender。由設定控制 Tab 啟用、鼠標移動停用。顯式作用域對混合輸入特別重要；不能假設鍵盤使用者不需要同時使用鼠標、觸控或其他輔助輸入。
- [L430–456](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/accessibility/AccessibilitySystem.ts#L430-L456) 遍歷 scene graph，visible 與 accessibleChildren 控制遞迴，accessible 不必等同 interactive。[L515–589](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/accessibility/AccessibilitySystem.ts#L515-L589) 用 renderId 標記本輪物件、清掉未出現，依 worldTransform 或 bounds 更新代理位置。這是渲染可見集合，不天然等同業務可揭露資訊、合法目標與焦點優先順序；若畫布色相、縮放、遮罩或相機遮擋複雜，仍要檢查語意與命中是否相符。其 activeIds 建立以對 children 逐項 indexOf 查找，靜態分析有潛在二次掃描成本；未實測框架效能，不宣稱此固定版本在一般場景有可感退化。
- [L645–663、721–767](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/accessibility/AccessibilitySystem.ts#L645-L663) 依 accessibleType 重用節點前清除舊 innerHTML、title、aria-label、tabIndex；[L721–767](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/accessibility/AccessibilitySystem.ts#L721-L767) 更新事件、pointer-events、標題、提示、tabIndex 並綁定 container。池化 DOM 不能保留舊物件的名稱、角色、資料指向或焦點記憶；更換語意所有權時應驗證全部可變屬性。這與本庫語意投影依ID的建議相互印證。
- [L776–809](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/accessibility/AccessibilitySystem.ts#L776-L809) 讀代理 DOM 的 container，交 rootBoundary 發送 FederatedEvent；同一次 click 映射 click、pointertap、tap 三事件，focus 映射 mouseover。產品應選擇單一工程語意或於領域命令去重，若三個都各接正式扣款或發獎會有重複執行風險；這是依靜態原始碼提出的應用反例，不是已重現的 PixiJS 本身 bug。focus/hover 回饋也不可當作正式點選。
- [L371–422、861–880](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/accessibility/AccessibilitySystem.ts#L371-L422) 停用時移除 runner、活動代理、池及根容器，destroy 再清 observer 與已綁定事件，[L861–880](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/accessibility/AccessibilitySystem.ts#L861-L880)。公開的 [歷史議題 #11698](https://github.com/pixijs/pixijs/issues/11698) 與 [修復 #11700](https://github.com/pixijs/pixijs/pull/11700) 是早期 v8.13.2 重建時殘留 keydown listener 的專案紀錄；不能把歷史 bug 當作 v8.14.0 尚未修復。啟用、場景更換、快速銷毀／重建與舊 callback 是有實際價值的驗收面，不只確認初始能 Tab。

**選擇框架的差異：**原生 HTML fallback 較接近標準語意與獨立元素，外部 DOM 代理可低成本保留高效 Canvas 及幾何對應，但要自己控制其生命周期、交互指向與模態隔離；成熟框架提供基礎，不替業務決定合法目標、是否真正可讀或如何安排長流程。原先本庫 Chromium AX 反例未執行 PixiJS，不能宣稱 PixiJS 也有同一問題，亦不應盲目將固定版為特定瀏覽器設定的 ARIA-live workaround 全站套用。
