# 場景結構、繪製順序與快取：保留式渲染的分工

> 證據：PixiJS v8.14.0、Godot 4.4.1-stable 固定版本原始碼確認；附獨立 Chromium Canvas2D 合成比較；尚無實際 PixiJS/Godot 引擎或真機效能量測。適用於 2D 遊戲、互動地圖、資料視覺化及其他持續變動的複合畫面；不代表推薦導入任何特定引擎。

## 一、把三種關係分開

保留式渲染維持跨影格的物件結構，不等於每幀完全沒有工作。應先區分：

1. **邏輯／變換樹**：物件歸屬、生命週期與 local-to-world 座標；角色頭上標籤要跟著角色，但不代表一定要在角色的繪製順序中。
2. **繪製順序／呈現層**：地板、場景物、可動實體、景深／遮擋、前景及螢幕 HUD；依可見意義及遮擋而不是工程目錄組織。
3. **渲染工作邊界**：何時重新建立繪製指令、更新變換或紋理、合批、離屏重新渲染與釋放；與前兩者關係密切，但不是每個邏輯節點都應成為獨立 GPU layer。

PixiJS 中，RenderLayer.attach 只改渲染歸屬，原物件仍留在原場景樹並由原父節點決定 transform；collectRenderables 於圖層的收集位置走訪所附物件。Godot CanvasLayer 可建立獨立於世界相機的 HUD、轉場等層。共同原理是**保持座標歸屬、畫面優先度與遊戲判定分離**，而不是用視覺分層決定行走、傷害或滑鼠事件優先度。

### 遮擋不只是 zIndex

俯視或斜角的角色與景物，常以「腳底或物件接地錨點」而不是圖片頂端排序。用穩定 ID／既有次序作同值決勝；長景物可拆地基、接地部分、前景遮擋等，不宜拿整張圖片包絡最高點排序。

Godot 4.4.1 的 canvas cull 實作先計算插值後的 transform 及像素對齊，再收集 Y-sort 子節點及排序，並保留 parent/absolute z。這顯示**排序必須使用與實際呈現一致的座標時間點**；若畫角色使用上一物理 tick 插值但排序仍查最新權威座標，交錯經過的瞬間可能先改遮擋、後移動，造成不連續。不同 z 層仍可分離；同一 Y-sort 子樹不會自動處理整座景物的深度、半透明遮罩及角色全身碰撞，也不能推論其輸入或邏輯次序。

可行模式：地面靜態底景→可穿插的中景／角色（呈現座標排序）→需要遮住角色的屋簷樹冠等前景→可讀資訊層。關鍵標籤可以維持可理解性，但不是全部穿牆顯示；被遮住的資訊何時淡化或提示，是產品設計而非通用渲染規則。

## 二、PixiJS 原始碼揭示的三級更新

| 更新模式 | 核心原理 | 適用 | 主要代價 |
|---|---|---|---|
| 指令重建 | 物件新增／移除等結構改動標記 structureDidChange；重收集 renderables、重建 instructions | 需要變換拓撲或渲染關係的真更新 | CPU、批次重建；不可為追求節省而漏掉合法變更 |
| 保留指令、局部更新 | 結構不變時驗證 renderable，依 dirty queues 更新節點／相對變換、GPU buffer；群組整體用 uniform transform | 相機移動、穩定 HUD 或 NPC 群組，個別子物件仍可動 | 各群組各自 instructions、直接群組會中斷父批次；過度分組反而貴 |
| 內容快取為 texture | 離屏把相對靜止的子樹渲染成一張紋理，未失效時重用；更新時重取 bounds／texture，重新渲染 | 靜態複雜圖形、標題、背景裝飾 | GPU 記憶體、重新繪製、重取紋理、放大模糊、抗鋸齒／邊緣／透明合成改變 |

原始碼路徑如下：RenderGroup.addChild/removeChild 標結構髒；RenderGroupSystem._updateRenderGroups 依標記分支；updateRenderGroupTransforms 依深度 queue 及 updateTick 去重，檢查重新掛父後的群組／深度才更新；RenderGroupPipe._addRenderableDirect 呼叫 batch.break，_executeDirect 設群組 uniform 後執行其 instructions；cache 路徑用 local bounds、resolution、antialias 與 TexturePool 取得紋理，在 textureNeedsUpdate 時再進 render target。這些是版本內具體實作，並非 API 永久保證。

**選擇原則**：先依改動頻率與自然座標分組，而不是「每物件一個 RenderGroup」；結構屬性改動與單純 transform／alpha 改動分開。不動的子樹才優先考慮 raster cache。空間很大但視口很小的世界應比較可見區域／chunk 與整個大背景快取，因為快取面積與裝置 pixel ratio 的平方相關。

## 三、合批是相容性的問題，不是單純物件數

PixiJS Batcher.break 依調整後的 blend mode、primitive topology 及可容納 texture source 數決定何時結束 batch；同一 texture source 的相容元素能重用 texture slot。不同物件的重疊順序會限制能否重排。不能為了減 draw call 任意交換半透明或遮擋順序，也不能把「draw call 少」直接等同於幀率高。必要時比較：

- 同畫面下，穩定結構及 dirty 更新與每幀重建的 CPU 成本。
- 同視覺下共用材質／紋理圖集和原分散紋理所造成的 batch 中斷（包括 mask／blend／shader 等）。
- 原始繪製與靜態 raster cache 的失效率、生成成本、解析度與記憶體峰值。
- 可見性 culling 的對比：若 CPU 遍歷與 bounds 計算成本超過減少的 GPU 工作，culling 不是必勝；若大量物件不可見，明確 chunk bounds 和視域裁切較容易獲益。

透明物件、不同圖層及多重 render target 的像素混合都可能有 overdraw；「物件數」、「GPU指令數」、「實際像素面積」要分開量測。

## 四、資源生命週期及驗收

在所查的 v8.14.0，TextureGC 以**畫到螢幕的幀數**計數，預設 maxIdle 3600 frames、checkCountMax 600 frames，且只涵蓋條件符合之 texture source；render target 非同一時計，非所有 texture 自動卸載。這不等於固定 60 秒、不是 JavaScript GC，也不應依賴它回收已知離場的暫時資產。以共享 asset ownership/refcount 保護仍使用的資源，場景退場時停止 ticker／取消未結束工作，釋放由該場景獨占的紋理；下一次進場記錄新載入／解碼／GPU upload，避免延遲尖峰。引擎 API 隨版本變更者應重核原始碼。

近似最小 RGBA8 texture 容量：W×H×4 bytes；兩軸解析度乘 2 時容量 ×4。1024² cache 約4 MiB；2048² 約16 MiB；4096² 約64 MiB。這不含 mipmap、MSAA、depth stencil、雙緩衝、重複解碼及實際 GPU 對齊。僅下載檔 bytes 小，無法推出 GPU 低用量。快取生成前後並存的峰值，才可能是低階裝置真正風險。

驗收應固定場景、視口與輸入：留意交錯遮擋、半透明、相機 pan／zoom、視口尺寸改變、密集動態、進場登入或離場、進出取消、失效重建是否影響正確性。量 p50/p95 幀間與主執行緒成本、render call／batch、快取 miss／重建、texture 峰值及視覺差異；不使用單張好看截圖、JS 指令時間或 CPU/GPU 理論公式充當實機幀率。引擎 culling、cache、layer lifetime 都需在所採版本及實際硬體驗證。

## 五、獨立合成瀏覽器實測：快取不必然勝過裁切

[實際 Canvas2D 區塊快取比較](../../experiments/chunk-cache/README.md)：原創2048²、4800矩形靜態場景＋同一動態標記／HUD，640×360及390×844，平移與相機跳轉＋局部改色；四種方法、兩次96 frame 測量，84個取樣畫面逐RGBA完全一致。既有 Chromium headless shell 151.0.7922.34、--disable-gpu、DPR1；畫面非真實遊戲、GPU或手機。

代表案例：390×844 相機跳轉及局部改色，full-redraw p95 JS submit 3.2–3.3ms、viewport-cull 0.5ms、world-cache 1.1ms、tile-cache **10.8–12.4ms**，雖然 tile-cache 名目快取峰值6MiB（相對全圖16MiB）、總繪製呼叫少，但此路徑觸發76次新區塊 cache。全圖 cache 的穩態提交低，第一次生成最高177.1ms，640×360相機跳轉及編輯案例其中一輪出現單幀 submit153.9ms。其餘詳細兩輪數據與命令計數見實驗。rAF p95 大多仍近16.7ms，偶發多種長影格，雲端共享負載未隔離，不宣稱 FPS 改善或通用 culling 必勝；JS submit 不是 GPU / scanout，名目 cache bytes 不是實機記憶體。

設計含意：空間快取分割、LRU、預先索引和 dirty 仍要依跳轉速度、變動區域、目前 viewport、首張／重新建立的工作成本選擇。組件化和指令減少只描述某一部分瓶頸；實際證據若顯示 cache churn 拉高尾延遲，可先採低複雜度可見裁切，再按問題增加有預算的準備或快取。不要一開始為所有大場景建立巨型 raster cache 或大量切片。

## 來源、版本與證據界線

查閱日期 2027-01-02。以下開源檔案僅閱讀原始碼，未安裝或執行引擎、未複製原始碼或第三方資產。此頁的方法與公式為跨來源提煉，應用結論仍須實測。

- PixiJS v8.14.0，固定 commit [4cfcbc08446c1cc2480f00124474e892dd6a4e4b](https://github.com/pixijs/pixijs/tree/4cfcbc08446c1cc2480f00124474e892dd6a4e4b)，[MIT license](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/LICENSE)。
  - [RenderGroup.ts](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/scene/container/RenderGroup.ts)、[RenderGroupSystem.ts](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/scene/container/RenderGroupSystem.ts)、[updateRenderGroupTransforms.ts](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/scene/container/utils/updateRenderGroupTransforms.ts)、[RenderGroupPipe.ts](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/scene/container/RenderGroupPipe.ts)：結構、失效、群組 transform、快取。
  - [RenderLayer.ts](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/scene/layers/RenderLayer.ts)、[Batcher.ts](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/rendering/batcher/shared/Batcher.ts)、[TextureGCSystem.ts](https://github.com/pixijs/pixijs/blob/4cfcbc08446c1cc2480f00124474e892dd6a4e4b/src/rendering/renderers/shared/texture/TextureGCSystem.ts)；官方[Render Groups](https://pixijs.com/8.x/guides/concepts/render-groups)、[Render Layers](https://pixijs.com/8.x/guides/concepts/render-layers)、[Performance Tips](https://pixijs.com/8.x/guides/concepts/performance-tips)（8.x 文件持續演進，不假定新版細節等於所查固定版）。
- Godot 4.4.1-stable，[49a5bc7b616bd04689a2c89e89bda41f50241464](https://github.com/godotengine/godot/tree/49a5bc7b616bd04689a2c89e89bda41f50241464)，[MIT license](https://github.com/godotengine/godot/blob/49a5bc7b616bd04689a2c89e89bda41f50241464/LICENSE.txt)。實查 [renderer_canvas_cull.cpp](https://github.com/godotengine/godot/blob/49a5bc7b616bd04689a2c89e89bda41f50241464/servers/rendering/renderer_canvas_cull.cpp) 的 _collect_ysort_children／_cull_canvas_item，搭配 4.4 [CanvasItem](https://docs.godotengine.org/en/4.4/classes/class_canvasitem.html) 與 [Canvas layers](https://docs.godotengine.org/en/4.4/tutorials/2d/canvas_layers.html)。
- web.dev [Rendering performance](https://web.dev/articles/rendering-performance) 與 [High-performance CSS animations](https://web.dev/articles/animations-guide)：DOM style/layout/paint/composite 亦有不同更新成本，transform/opacity 優先考慮，但 compositor layer 並非免費，will-change 不宜無條件加於所有元素。
