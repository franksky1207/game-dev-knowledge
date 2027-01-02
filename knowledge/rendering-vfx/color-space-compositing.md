# 線性光、顯示編碼與透明合成管線

> 規範與官方文件確認；實際 Chromium WebGL2 FBO / Canvas2D / CSS 像素讀回，2027-01-03。不是色彩管理螢幕、HDR、不同瀏覽器、真機效能或玩家視覺驗收。

## 不同顏色問題應採不同空間和契約

sRGB 數值是顯示編碼，不等於光能。針對 sRGB 色彩，0–1 的編碼 x 轉線性光：x≤.04045 時 x/12.92，否則 ((x+.055)/1.055)^2.4；線性光 y 編回 sRGB：y≤.0031308 時 12.92y，否則 1.055 y^(1/2.4)-.055。alpha、距離圖、normal vector、mask 與材質控制值不是顯示顏色，不能因素材格式為 PNG/WebP 即套顏色函數。

- 光能加總、光照、重取樣、光影混合通常要在線性空間做物理意義一致的計算；線性平均黑與白為 .5 linear，對應 .73536 sRGB、約188/255。若把 sRGB bytes 當線性量直接平均，128/255 螢幕線性亮度只有約 .216，通常偏暗。
- UI 感知色盤、漸層、插值路徑、對比與可辨識性是不同需求；Oklab 等感知空間對等距變化有不同近似，不等於線性光。參見[感知色盤](../art-direction/perceptual-palette.md)。成熟作品可以刻意選擇較暗、較飽和或較不均勻的效果；不應以「線性光物理正確」作為重做所有已驗收美術的唯一理由。
- sRGB 和 display-P3 不只是 transfer 函數，原色基底與 gamut 不同。瀏覽器可能做色彩空間轉換，HDR 還有 tone-mapping 及呈現設備能力。此研究限定 sRGB/sRGB-linear，無 P3/HDR 實測。

RGBA8 是 UNORM 數值格式，framebuffer encoding 通常為 LINEAR；其內部沒有宣告 RGB 數值已代表物理線性光。如應用程式把 sRGB 編碼直接放入一般 RGBA8 並呈現到 sRGB 顯示，可能算術上對編碼值混合。反之，如果運算一直為線性，最後做正確顯示編碼，RGBA8/FBO 不會天然產生「色彩混合錯誤」。WebGL2 sRGB 取樣／FBO 與普通 RGBA8 要明確區分。Khronos ES 的 sRGB framebuffer 混合規則：既有 RGB 值轉為線性光後混合，輸出再進行編碼；alpha 並不做 sRGB transfer。若含 linear HDR 中間值受 normalized storage 限制，還可能截斷；需按需求用浮點格式並驗證設備可用性和成本。不要只因色彩名稱相同對所有紋理套 sRGB。

## 預乘透明度同樣有運算順序

當真正使用 linear-light P=a*C 之預乘顏色，先解碼 C 再乘 alpha；若為了儲存到 sRGB texture 再編碼 P，alpha 仍保持線性資料。若用 sRGB 整數直接乘 alpha 再將結果當 sRGB texture 解碼，通常不是相同 P。例如 128/255 灰色解碼 ≈.216，alpha .502 乘後≈.108，編碼約92；128×.502 約64 先存再解碼≈.051，比正確的半透明貢獻小約一半。透明取樣與混合因子另見[透明邊界](alpha-atlas-sampling.md)。texture upload 時的 Canvas/HTML/ImageBitmap color conversion 和 premultiplication、shader sampling、FBO encoding、頁面合成及瀏覽器輸出皆有各自契約，不能依圖檔副檔名猜測。檢查素材 metadata/色彩 profile、是否為資料 texture、混合因子、是否已預乘及何時預乘；用代表性半透明中灰和彩色樣本測，不能只測黑白端點或不透明色（端點在兩 transfer 中相同）。

## 同一環境實際讀回

[隔離原型](../../experiments/color-space-blend/README.md)、[程式](../../experiments/color-space-blend/probe.cjs)、[結果](../../experiments/color-space-blend/results.json)。實際 WebGL2（software Chromium）使用兩種完整 FBO，1×1 目標、RGBA8 或 SRGB8_ALPHA8，讀取 framebuffer color encoding 與各四通道；plain shader、2×1/1×1 texture typed bytes、單色 blend。FBO ReadPixels 讀原儲存 bytes，不是螢幕亮度。

| 操作（灰 RGB 各通道相同） | RGBA8 raw | SRGB8_ALPHA8 encoded |
|---|---:|---:|
| 半透明白疊黑一次 | 128 | 188 |
| 同白反覆疊4次 (逐次寫回8-bit) | 128/192/224/240 | 188/225/241/248 |
| 黑白紋理 midpoint | 128 | 188 |
| 中灰128，RGBA8 texture | 128 | 188 |
| 中灰128，SRGB texture | 55 | 128 |

黑白兩 texel 端點在 sRGB 與線性相同，測 midpoint 表面上看不出 input texture flag 錯誤，只有中灰揭露「未解碼顏色」或「把數值當顏色」的 bug。對 SRGB framebuffer、半透明中灰，shader 先解碼後乘 alpha（byte128）再 ONE blend 得93；encoded premultiply 後再解碼（byte64）得64；獨立預算 linear multiply 再 encode byte92 的正確預乘來源，ONE blend 得92。93 vs 92 的一碼差是此8-bit資料的量化／實作，未以精準相等作規範 oracle。

Canvas2D 此環境預設上下文半透明白疊黑實測128，不能把 WebGL2 sRGB FBO 的 blend 結果外推瀏覽器所有呈現 API。CSS 用實際擷取101×40 screenshot，四條黑白漸層 midpoint x50：
- 預設 legacy black→white：128
- explicit in srgb：128
- explicit in srgb-linear：188
- explicit in oklab：99

CSS.supports 四者皆通過，實際 pixel results 驗證 interpolation space 差異；截圖不代表外部顯示設備物理測量。二者亦不可混同：CSS gradient 插值指定色彩空間，不必然改變後續 overlay alpha composition。可用漸層顏色設計原型的真畫面左右並排測，不靠色盤名稱判斷；blend contract 變更前用 screenshot 差異、透明細節、低亮度與高亮度、不同背景、低端設備及色彩 profile 實驗，維持既有產品藝術方向。不要要求所有美術重製，不把隔離數值當效能或人眼最優證明。

## 來源

- [W3C CSS Color 4 CR Draft 2026-12-04](https://www.w3.org/TR/2026/CRD-css-color-4-20261204/) 色彩空間、transfer、色彩插值及 alpha；W3C 文件授權依頁尾。
- [Khronos WebGL 2.0](https://registry.khronos.org/webgl/specs/latest/2.0/) 及 [固定2.0.0](https://registry.khronos.org/webgl/specs/2.0.0/)：framebuffer、紋理格式、readPixels、pixel upload 等；[OpenGL ES 3.2 spec](https://registry.khronos.org/OpenGL/specs/es/3.2/es_spec_3.2.pdf) §15.2 blending and conversion、framebuffer attachment color encoding；本實驗 WebGL2 OpenGL ES3.0 路徑，ES3.2 文件作概念交叉參照，實際行為以測試為準。規範著作權依原頁。
- W3C [Compositing and Blending Level 1 2024](https://www.w3.org/TR/2024/CRD-compositing-1-20240321/) source-over、預乘。未安裝或執行第三方專案。
