# 畫面像素相位、鏡頭與物件附著的一致性

> 官方引擎文件確認，自編 Chromium Canvas2D 實際像素讀回；2027-01-03。隔離實驗不是正式遊戲或實體高 DPI 裝置驗收。

## 不要將銳利、位置正確、運動連續混成一個目標

像素風素材有刻意的格線語言，可用整數倍率的內部畫面、合適的 nearest filtering、render-only pixel snapping 維持樣式；依裝置可能有黑邊、可用視野縮窄、低分辨率及逐像素跳動。較高解析美術或文字不必採同一低解析方式；以 device pixel ratio 在正確大小的 canvas 上渲染，比純 CSS 拉一張低解析畫布通常更容易保持畫面精細。較慢的鏡頭移動、行走、長方框、NPC 附掛標記、戰鬥血條、滑動 UI 都可能因像素相位產生抖動；要區分動態位置跳動、動態排版、紋理取樣與畫面更新不穩，不應全歸因於 fps。

對共同移動的物件，計算相對畫面位置 s=world-camera，依選定策略在最末端投影後才處理取整。若 world 和 camera 先後各 round，減法不與取整交換：round(w)-round(c) 不等於 round(w-c)，誤差可接近一個 device pixel。兩者同時正向但各自跨相位的時點不同，視覺甚至可能短暫反向。對共同附掛的標記、姓名/血條、陰影或粒子 anchor，將主體或共同父節點投影後整數化，再以穩定偏移合成，可消除彼此間相位跳動；而非每個部件獨自 round 再相減。共同父節點的整體位置仍可能跳，附掛子件仍可能落在 subpixel 上。若真需求是全 pixel art 整數格，應依實際設計將相對偏移本身定義在格線，不應強迫普通視覺的所有相對距離整數化。

Godot 分開 2D transform snapping（origin）與 vertex snapping（final 頂點），文件提醒一起用可能使移動更不平滑，尤其 camera smoothing。Unity URP PixelPerfectCamera GridSnapping 分離 PixelSnapping 與 UpscaleRenderTexture；後者先以參考解析度附近 render texture 再放大。這些是特定像素風構圖取捨，非所有 2D 遊戲的必要做法。

## 隔離真瀏覽器像素證據

[重現](../../experiments/pixel-phase/README.md)、[程式](../../experiments/pixel-phase/probe.cjs)、[資料](../../experiments/pixel-phase/results.json)。120 帧、固定物件與鏡頭路徑（物件每步 0.14 world unit，鏡頭每步0.08，畫面應向前0.06），附掛件保持3.37 CSS px 相對偏移。用 DPR 1/2/3 倍數將投影位置變成 device pixels，在 Chromium 2D canvas 個別繪製 8×8 **device px** 白色方塊，再 readPixels（getImageData）計算 alpha 質心。DPR 模擬只改投影倍率和回算 CSS，不宣稱模擬真實高 DPI 螢幕、美術或文字。其方塊固定 device 大小而非同比例物件，適於取樣相位隔離。

| DPR 1 策略 | 119次位移中停住/倒退 | 最大畫面位置誤差 CSS px | 附件相對距離波動 CSS px |
|---|---:|---:|---:|
| 不取整 | 0/0 | .00332 | .00735 |
| 每個物件直接 round 投影 | 112/0 | .50 | 1 |
| 世界物件與鏡頭各自 round | 98/7 | .88 | 1 |
| 主件 round 後沿用附掛偏移 | 112/0 | .50 | 小於浮點 1e-12 |

在 DPR2/3，分開 round 的相對波動降至 .5/.3333 CSS px，仍有14/14次負向 device px 步，直接 round 投影無負向步但大量 holds。共同父 node 只消除附掛波動，不消除主物件的 stepping。未取整對單色方塊面積波動約 .03137px²（8-bit alpha 量化）；不意味真實插畫紋理、文字、alpha-composite 會得到相同結果。

## 導入與驗收

- 鏡頭、角色、物件、附掛、遮罩、安全區的座標契約一致；保持物理／碰撞／導航的連續權威，渲染層取整不回寫實際位置。
- 低速和移動中的相位測試比一張靜態截圖更容易揭露 bug。對移動、停下、反向、縮放、尺寸改變、變速 camera、不同 DPR 真實錄影；附掛 UI 與角色中心、地圖切片鄰接點、sprite 每格、畫面最終像素及真裝置 fps 共同驗收。
- 選擇取樣／素材表示與呈現時間各有責任，見[圖集取樣](alpha-atlas-sampling.md)、[模擬與呈現時間](../animation-game-feel/simulation-presentation-time.md)。若出現場景縮放／位移整體跳動，也要檢查下方即時文字行數、layout、viewport resize、CSS canvas 尺寸與 backing store，不可只關閉震動特效或提高固定 HUD 高度。

## 來源

- Godot [ProjectSettings 4.5](https://docs.godotengine.org/en/4.5/classes/class_projectsettings.html)、[RenderingServer 4.6](https://docs.godotengine.org/en/4.6/classes/class_renderingserver.html)、[多解析度 4.4](https://docs.godotengine.org/en/4.4/tutorials/rendering/multiple_resolutions.html)，官方文件 CC-BY-3.0，未安裝引擎或執行其原碼。
- Unity [URP 14.0.2 GridSnapping](https://docs.unity3d.com/ja/Packages/com.unity.render-pipelines.universal%4014.0/api/UnityEngine.Experimental.Rendering.Universal.PixelPerfectCamera.GridSnapping.html)（日文介面頁、英文 API 描述）、[PixelPerfectCamera](https://docs.unity3d.com/kr/Packages/com.unity.render-pipelines.universal%4014.0/api/UnityEngine.Experimental.Rendering.Universal.PixelPerfectCamera.html)，Unity 文件依站點條款，僅整理設計方法，不搬用原碼或圖片。
