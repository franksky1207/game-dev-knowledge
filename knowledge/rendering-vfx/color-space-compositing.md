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

Canvas2D 此環境預設上下文半透明白疊黑實測128，不能把 WebGL2 sRGB FBO 的 blend 結果外推瀏覽器所有呈現 API。另一項真實 roundtrip 將同樣 RGB(123,37,209) 且 alpha byte 分別 0、1、5、128、255 的五像素以 putImageData 寫入再 getImageData 讀回：RGB 分別 (0,0,0)、(0,0,255)、(102,51,204)、(124,38,209)、(123,37,209)，alpha 仍相同。這符合 WHATWG Canvas2D 預乘及有限精度轉換可能有損的契約。不可用 display canvas 做需要保留透明像素 RGB 的素材邊緣提煉，或當作 packed data texture 的無損傳輸。若確實需要保留四通道數值，要直接保留／解碼原始資料 buffer，驗證上傳和 readback 的完整通道數據；展示 Canvas 可以另行衍生，不回寫數值權威。

再驗證三種 upload 來源（RGBA8，單一像素 123,37,209,5，無 blending、無顏色轉換、直接 shader sample）：

| 來源 | UNPACK_PREMULTIPLY false 的 RGBA | true 的 RGBA |
|---|---|---|
| typed bytes texImage2D | 123,37,209,5 | 2,0,4,5 |
| ImageData | 123,37,209,5 | 2,1,4,5 |
| ImageBitmap 建立 none | 123,37,209,5 | 123,37,209,5 |
| ImageBitmap 建立 premultiply | 2,1,4,5 | 2,1,4,5 |

八路皆實際 WebGL 無錯誤；typed 2D 也受 flag 影響，與 ImageData 量化差一碼。ImageBitmap 則如規範將自身建立時的選項作為權威，後續 WebGL flag 在此路徑不改變值；所以同一 texture metadata 不足以保證不同 asset loader/upload API 的數值一致。WebGL2 規範對 PBO upload 與 3D/array typed-data upload 的 true flag 另有 INVALID_OPERATION 限制；本輪再實際驗證 2D PBO offset upload 與 texImage3D typed array→2D texture array upload：true 均得到 GL_INVALID_OPERATION(1282)，false 均零錯誤。此為明確預期的錯誤反例，測試讀取並記錄後恢復旗標，非未處理執行錯誤。實作需對已預乘資料避免再次相乘、避免 state leak，在切回其他來源時重設必要旗標。CSS 用實際擷取101×40 screenshot，四條黑白漸層 midpoint x50：
- 預設 legacy black→white：128
- explicit in srgb：128
- explicit in srgb-linear：188
- explicit in oklab：99

結合 mip 與透明色彩的實際失敗案例：兩相鄰 texel 分別 RGBA (128,64,0,128) 及 (0,128,255,64)。以 SRGB8_ALPHA8 upload、generateMipmap 後採明確 LOD1，再 ONE blend 至 sRGB FBO 黑底。正確參考先解碼線性色、各乘相應 alpha，再平均兩個貢獻後編碼；它給 RGB(66,56,99)。實際直接對 straight 資料產生 mip 後 shader 乘 alpha 得 (57,63,120)，顏色偏藍；預先乘在 encoded bytes 再交 sRGB shader 得 (44,32,44)，顯著變暗；先線性預乘、再編碼進 texture 得 (66,57,99)，與參考只差1碼。這是真合成與 mip 交互反例，證明修正 alpha blend factor 而不修正預乘時點或 transfer 仍會偏色。仍需圖集隔離以避免不同 cell 的來源被混入，不能以此修復跨格。

CSS.supports 四者皆通過，實際 pixel results 驗證 interpolation space 差異；截圖不代表外部顯示設備物理測量。二者亦不可混同：CSS gradient 插值指定色彩空間，不必然改變後續 overlay alpha composition。可用漸層顏色設計原型的真畫面左右並排測，不靠色盤名稱判斷；blend contract 變更前用 screenshot 差異、透明細節、低亮度與高亮度、不同背景、低端設備及色彩 profile 實驗，維持既有產品藝術方向。不要要求所有美術重製，不把隔離數值當效能或人眼最優證明。

## 來源

- [W3C CSS Color 4 CR Draft 2026-12-04](https://www.w3.org/TR/2026/CRD-css-color-4-20261204/) 色彩空間、transfer、色彩插值及 alpha；W3C 文件授權依頁尾。
- [Khronos WebGL 2.0](https://registry.khronos.org/webgl/specs/latest/2.0/) 及 [固定2.0.0](https://registry.khronos.org/webgl/specs/2.0.0/)：framebuffer、紋理格式、readPixels、pixel upload 等；[OpenGL ES 3.2 spec](https://registry.khronos.org/OpenGL/specs/es/3.2/es_spec_3.2.pdf) §15.2 blending and conversion、framebuffer attachment color encoding；本實驗 WebGL2 OpenGL ES3.0 路徑，ES3.2 文件作概念交叉參照，實際行為以測試為準。規範著作權依原頁。
- WHATWG [HTML Canvas](https://html.spec.whatwg.org/multipage/canvas.html)（living standard，2027-01-03查閱），pixel manipulation／premultiplied alpha；文件授權依站點。
- W3C [Compositing and Blending Level 1 2024](https://www.w3.org/TR/2024/CRD-compositing-1-20240321/) source-over、預乘。未安裝或執行第三方專案。
