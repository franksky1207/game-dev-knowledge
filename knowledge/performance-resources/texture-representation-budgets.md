# 圖像、紋理與記憶體：分辨傳輸格式、解碼和 GPU 原生格式

> 證據：Khronos KTX v2、glTF KHR_texture_basisu 及 WebGL extension 規格、three.js r173 固定原始碼；本庫原創四類合成圖像的 Pillow 編解碼實驗。未執行 three.js 或 KTX/Basis 轉碼器、未取得真實手機 GPU 或正式產品的容量、效果與耗電驗證。

## 一、同一張圖可能存在多份不同表示

下載的檔案 bytes、解碼像素、轉換／轉碼時的工作記憶體、CPU 持有的 buffer／bitmap、GPU texture、mipmap 與 render target 是不同預算。PNG、WebP、AVIF 是圖像傳輸／儲存方案，畫在 Canvas2D 或傳到一般 RGBA8 texture 後，可能都是 W×H×4 bytes 的未壓縮像素。低網路傳輸量不能直接推論低 GPU 記憶體；CSS 縮成 80px 也不表示原圖資源已縮為 80×80。實際瀏覽器可能採不同內部表示、延遲解碼、重用或回收，容量公式只方便設計估算。

### GPU block compression 的另一條路

KTX2 是可承載原生 GPU 取樣格式、mipmap、cubemap、超壓縮資料等的容器，不是一個保證使用固定算法或壓縮比的圖檔格式。KTX2 + Basis 的 ETC1S/BasisLZ 或 UASTC/選擇性 Zstd 可當跨裝置傳輸表示，執行時轉碼為裝置支援的 GPU block format（如 BC、ASTC、ETC）。這與對 PNG/WebP 解碼到 RGBA 再 GPU upload 根本不同。但：

- GPU 格式支援須按實際 renderer/adapter/extension 探測，非只依裝置型號或瀏覽器名稱；同樣的 KTX2 在不同裝置可能使用不同格式或回退至未壓縮。
- 傳輸壓縮與最終 GPU 格式是兩項選擇；ETC1S 和 UASTC 都可能輸出不同 block format，檔案容量不可代入 GPU 預算。
- 含 alpha、線條細節、normal map／資料紋理、HDR、縮放濾波等品質約束不同；glTF 規格對非色彩 UASTC 資料在缺乏高品質 GPU 格式時建議容許未壓縮回退以避免瑕疵。
- 不保證轉碼更快、圖像更好或下載更小；新增 WASM、worker、首張解碼、相容性備援、作者工具與觀察成本都要計入；一般 HTML img 或 Canvas2D 不能無條件用 GPU 壓縮紋理直接替代。
- 紋理原生格式的 mipmap 可以先製作並依格式載入；KTX2 容器設計可支援漸進式 mipmap，但需要實際 loader/HTTP range 策略，使用該副檔名不代表已經串流。

### 理論 payload 算法

對 W×H 的固定大小 block format：ceil(W/Bw)×ceil(H/Bh)×每 block bytes；mip 每層各自計算，直到1×1。RGBA8 可視為1×1、4 bytes；BC1為4×4、8 bytes；BC3/BC7/ASTC 4×4為4×4、16 bytes；ASTC 6×6為6×6、16 bytes。要加每個 layer/face、render target、MSAA、深度、傳輸 buffer 等，不把理論 payload 冒稱實際 VRAM。

| 2048×2048 | base | 全 mip chain |
|---|---:|---:|
| RGBA8 | 16 MiB | 約21.33 MiB |
| BC1 | 2 MiB | 約2.67 MiB |
| BC3/BC7/ASTC4×4 | 4 MiB | 約5.33 MiB |
| ASTC6×6 | 約1.785 MiB | 約2.382 MiB |

常聽的 mipmap +1/3 是平方、近似幾何級數；實際 block format 要把各層下限及邊緣 block 算進去，特別是小圖和不整除尺寸。這些格式數字不是品質等價比較。

## 二、成熟實作：three.js r173 的轉碼與釋放

所查 r173 的 KTX2Loader.detectSupport/detectSupportAsync 根據 WebGL extension 或 WebGPU feature 建立 workerConfig；getTranscoderFormat 依 Basis 格式、裝置支援、alpha、尺寸限制（如 PVRTC power-of-two）選擇可用格式，最後有 RGBA32 / HDR half-float 回退。_createTexture 對需轉碼的資源把 ArrayBuffer 以 transferable 傳入 worker pool，非 Basis 路徑可走直接原生格式／RAW；worker 完成後建立 CompressedTexture 或其他 texture 類型，採輸入 mip chain、色彩空間與 premultiplication metadata，WebGLTextures 走相應 compressedTexImage2D / compressedTexSubImage2D upload。KTX2Loader 本身有 cache、獨立 WASM/JS wrapper 加載及 worker 上限；多 loader 同時存在會增加工作成本，dispose 終止 worker 並撤銷生成 URL，不等於每張 texture 都自動釋放。

重要細節：FORMAT_OPTIONS 中 ETC1S 排序有保留歷史相容性取捨，註解指出 Linux/Firefox/AMD RadeonSI 效能風險、暫以 UASTC priority 排序（[three.js PR #29730](https://github.com/mrdoob/three.js/pull/29730)）。此為源碼註解及歷史 issue 路徑的觀察，未獨立重現該平台；提醒裝置探測不是相容性測試的替代，理論最佳格式實在可能有驅動問題。

## 三、編碼不能只選一個 Q 值：合成圖像實驗

參見 [texture-budgets 實驗](../../experiments/texture-budgets/README.md)。固定種子及 512×512 四類自創圖像（平面 UI、單像素彩色圖表線條、帶紋理雜訊背景、半透明彩色排布），同一無損原始圖編碼為 PNG、WebP lossless、WebP Q85/95 method6、AVIF Q85/95 speed6 4:4:4。原始 Pillow RGBA、合成暗／淺背景 RGB PSNR/MAE、最大單通道誤差與 alpha 誤差、輸出 bytes，以及相同尺寸理論 payload；不是主觀分數或真機測試，不把不同 codec 的 Q 數視為同等品質。

代表結果（暗背景合成，bytes；∞表示零像素誤差）：

| 合成類型 | PNG | WebP lossless | WebP Q95 | AVIF Q95 |
|---|---:|---:|---:|---:|
| 平面 UI | 3,564／∞ | 448／∞ | 9,060／29.98dB | 1,515／51.41dB |
| 一像素圖表線 | 13,717／∞ | 6,708／∞ | 54,492／26.26dB | 12,126／49.77dB |
| 紋理背景 | 531,432／∞ | 288,678／∞ | 120,864／44.34dB | 146,338／47.62dB |
| 半透明圖像 | 18,171／∞ | 12,244／∞ | 15,978／51.32dB | 21,665／53.92dB |

[可見裁切比較圖](../../experiments/texture-budgets/texture-budgets.preview.png) 顯示，這批一像素彩色圖表線條在 WebP Q85、Q95 有明顯退色與鄰近色混合，Q95 也沒有解決來源本身的色度濾波限制；本例 WebP lossless 不但精準，還遠小於 lossy。紋理背景則能以 WebP Q95 將 PNG 的約531k B 降為121k B 且暗背景 PSNR44.34dB，是否接受仍看實際畫面。AVIF Q85/95 (4:4:4) 在此組線條較好，不應脫離編碼參數直接宣稱所有 AVIF 都勝 WebP；半透明 alpha 最大誤差在 AVIF Q85 到13、Q95到5，WebP Q85/95本例 alpha精確但 RGB有誤差。含 alpha 時只用 RGB PSNR 可能錯失 halo、可見邊界與透明色差，須測不同實際背景；光看檔案容量亦不足。六種同尺寸輸出的理論 RGBA8 base 全為1,048,576 bytes。

這導出**依資產用途建立少量品質配置，而不是全庫一種 Q**：文字與一像素科學圖表、透明 icon、像素風及幾何邊緣可優先比較無損／向量／高色度品質；複雜背景比較取捨良好之有損圖；角色圖對 alpha 和縮放邊緣做實際合成；GPU格式另以裝置支援及 render output 單獨驗證。優先保留一次初始無損來源，避免反覆由有損圖另轉多次，大小寫入 cache manifest，對 texture variant 與 CDN cache 用實際內容版本識別。

限制：合成圖案非真正原畫；Pillow不同 codec 的 Q、速度與採樣是本次固定參數，非品質等價、未逐個 encoder 做最優搜尋；只量輸出與解碼像素、不量碼率以外的解碼時間/渲染像素、GPU、耗電或真機。PSNR 不是美感、可讀性或真人接受程度的判定。

## 四、導入前的獨立驗收

- 真實用途與渲染尺寸（包括 1×、手機常用縮放、不同 DPI、最小文字／邊線／α、深淺背景、Mip）。
- 同圖源各方案的實際 bytes、下載→解碼／轉碼→首次 upload→首次正確顯示各階段時間、容器峰值與重訪命中率。限制並行以避免壓迫主線和尖峰。
- WebGL/WebGPU 支援探測與實際格式，回退是否正確、圖像瑕疵、GPU裝置 loss／復原、資源生命週期。低階實機需分別測量，不以桌面 Chrome 合成視口代表。
- 若內容會頻繁使用、讀取慢才有明顯導入收益，若系統簡單或多數是低解析 UI，保留成熟 WebP/PNG/SVG 或調整 mip/解碼尺寸可能更合理，避免未經測試的全庫轉碼。

## 來源與版本

2027-01-02 查閱，僅讀固定原始碼及官方規範，無第三方程式、素材或文字大段複製。規格為官方知識，授權以各原頁著作權條款為準；自主實驗由本庫撰寫。

- Khronos [KTX v2.0 規格](https://registry.khronos.org/KTX/specs/2.0/ktxspec.v2.html)、[glTF BasisU extension](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_texture_basisu/README.md)、[KTX Developer Guide](https://github.com/KhronosGroup/3D-Formats-Guidelines/blob/main/KTXDeveloperGuide.md)、[ASTC WebGL extension](https://registry.khronos.org/webgl/extensions/WEBGL_compressed_texture_astc/)、[Data Format v1.4.0](https://registry.khronos.org/DataFormat/specs/1.4/dataformat.1.4.inline.html)。
- three.js r173 固定 [ee97ad2f948a0feb9c2446247e8cb88741bb2305](https://github.com/mrdoob/three.js/tree/ee97ad2f948a0feb9c2446247e8cb88741bb2305)、[MIT license](https://github.com/mrdoob/three.js/blob/ee97ad2f948a0feb9c2446247e8cb88741bb2305/LICENSE)，深入實讀 [KTX2Loader.js](https://github.com/mrdoob/three.js/blob/ee97ad2f948a0feb9c2446247e8cb88741bb2305/examples/jsm/loaders/KTX2Loader.js)、[WorkerPool.js](https://github.com/mrdoob/three.js/blob/ee97ad2f948a0feb9c2446247e8cb88741bb2305/examples/jsm/utils/WorkerPool.js)、[WebGLTextures.js](https://github.com/mrdoob/three.js/blob/ee97ad2f948a0feb9c2446247e8cb88741bb2305/src/renderers/webgl/WebGLTextures.js)；[KTX2Loader 官方文檔](https://threejs.org/docs/pages/KTX2Loader.html)，須留意版本不同。
- Google WebP [Compression techniques](https://developers.google.com/speed/webp/docs/compression)、[cwebp參數](https://developers.google.com/speed/webp/docs/cwebp)、[FAQ](https://developers.google.com/speed/webp/faq)，透明區不可見 RGB 值、lossless/lossy、色彩轉換、壓縮量與品質比較。

### 編碼轉換前先釐清「方向」：像素資料與 metadata 不一定同一個畫面

圖片、掃描稿、透明圖、地圖及紋理常需裁切、旋轉、縮圖或轉碼，原始排列與EXIF方向不同時，同一檔案可能被工具和瀏覽器不同解讀。[Pillow ImageOps.exif_transpose](https://pillow.readthedocs.io/en/stable/reference/ImageOps.html) 實際重排像素且移除已套用的方向資料；[Sharp autoOrient及操作順序](https://sharp.pixelplumbing.com/api-operation/) 也將方向轉換與後續裁切、翻轉、縮放分開，[output options](https://sharp.pixelplumbing.com/api-output/) 指出預設移除 metadata 包含方向。若只刪 metadata、未先正規化，或重排像素後仍保留原方向，可能導致方向錯誤或雙重轉向。先確認目前工具是否已套用，避免再次旋轉。

[CSS Images 3 §2.1.2](https://www.w3.org/TR/css-images-3/#image-metadata) 討論影響布局的metadata要在像素前，較晚出現者可能被忽略以免漸進解碼布局變動；[Google WebP容器規格](https://developers.google.com/speed/webp/docs/riff_container) 容許EXIF在像素資料後及改變metadata相對位置。格式允許保存的metadata並非保證每個consumer都按同方式呈現。WHATWG [ImageBitmap](https://html.spec.whatwg.org/multipage/imagebitmap-and-animations.html) 的方向選項也需對照實際瀏覽器。

[原創記憶體方向探查](../../experiments/image-orientation-contract/README.md)、[機讀結果](../../experiments/image-orientation-contract/results.json)：Pillow13.0.0與真Chromium151.0.7922.34，32×24四象限診斷數值格，JPEG／lossless WebP各8種合法EXIF方向。原始JPEG img加Canvas取樣8/8符合Pillow方向；原始WebP只1/8，其他7種未按EXIF轉向。確認WebP確有EXIF chunk及方向值，即使將EXIF合法提前至像素前，該瀏覽器仍只1/8一致。因此**不能單憑metadata順序推斷根因**。先以Pillow轉成預期排列並移除方向tag，再輸出lossless WebP，兩種來源共16/16的尺寸與角落色彩一致。JPEG方向6實際 ImageBitmap 的from-image與legacy none皆採EXIF轉向、flipY是先轉向再垂直翻；本版不是可由none可靠取得原始排列。此為小型類別取樣，非逐像素畫質比較或所有瀏覽器宣稱。

對資產製作流程，若需要唯一正規方向，從明確來源與解碼器定義出發，以預期顯示排列進行一次正規化並明示輸出方向、尺寸與內容hash；裁切框、焦點、人物腳點及碰撞等若依原始座標，須轉換到同一方向座標系並驗證，不為了圖片好看更改實際世界規則。保留可追溯原始資料、不無理由轉碼整庫；對ICC、授權、色彩及隱私欄位另有採用／移除政策，不用刪除方向時順便破壞色彩管理。參見[色彩合成](../rendering-vfx/color-space-compositing.md)。2027-01-03官方讀取及真瀏覽器定點實證；未執行Sharp、真機、Safari、專案資產、ICC或動畫WebP。

同一實驗補充了色彩 metadata 的相反責任：不是所有metadata都能刪除。[Sharp keepIccProfile／withIccProfile](https://sharp.pixelplumbing.com/api-output/#withiccprofile) 及 [Pillow ImageCms](https://pillow.readthedocs.io/en/stable/reference/ImageCms.html) 區分保留／賦予profile與真正跨色域轉換。以本機既有Compatible with Adobe RGB (1998) profile（不再散布其檔案，見[重現與SHA](../../experiments/image-orientation-contract/README.md)）對六個原創色塊比較，Pillow LittleCMS2.19相對色度轉至sRGB。原始lossless PNG／WebP 若保留ICC，Chrome sRGB canvas 與Pillow轉換每通道最大差1；直接刪ICC而不轉色，六個色塊與正確sRGB轉換最大差80，例如原值(80,180,100)會被當sRGB直接呈現，而帶profile讀回(0,181,94)。已真正轉sRGB的兩格式，不論附sRGB ICC或不附，本次都與Pillow轉換0差異。詳[ICC數值](../../experiments/image-orientation-contract/icc-results.json)。選擇不同rendering intent、HDR／P3目的地、列印、透明與色域限制須另依目標用途決定，不能由此樣本將所有原稿強制壓成sRGB；標記來源和顏色空間是真實外觀契約的一部分。兩批數值實驗均不輸出任何圖檔。
