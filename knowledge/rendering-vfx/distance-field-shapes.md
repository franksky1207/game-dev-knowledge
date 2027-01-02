# 距離場圖形、可縮放符號與邊緣品質

> 2027-01-03 官方研究與開源作者資料確認，自行推導與小型數值實驗。未執行 msdfgen，未進行正式遊戲導入及 GPU 效能比較。

## 資料表示的選擇

圖示、輪廓、範圍提示、角色姓名、文字或 HUD 的縮放，常需要在像素低成本與高解析度邊緣清晰之間取捨。點陣圖儲存顏色或覆蓋率，放大濾波會展開既有的像素模糊；向量儲存邊界及填色規則，可依 output pixel rasterize；距離場儲存相對邊界的帶號距離，重建邊界後再於實際畫素尺度產生覆蓋率。選擇取決於內容；多色寫實美術不會因改用 SDF 而自動保存細節，複雜彩色插畫也不適合簡單單通道 SDF。

令形狀內 d>0、外 d<0，儲存 s=clamp(.5+d/R,0,1)，R 是完整距離編碼範圍，而非一側到邊界距離。線性取樣後距離近似 (s-.5)R。若畫面均勻放大，換算為畫面 pixel distance 之後可在 1px 寬邊界 window 估計 alpha=clamp(.5+d_screen,0,1)。實際邊緣的 pixel coverage 為形狀和 pixel footprint 交集的面積，不是距離線性 ramp 的恆等式；角落、小於一畫素的窄線、多個邊界距離相近等情況會誤差增大。非等向縮放與透視要用實際導數估算 footprint，不應用固定紋理距離當畫素寬度。WebGL1 的導數能力及不同 shader 平台要依實際版本查核。

要平滑可控輪廓及外發光，可將同一帶號距離依不同閾值產生多重 coverage；畫面寬度與素材尺度分離可避免縮放後 UI 線條突然過粗。二值碰撞、UI 命中區與技能判定等權威不能由這個近似距離場反推；圖形外光和 gameplay hitbox 分離。

## SDF 與 MSDF 的取捨

Valve 的 2007 年方法以距離資訊改善向量式紋理的放大與特殊效果，不代表低解析度任意字形都能復原。Chlumsky 的 MSDF 方法將不同輪廓邊映射到數個距離通道，由取樣的 RGB 中位數重建；單通道在尖角內外切換最近邊時，雙線性插值容易捨去交角，MSDF 為保存分段輪廓資訊而設計。需要確保 source 的向量輪廓、色邊分類、距離範圍、重建規則合法；不是把普通 RGB 圖像當成三通道距離場。msdfgen 文件說明 MTSDF 可另保留 true signed distance 於 alpha；尖角和柔和光暈可能用不同資料通道。其資料應視作線性數值，sRGB 解碼會移動 0.5 閾值而變形。不同取樣、錯誤中位數或壓縮可產生不當交界；圖集污染另見[透明取樣與圖集](alpha-atlas-sampling.md)。距離場也不替代字形 shaping、斷行、筆畫、CJK 小字 hinting、fallback 及可及文字 DOM。

## 隔離數值與畫面證據

[原創實驗](../../experiments/distance-field/README.md)以圓、方、寬 .028 的窄矩形，16×16 單通道 8-bit source，4 texel 距離範圍，固定 .23px 子像素位移，輸出8、16、32、64、128。比較雙線性覆蓋率、雙線性 SDF 重建、直接解析式 SDF 與 32×32 子樣本估計的 coverage 參考。結果是合成幾何近似，不是 msdfgen 實測或真 GPU 速度。

| 形狀／輸出 | 點陣 coverage MAE | SDF MAE | 解析 SDF MAE |
|---|---:|---:|---:|
| 圓 128 | 0.04527 | 0.00192 | 0.00028 |
| 方 128 | 0.04693 | 0.00284 | 0.00020 |
| 窄線 128 | 0.01894 | 0.00248 | 0.00009 |
| 窄線 8 | 0.01668 | 0.02735 | 0.02728 |

[縮覽](../../experiments/distance-field/preview.png)實際目視：普通點陣放大明顯模糊，SDF 圓清晰但方角變圓、窄線尖端有形變；解析式方角更清楚。128 方形的 SDF coverage 面積少約 27.75 output pixels，證明整張小 MAE 可能掩蓋重要角落誤差。8px 窄線中 SDF（甚至解析式）輸出 MAE 反比覆蓋率點陣更大；簡單距離 ramp 並非多邊界 subpixel 真面積，放大成功不能保證縮小。精細線條、洞、多色細節、字形、不同像素偏移、縮放、DPR 和光暈要以實際用途檢查，避免全 UI 改用 SDF。小圖示可能保留專門 optically adjusted raster 層級，向量或程序化圖形可能更合適。若需要性能量測，固定畫面內容和尺寸對比真正 atlas bytes、GPU pass、GPU memory、draw calls、不同 device frame time，而不是以16×16 原始 bytes 推論實際分發大小或真機 fps。

## 來源

- Valve Chris Green, *Improved Alpha-Tested Magnification for Vector Textures and Special Effects*（2007），[Valve 官方出版入口](https://www.valvesoftware.com/en/publications)，原研究；沒有下載其遊戲圖像或複製論文圖片。
- Viktor Chlumsky [msdfgen](https://github.com/Chlumsky/msdfgen) 開源作者文件、方法與論文入口，[v1.12 tag](https://github.com/Chlumsky/msdfgen/tree/v1.12)，tag 以 git ls-remote 核對 85e8b3d47b3d1a42e4a5ebda0a24fb1cc2e669e0。官方 README 含 linear channel、median、screen-pixel range 說明，作者 [距離閾值與處理](https://github.com/Chlumsky/msdfgen/discussions/133) 及 [supersampling opacity vs distance](https://github.com/Chlumsky/msdfgen/discussions/141)。專案採 MIT，未使用其程式，不將本實驗稱為 MSDF 效能或比較測試。
