# 環景投影、跨視口取景及多解析度載入

> 證據：Pannellum 2.5.7、Marzipano 0.10.2 固定原始碼、原創合成球面方向模型。適用於虛擬導覽、教育場景、互動展館、遊戲室內／背景等。未執行第三方 viewer、未檢驗真實照片、正式產品、實體手機或視覺舒適感。

## 一、原圖、鏡頭及畫面比例的契約

equirectangular 影像將經度／緯度映射為平面像素（完整360°×180°常為2:1）；這是球面資料的表示，不是自然透視的觀賞畫面。2:1 構圖的普通寬景圖不必然是正確球面資料，將它任意當球面會扭曲建築比例。局部球面需明確 yaw/pitch 範圍或 haov/vaov/中心偏移，不能只從圖片尺寸推導缺少的方向。若真素材原為普通2D場景，可採 art-directed flat crop/contain 或多層構圖，不強制投影。

從鏡頭 yaw/pitch/roll 及視口 aspect 建立 rectilinear perspective，每畫面像素轉為 camera-space ray，旋轉到世界方向，以 atan2 算經度、緯度，再檢查來源覆蓋範圍及 sample texture。這能做到投影畫面滿版而不把來源圖整張拉伸；但只有旋轉方向而非真正自由3D位移，近處物體缺乏正確 parallax/遮擋／深度。如果角色或可互動點需要位置與環景搭配，保存方向／地圖權威，呈現投影計算可見位置，不能把背景視覺深度直接當碰撞或導航資訊。

對長寬比 a=W/H、水平與垂直視角 hFOV、vFOV，有：

- vFOV = 2 atan(tan(hFOV/2)/a)。
- hFOV = 2 atan(a·tan(vFOV/2))。
- 鏡頭內中央水平／縱軸投影 x=f·tanθ，角度導數 f·sec²θ；同方向近中央與邊緣放大程度不同。尤其 rectilinear FOV 趨近180°時邊緣伸展急遽，滿畫面不等同維持構圖。

採用何軸固定，取決於主體：需要完整橫向建築、角色並列或導覽路標，與需要上下視野的直向場景不是同一需求。明確區分「FOV 上限」、「合法原圖方向」、「鏡頭姿勢」和「實際主體取景」。固定一軸、裁掉內容或調整另一軸都會改可看範圍；需要有方向提示、調整鏡頭／構圖、可操作控制或靜態備援。主體總在正面不代表其它可能鏡頭姿勢不越界。

### 方向穩定性

- 相機朝向在不同尺寸／旋轉時宜依方向數值保存，不用舊畫面 pixel position 推算新方向；不要每次進頁重置鏡頭而忽略使用者意圖。若原場景換到新位置須重新取景，可用語意錨點而非一律沿用前一 yaw。
- 熱點/方向標記依同一個 ray/projection transform 投影；背面、在可見視錐之外或缺少資料的方向不能隨意 clamp 到螢幕邊變成可點假位置。HUD安全區與美術構圖設計要排除重疊，真實互動再查權威位置。
- ±180°接縫需最短等價方向插值。處理 pitch 極端、視錐角落和 roll，不單用 h/2、v/2 的 yaw/pitch 額外限制就宣布全畫面合法。最簡單可先固定中心／受限鏡頭；自由旋轉必須驗證整個 frustum 與原圖合法範圍。

## 二、原始碼對比：投影與漸進品質

Pannellum 2.5.7 libpannellum.js 的 render 根據 drawingBufferWidth/Height 由水平 FOV 算出垂直 FOV 與 focal，fragment shader 在 camera→sphere 中旋轉 roll、pitch，算 lambda/phi 後 wrap 經度，按局部球面範圍判斷背景與紋理取樣；pannellum.js 的 constrainHfov 及 yaw/pitch 約束會考慮局部原圖方向、view aspect 及 avoidShowingBackground，但實際角落和鏡頭路徑需個案驗證。multires 路徑由 per-frame projection、相機 yaw/pitch、LOD 尋找可見 cube tiles，移除不可見尚未執行的請求，淘汰舊節點時顯式 gl.deleteTexture。

Marzipano 0.10.2 使用垂直 FOV 與獨立 hfov/vfov limiter；RectilinearView.intersects 以 frustum plane 做可見磚裁切，保守允許 false positive 不允許漏可見磚；selectLevel 將 viewport/DPR 與投影覆蓋比一起考慮。Stage._collectTiles 等方法先記偏好的可見磚、可用較高解析 children 補位或可用最近 parent fallback，較粗解析度可先載入，繪製 fallback 保持正確優先順序。TextureStore 分目前可見、最近可見與引用計數 pinned；離開後可依容量釋放，預覽低層有條件保留便於旋轉時快速填滿。

兩種架構同時說明，**已能交互且不缺方向、目前清楚可看、最高解析度全部載完，是三個不同里程碑**。小／中型環景可優先一張原圖；高解析度大景需比較 cube 多解析度、tile preload/evict、JPEG/WebP 或 GPU texture route、最高層細節與下載量。不要因有成熟切片工具就把品質、縫線、方向、亮色一致性或耗電風險視為已解決。Marzipano repo 已標示2026-04-20歸檔，本篇把固定版視為架構證據而不是建議新產品無條件採用無維護依賴。

## 三、54情境合成幾何實驗

[原創球面方向研究](../../experiments/panorama-framing/README.md) 建立 yaw±90°、pitch−30~60° 的局部來源，六固定方向 landmark，六視口×三個鏡頭姿勢×三FOV策略。以每一像素中心 ray 判斷是否有來源資料，計 landmark 投影可見點，另算中心橫／縱切線的 edge magnification（不是全面 distortion metric）。

中央鏡頭 yaw0°、pitch15°：

| 視口 | H固定90°：V / 無資料面積 / landmark | V固定60°：H / 無資料面積 / landmark | H≤100°且V≤75°：H/V，無資料面積 / landmark |
|---|---|---|---|
| 1280×900 | 70.22°／0%／4 | 78.78°／0%／4 | 95.00°/75°，0%／6 |
| 390×844 | 130.40°／45.72%／4 | 29.88°／0%／2 | 39.05°/75°，0%／2 |
| 320×720 | 132.08°／47.80%／4 | 28.78°／0%／2 | 37.66°/75°，0%／2 |
| 1024×360 | 38.74°／0%／1 | 117.32°／0%／6 | 100°/45.47°，0%／3 |

[合成縮覽](../../experiments/panorama-framing/panorama-framing.preview.png) 可見直向固定水平90°令 vFOV 超過130°，空區域及邊緣變形；固定垂直60°或兩軸上限消除該中央姿勢空白，但橫向內容被裁成只剩2/6 landmark。短橫向1024×360 固定H90°則只看到一個 landmark，若固定V60°雖看到6個，H擴為117.32°，邊緣幾何放大明顯上升。**一種FOV數字不能同時保證所有視口的主體可見和邊緣品質。** 雙軸上限也不是局部資料合法性證明：390×844 pitch35° 即使限制 H100/V75，仍有17.24% ray 超出來源範圍，需要合法 pose clamp、縮小 FOV、換構圖或明確可接受的背景填充政策。

這是合成網格方向的數值結果，沒有實際原畫、美感、人類可及性、WebGL、相機手感、真機效能或正式產品證據。FOV角度及6 landmark 均是本模型參數，非通用規格。

## 四、驗收方法

- 用實際合法源圖（完整/局部、具直線與可識別地標），驗證方向、seam、熱點、幾何比例及不同視口（包括直向與短橫向）、旋轉或縮放不失去操作。由設計指定主體位置及最小可辨識面積，非只用滿版像素占比。
- 階段比較首次有完整涵蓋的低解析度、使用者何時可轉動、所需 tile 加載完成時間、目標畫質、方向快速變換的廢棄請求／快取、fallback 接縫、資源峰值、離開時 renderer 和 camera timer/owner 是否釋放。
- 靜態／無 WebGL 備援應呈合理方向、有必要互動資訊及退回策略，不重用一張原 equirect 當相同透視體驗。真實產品採何種視覺補救應另行實證決策。
- 背景／敘事／導航中量測實際畫面、可及性及真人感受；device orientation 或 WebXR 需要實際同意與相容性，不假設轉一圈越大越沉浸。

## 來源（2027-01-02）

- Pannellum 2.5.7，[a5e2f25d960270b6cdd6136d2c18c21f745bba0e](https://github.com/mpetroff/pannellum/tree/a5e2f25d960270b6cdd6136d2c18c21f745bba0e)，[MIT COPYING](https://github.com/mpetroff/pannellum/blob/a5e2f25d960270b6cdd6136d2c18c21f745bba0e/COPYING)；實讀 [libpannellum.js](https://github.com/mpetroff/pannellum/blob/a5e2f25d960270b6cdd6136d2c18c21f745bba0e/src/js/libpannellum.js)、[pannellum.js](https://github.com/mpetroff/pannellum/blob/a5e2f25d960270b6cdd6136d2c18c21f745bba0e/src/js/pannellum.js)；官方 [partial panorama](https://pannellum.org/documentation/examples/partial-panorama/)、[reference](https://pannellum.org/documentation/reference/)、[multiresolution](https://pannellum.org/documentation/examples/multiresolution/)。
- Marzipano 0.10.2，[eb116412d1b7c6df08906e9affcc9d3d65b5906f](https://github.com/google/marzipano/tree/eb116412d1b7c6df08906e9affcc9d3d65b5906f)，[Apache-2.0 license](https://github.com/google/marzipano/blob/eb116412d1b7c6df08906e9affcc9d3d65b5906f/LICENSE)，實讀 [Rectilinear.js](https://github.com/google/marzipano/blob/eb116412d1b7c6df08906e9affcc9d3d65b5906f/src/views/Rectilinear.js)、[Stage.js](https://github.com/google/marzipano/blob/eb116412d1b7c6df08906e9affcc9d3d65b5906f/src/stages/Stage.js)、[TextureStore.js](https://github.com/google/marzipano/blob/eb116412d1b7c6df08906e9affcc9d3d65b5906f/src/TextureStore.js)；官方 [docs](https://www.marzipano.net/docs.html)、[RectilinearView](https://www.marzipano.net/reference/RectilinearView.html)；[官方 repo](https://github.com/google/marzipano) 歸檔狀態需正式採用前再查。
- 原始碼僅閱讀，未安裝 viewer、未載入第三方環景圖像；本庫方向模型與圖例完全獨立撰寫。
