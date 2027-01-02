# 透明素材、圖集取樣與邊界品質

> 2027-01-03 規範與正式文件確認、獨立 WebGL 1 真瀏覽器像素讀回。不是特定產品的美術驗收、真人辨識或真機 GPU 效能結論。

## 先區分兩種看似相同的瑕疵

- 透明輪廓出現黑邊／彩邊：多為透明像素 RGB、縮放取樣與混合模式不一致。不是一律重製立繪或調亮素材。
- 圖集格線出現隔壁色彩、動畫邊緣閃爍：鄰接 UV、bilinear filter 或較粗 mip 層取樣跨格。全圖 clamp-to-edge 只約束整張圖的邊界，不約束每個素材的矩形。

若素材透明、不同背景或縮放比例會暴露瑕疵，優先檢查實際執行期，而非只在像素編輯器的棋盤底圖檢查。

## Alpha 是一個管線契約

令直通色彩 C、透明度 a、預乘色彩 P=aC。source-over 對已有預乘背景 Pb 的輸出 Pout=Ps+(1-as)Pb，aout=as+(1-as)ab。對鄰接半透明像素做線性濾波時，正確的預乘訊號為 Σwi*ai*Ci，透明度為 Σwi*ai；先平均直通色彩再乘平均 alpha 不等價（兩個平均值之乘積）。例：實紅與透明黑各半，正確紅色貢獻 .5，先平均直通色再乘得到 .25。透明純黑不是必然錯，錯的是未匹配處理方式。

預乘資料應使用對應的 source ONE、destination ONE_MINUS_SRC_ALPHA 混合；straight data 在濾波後採 SRC_ALPHA 與 ONE_MINUS_SRC_ALPHA 混合時，要理解其邊界條件。如有獨立 alpha 合成，需分別配置 alpha blend factors；不能直接把顏色因子當所有 RGBA 通道的通用答案。GPU 運算與 CSS 的合成仍需明確色彩空間；本實驗固定未做 sRGB 線性化的 UNORM 顏色；非判定人眼亮度或色差的依據；[線性光與顯示編碼實證](color-space-compositing.md)另驗證 sRGB FBO、特定 texture upload、透明中灰及 CSS 漸層。

WebGL 區分 context premultipliedAlpha（canvas 到頁面合成）及 UNPACK_PREMULTIPLY_ALPHA_WEBGL（特定 DOM 資料上傳）。ImageBitmap 的 unpack 選項須由建立時指定；typed uint8 資料需自行提供符合契約的值。不可把 context alpha 或單一 shader 旗標當整條管線保證。已預乘資料再次乘 alpha 會暗邊，未預乘資料以 ONE 因子混合則可能太亮、越界截斷。Godot 4.5 的 AtlasTexture filter_clip、以及 image importer Fix Alpha Border／Premult Alpha 代表不同層的處理，不是同一個修正開關。邊緣色彩延伸可改善簡單純色輪廓，但不能通用修正混色半透明、所有縮圖、所有濾波器及錯誤 blend。原素材應保留；繪製衍生圖可依資源契約轉換，避免反覆有損重編。

## 圖集的範圍、降採樣及成本

同一張圖集可降低 texture bind / batch 開銷，但 UV 要配合尺寸與取樣 footprint；在材質旁重複邊緣 texel（extrusion）或獨立圖集區域 guard，可減少簡單 level 0 bilinear 跨界。半 texel 內縮的結果可能丟棄原本應可被取樣的邊緣，在縮放、旋轉與 mipmapping 時也不一定足夠。較粗 mip 的一個 texel 由更多原始像素組成，整張 atlas 自動 mipmap 會污染相鄰區域，單格的一圈隔離不是完整 mip 隔離。若要保證所有 LOD，需以各格獨立降採樣、各 LOD 的 padding／區域分配、限制可用 LOD 或 texture array／獨立紋理取捨。Texture arrays 的每層通常需相同尺寸格式；更多 draw/state 或 VRAM 也有成本。透明留白與 extruded 色彩須區分，不能任意把「透明空隙」一律改成不透明 padding 讓輪廓被放大；只擴張圖集取樣合法區域，不改實際 sprite 矩形／hitbox。

## 實驗：真 WebGL 像素讀回

[程式](../../experiments/alpha-atlas/probe.cjs)、[數據](../../experiments/alpha-atlas/results.json)、[重現](../../experiments/alpha-atlas/README.md)。Chromium software WebGL 1、1×1 framebuffer、固定 UV、2×1 或 4×1 人工紋理、linear filtering、8-bit 通道、黑或白底，沒有外部美術與動畫。取樣中心的理論應為半覆蓋紅色。

| 資料／混合 | 白底 RGB | 黑底 RGB |
|---|---|---|
| straight 紅+透明黑 / SRC_ALPHA | 191,128,128 | 64,0,0 |
| straight 紅+透明紅 / SRC_ALPHA | 255,128,128 | 128,0,0 |
| premult 紅+透明黑 / ONE | 255,128,128 | 128,0,0 |
| premult 再乘 alpha | 191,128,128 | 64,0,0 |
| straight 當 premult | 255,128,128 | 255,0,0 |

第二個 atlas 檢查相鄰紅、藍不透明像素，邊界 UV .5 得 (128,0,128)，紅 texel 中心 .25 得 (255,0,0)；4 texel 重覆色紅紅藍藍的區域內 guard .25 也得到純紅。WebGL 2 額外以 16×16 左紅右藍圖生成 mipmap，textureLod 明確指定 level，不測導數／自動 LOD：

| UV.x | LOD0 藍通道 | LOD1 | LOD2 | LOD3 | LOD4 |
|---:|---:|---:|---:|---:|---:|
| .25 | 0 | 0 | 0 | 0 | 128 |
| .375 | 0 | 0 | 0 | 64 | 128 |
| .46 | 0 | 46 | 87 | 107 | 128 |

即使 level 0 UV 在自身紅區完全合法，距離邊界越近、LOD 越粗，藍通道越顯著。最粗層全圖平均，即中心也無法避免。將同樣紅藍資料改置於二個 8×16 的 WebGL2 texture-array layer，生成 mip 同樣指定 LOD0–4，以相對紅區座標 .5、.75、.92 取第0層，15 個輸出均為紅(255,0,0)，沒有藍通道污染。這是適用於尺寸相同素材的獨立層方案實證，未證明實際記憶體或效能一定優於 atlas；同樣尺寸下因每層 mip 的最低 1×1 存在，理論 texel 總數會略異，實際 GPU allocation 依硬體與格式。這是實際像素因果反例，不是自動 mip 選擇、真正動畫、實際材質壓縮或不同 GPU 結果。尤其白底截斷可能遮掩未預乘誤用（黑底才顯著），因此驗收至少要用亮、暗、彩色背景，縮小／放大、動畫切格、次像素位移與多種 DPR 檢查。真正 mip/壓縮素材、實際 GPU、真機長時間成本另驗。效能與格式選擇參照[紋理表示與資源預算](../performance-resources/texture-representation-budgets.md)；可在素材建置驗收附四尺寸及雙底縮覽和邊界代表圖，不用單一 PNG/PSNR 指標認定真實呈現。

## 來源（規範／官方文件，未安裝外部套件）

- W3C [Compositing and Blending Level 1, CR Draft 2024-03-21](https://www.w3.org/TR/2024/CRD-compositing-1-20240321/) source-over 及預乘，W3C 文件授權見頁尾。
- Khronos [WebGL 1.0 規範入口](https://registry.khronos.org/webgl/specs/latest/1.0/) Pixel Storage、ImageBitmap 上傳、Drawing Buffer；官方規範著作權見頁尾，另有固定 [1.0.2](https://registry.khronos.org/webgl/specs/1.0.2/) 版本可追溯。
- Godot [AtlasTexture 4.5](https://docs.godotengine.org/en/4.5/classes/class_atlastexture.html)、[影像匯入官方原文](https://github.com/godotengine/godot-docs/blob/master/tutorials/assets_pipeline/importing_images.rst)；文件 CC-BY-3.0，master 會變動，未聲稱執行其引擎原碼。
- Khronos [Blending](https://wikis.khronos.org/opengl/Draw_Buffer_Blend)、[Sampler Object](https://wikis.khronos.org/opengl/Sampler_Object) OpenGL wiki（文件持續維護，授權見站點頁尾）。NVIDIA [GPU Gems 2 Ch.37 Octree Textures](https://developer.nvidia.com/gpugems/gpugems2/part-v-image-oriented-computing/chapter-37-octree-textures-gpu) 較粗 mip 需要較大邊緣樣本的歷史技術討論；其完整方法針對多邊形 UV / octree，不等同本實驗。
