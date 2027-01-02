# 自適應多面板、資訊分流與跨裝置操作連續性

同時有資料清單、詳細閱讀、編輯、比較、次要工具或世界場景的產品，不必在每種螢幕塞下完全相同的 UI。好的自適應首先保留「目前任務與狀態」，其次才決定同時顯示幾個面板。遊戲裝備/任務/紀事錄、網站、素材瀏覽器、教學工具及行政 App 都可用此方法；不直接指定任何單一產品要改成多面板。

## 同一資訊模型、不同呈現投影

| 任務型態 | 主要資訊與輔助資訊的關係 | 適宜策略 |
|---|---|---|
| 清單－詳情 | 詳情有獨立意義，如商品、物品、訊息、文章 | 空間足夠時兩欄選擇並閱覽；不足時單欄進入／返回且保留清單位置。 |
| 主工作區－輔助面板 | 輔助工具依賴主工作區，例如地圖圖例、圖像工具、編輯屬性 | 主要畫面常駐；空間不足時將輔助工具置於可呼叫浮層、抽屜或可操作區，保持與主體關聯。單獨顯示輔助面板可能失去意義。 |
| 高頻同時比較 | 同一時間必須看兩三件的差異才能決策 | 優先共享差異結構、對齊相同項目、把欄位轉成適合窄屏的行／可捲區；不能只用逐項詳情切換替代真同時比較。 |
| Feed／作品瀏覽 | 多個同級項目彼此獨立 | 可依實際項目最小寬度調欄數；不用套不必要的階層導航。 |
| 沉浸主場景 | 玩家主要在地圖、動畫、遊戲盤面中操作 | 保留主體畫面與關鍵控制，工具依任務出現；閱讀與編輯面板可用獨立焦點，不是把桌機側欄整份擠進手機。 |

這些版型不是網站、遊戲美術的固定模板。判斷可用寬高須考慮容器本身、字體放大、瀏覽器工具列、設備折疊／可分割視窗、安全區、鍵盤及底部固定控制；不是只以裝置名稱或固定斷點。先由內容最小可用寬、列項最低可讀性與任務所需並行資訊推導切換條件。

## 成熟來源：Android 與 Apple 的 pane navigation 分離

2027-01-02 查閱公開官方指南與固定原始碼，未安裝 Android Studio、Swift 或新增依賴，未做 Android／iOS 真機試驗。

- [Android Canonical layouts](https://developer.android.com/develop/adaptive-apps/guides/canonical-layouts) 區分 list-detail、supporting pane 與 feed；前兩種看似同樣兩欄，但 detail 可獨立理解，supporting 通常依賴主內容。尺寸改變時可在 list/detail 單欄和雙欄之間互換，已選項目於雙欄仍有明確對應。[Get started with adaptive apps](https://developer.android.com/develop/adaptive-apps/guides/get-started-with-adaptive-apps) 以 app 可用 window 尺寸而不是硬體名稱處理版型。
- [AndroidX d7a195c](https://github.com/androidx/androidx/tree/d7a195c70c7d0cc41b9fb7859318d9448e0f7058)（檔案 Apache-2.0 頭註）：[ThreePaneScaffoldNavigator.kt L89–176](https://github.com/androidx/androidx/blob/d7a195c70c7d0cc41b9fb7859318d9448e0f7058/compose/material3/adaptive/adaptive-navigation/src/commonMain/kotlin/androidx/compose/material3/adaptive/navigation/ThreePaneScaffoldNavigator.kt#L89-L176) 將 content key、當前目的、scaffold projection、過往目的紀錄、視窗條件分開。預覽返回的 transition 也不必直接更改 backstack；真正確認才 navigateBack。
- 同版本 [ThreePaneScaffoldValue.kt L86–186](https://github.com/androidx/androidx/blob/d7a195c70c7d0cc41b9fb7859318d9448e0f7058/compose/material3/adaptive/adaptive-layout/src/commonMain/kotlin/androidx/compose/material3/adaptive/layout/ThreePaneScaffoldValue.kt#L86-L186) 以目前及過往目的優先序配置有限 partitions，而非硬指定三欄；[AdaptStrategy.kt L26–111](https://github.com/androidx/androidx/blob/d7a195c70c7d0cc41b9fb7859318d9448e0f7058/compose/material3/adaptive/adaptive-layout/src/commonMain/kotlin/androidx/compose/material3/adaptive/layout/AdaptStrategy.kt#L26-L111) 對不足空間的 pane 支援不同 reflow、levitate／隱藏策略。不是把所有欄壓縮到最小。
- [BackNavigationBehavior.kt L33–70](https://github.com/androidx/androidx/blob/d7a195c70c7d0cc41b9fb7859318d9448e0f7058/compose/material3/adaptive/adaptive-navigation/src/commonMain/kotlin/androidx/compose/material3/adaptive/navigation/BackNavigationBehavior.kt#L33-L70) 的退出選項區分 pop latest、版型值改變、destination 改變、content 改變。重要 insight：多欄同時可見時，選不同詳細項不一定是畫面導航，但單欄可能是；可預先釐清「上一筆」「返回清單」「關閉目前工作流程」不可混同。
- [Android 官方樣例 fd63bdc](https://github.com/android/adaptive-apps-samples/tree/fd63bdc8ea013a526d8f651c1c52ba1b428bf257)，[ListDetailSample.kt L99–158](https://github.com/android/adaptive-apps-samples/blob/fd63bdc8ea013a526d8f651c1c52ba1b428bf257/CanonicalLayouts/list-detail-compose/app/src/main/java/com/example/listdetailcompose/ui/ListDetailSample.kt#L99-L158) 保留選取詞彙、依 pane 是否顯示調整清單選取呈現，切換細節與 BackHandler。樣例是固定資料，以 index 選擇；動態篩選／刪除產品應另使用穩定 content ID，不盲目複製。
- [Apple HIG Split Views](https://developer.apple.com/design/human-interface-guidelines/split-views) 說明 compact 尺寸的多欄會產生換行、裁切及操控困難；[SwiftUI NavigationSplitView 技術說明 TN3154](https://developer.apple.com/documentation/technotes/tn3154-adopting-swiftui-navigation-split-view) 於 compact 將多欄摺疊成堆疊並以最後有用欄為顯示對象。不同平台有相似問題與多樣實作，不表示遊戲必須導入 Android 或 Apple 元件。

## 狀態合約與副作用

一個資料集與業務權威；狀態模型可拆為：

- 選中的內容 ID、使用者目前的 pane/操作意圖、合法導航歷史；
- 查詢、排序、篩選、清單閱讀錨點（最好 ID＋在視口內偏移，不只 scrollTop，因字型與列高可能變）；
- 每筆資料的未儲存草稿、已提交權威資料、錯誤與等待中的操作；
- 版型投影（visible panes、fold、overlay、大小）、焦點與輸入類型。

**尺寸改變只改投影，不改業務結果。** 不重新執行購買／分解／完成、不得丟失草稿、不生成導航遞迴、不清空已選內容。寬屏一邊看詳情一邊編輯篩選，在變窄時應辨識當前操作意圖，不只看「曾選過詳情」就一定跳詳細。返回清單還原位置；失效 ID 依既定產品責任處理，不存取上一筆被刪除或已過期資料。詳情中的子 popup、對話、危險操作與權威交易參見[焦點連續性與事件所有權](interaction-continuity.md)，不能用響應式重掛載改變合法交易。

## 小型隔離原型：多欄強擠 vs 適應式

[80筆合成資料、實際原型及比較圖](../../experiments/adaptive-panes/README.md)，同一份資料、正文、16px字級、備註欄與操作；Chromium 六視口、三策略各一輪，共18輪，另走完整 resize/back/草稿流程。

| 390×844 直向 | 固定雙欄（最小760） | 壓縮雙欄 | 自適應清單／詳細 |
|---|---:|---:|---:|
| 詳情實際可見寬 CSS px | 170 | 225 | 390 |
| 草稿輸入可見寬 CSS px | 154 | 209 | 358 |
| 同一段正文行數 | 3（有視口外截切） | 6 | 4 |
| 頁面水平溢出 | 有 | 無 | 無 |

320×720 時壓縮雙欄的詳細寬184.6px、輸入168.6px、正文8行；自適應詳細320px、輸入288px、正文4行。844×390 仍有足夠雙欄空間，實測自適應詳細572.9px，不必所有手機一律單欄；短高視口內容仍內部捲動。示例760px斷點來自該原型，非標準或真機最適值。

同時實際操作：桌機篩選「設計」並選40，輸入未儲存草稿；390px 窄屏詳情仍顯示40與草稿，返回清單恢復 scrollTop 586、篩選與選中項；另寫42的草稿、再返回40仍能找回原草稿；橫向雙欄及320px旋轉仍維持ID/草稿；只有明按儲存才將計數0→1，展寬不重複儲存。最後由寬屏搜尋欄聚焦再縮小，保留清單操作而非強跳已選詳情。18輪未見 JS error；自適應6視口無水平溢出。

此原型只驗證操作、幾何與暫存記憶體狀態，不是正式存檔、資料伺服器、瀏覽器重新整理、IME、折疊裝置、真人閱讀效率或可及性完整實測。自適應在窄屏多了一次返回清單的路徑，故同時比較需求不能盲目採此方案；這類取捨須依使用者真正任務、並行資訊必要性與操作成本決定。

## 進一步：可重用元件應感知自己容器，而不只全域視口

多面板中的同一份詳細卡即使在1280px桌機，也可能只佔280px側欄；單純 viewport breakpoint 會錯把窄 panel 當桌機寬元件。反過來，足夠空間的元件不應因放在單欄頁或平板擴充而強制壓小。實際可用空間應由父布局提供，局部元件選適合自身尺寸的投影。

- [CSS Conditional Rules Level 5 固定 2025-10-30 WD](https://www.w3.org/TR/2025/WD-css-conditional-5-20251030/) 定義 container size query 與命名 ancestor 選取；巢狀 container queries 不必指向同一 ancestor。[CSS Containment Level 3](https://www.w3.org/TR/css-contain-3/) 的 size/inline-size containment 對應可查的軸。以 container-type:inline-size 搭配 container-name 讓查詢套用在該容器的**後代**；不能期待它直接根據自己布局自行回饋，而造成循環。
- [W3C Miriam Suzanne 的容器查詢演講](https://www.w3.org/2022/09/meetup/speaker-miriam.html) 說明 inline-size containment 不再由子內容自然推算大小，必須有外部布局提供尺寸。注意 shrink-to-fit / intrinsic 元件原本由內容撐開，直接加 containment 可能讓框本身縮成空盒；相關規範及實例見 [MDN container-type](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/container-type)。這不是只加一行 CSS 就肯定有益。
- [Chrome responsive layout guidance](https://developer.chrome.com/docs/modern-web-guidance/guides/css/css-layout) 建議 container queries 用於元件上下文；media queries 留給全頁布局、使用者偏好及輸入等全局條件。只需 CSS 改呈現時優先不用 JavaScript 重算，若 Canvas 實際渲染大小、資源或狀態需要重投影，使用 ResizeObserver 並處理 generation、卸載、預期尺寸及避免 cycle；[ResizeObserver 說明](https://developer.mozilla.org/en-US/docs/Web/API/ResizeObserver) 明示回呼更改監測尺寸可能在下一次 layout 再觸發，以 requestAnimationFrame 延後亦不自動消除循環。
- 不因局部縮窄重新建立業務狀態。全局 pane 導航及目的地仍由上節狀態合約管理；容器查詢主要處理元件視覺投影，不能替代草稿、聲音、計時、交易、焦點及場景生命週期。

[實際容器上下文補充試驗](../../experiments/container-context/README.md) 同一份帶80px以上摘要視覺與文字／按鈕的卡片，5種父容器請求寬度280、390、480、600、760px，3視口390/844/1280，對照 viewport >=520時轉雙欄、容器實際 inline-size >=480才轉雙欄，共每策略15個面板。結果：media query 有6/15窄容器被誤用雙欄，最小正文只66px，卻全部沒有水平溢出；container query 0/15誤用、最小正文254px。另測180px寬內容撐出的 inline-block，在無 containment 時外框182px；直接加 inline-size containment 時框2px、內容180px而溢出；由父提供182px寬後恢復正常。三視口一致。隔離測試為特定布局，非容器查詢全面勝出、也未量測真機效能；根據內容需求決定斷點，不固定使用480px。
### 排版視口、實際可見視口及輸入法覆蓋不是同一件事

2027-01-03 查閱 W3C [CSSOM View Module 2025-09-16 WD](https://www.w3.org/TR/2025/WD-cssom-view-1-20250916/)、[CSS Viewport Level 1](https://www.w3.org/TR/css-viewport/) 及 Chrome 官方 [Chrome 108 Android viewport 行為（2022）](https://developer.chrome.com/blog/viewport-resize-behavior)，源自標準草案與特定版本工程紀錄，並非所有瀏覽器及 WebView 當前行為保證；W3C [文件授權](https://www.w3.org/copyright/document-license/)。

- 排版 viewport 對應一般 CSS 版面、固定控制及 Canvas 尺寸；VisualViewport 另提供 width/height、scale、offsetLeft/Top、pageLeft/Top。瀏覽器的縮放如放大鏡縮小真正可見區域，但不必改 CSS 排版尺寸；裝置旋轉、頁面縮放、軟鍵盤及瀏覽器工具列各可能有不同影響。不要把 window.innerHeight 或 100dvh 當成所有情境的當下可見高度。
- 對需始終可及的少數輸入／狀態／返回控制，在合法情境觀測 VisualViewport resize/scroll（並依 page 座標與 layout offset 正確轉換），與普通 window resize 及 safe-area 分開，重新評估是否移動控制。若整個遊戲畫布因 visual zoom 重算，可能消除使用者放大效果或重置相機；避免把可及性縮放當成裝置旋轉。只在真正需要時調整少量覆層，不應用 visualViewport 反向縮放全部內容或搶走使用者捲動／放大選擇。調整時檢查縮放後控制本身的寬度是否仍能顯示，並與遮蔽、拇指範圍、閱讀方向、固定HUD做比較。
- Chrome 108 Android 的官方行為是預設只縮 visual viewport，viewport meta interactive-widget 可要求其他行為（resizes-content / resizes-visual / overlays-content），這不是任意 Safari/iOS支援保證。近期 WebKit 追蹤 [336511](https://bugs.webkit.org/show_bug.cgi?id=336511) 特定 Home Screen web app 橫向鍵盤覆蓋案例是一份問題報告，不是本庫實測；不以 UA 名稱或 visualViewport 高度差單獨認定鍵盤開／關。無可信可視介面資訊的情況，保留可捲及可達的使用者控制、正常輸入與可恢復狀態，不靠禁止放大或固定 inset 解決。
- 驗收分開正常視口、縮放、畫布旋轉、瀏覽器列、焦點及軟鍵盤、PWA獨立視窗、不同編輯區及真設備；測實際控制或文字在可見範圍內且業務狀態不變，不只問 DOM 有沒有 overflow。

[隔離 Chromium 實驗](../../experiments/viewport-coordinate/README.md)：390×844下使用 CDP 將 page scale 2，innerWidth/Height、100dvh 場景仍390×844，visual 僅195×422；原排版底部固定按鈕 top=794（移出可見範圍），示範性視覺區域控制 bottom=422。只觸發 visual-resize，未有 window-resize。回復 scale 1 並改成844×390 時場景才對應新版面，兩種 resize 均出現。初始 offset 均0，沒驗平移或鍵盤、Safari、工具列、真設備；此為瀏覽器縮放座標與排版不同的真實反例，不構成全部行動覆層的單一最佳實作。
