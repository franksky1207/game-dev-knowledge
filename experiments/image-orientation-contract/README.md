# 圖檔方向 metadata 正規化隔離檢查

原創32×24四象限數值色塊只在記憶體建立，無正式美術、照片、第三方資料、實際圖檔輸出。以 Pillow 13.0.0 分別產生JPEG（Q100、4:4:4）及lossless WebP，每個格式含8個EXIF orientation 值。Pillow exif_transpose 的實際轉向、尺寸與四個角落色彩作參照，WebP 也核對 RIFF chunk；另將合法 metadata chunk 提前至像素資料前（Google WebP容器規格容許 metadata 改位置），以排除單純晚出現因素。標準化後以lossless WebP且不帶 orientation metadata 輸出至記憶體，檢查實際Chromium的img+Canvas2D讀值，特別測 orientation=6 的三種ImageBitmap選項。

重現：使用已安裝 Python Pillow 與 Node Playwright／Chromium，而非重新安裝或執行外部程式；通常執行 `node probe.cjs`，若不在標準module path 或需要指定Chromium執行檔，可設 PLAYWRIGHT_MODULE 和 CHROME_PATH（皆為環境變數）。

[results.json](results.json) 兩次輸出逐字一致。Chromium 151.0.7922.34、Pillow13.0.0：原始JPEG方向8/8與Pillow一致，原始WebP 1/8（orientation1）一致，其餘保留原始32×24色塊方向；EXIF移至像素前仍同結果；標準化WebP共16/16一致且無orientation tag。JPEG orientation6的ImageBitmap從圖像與none皆24×32並依EXIF方向，flipY在該環境先依EXIF再垂直翻；不能將legacy none當作可靠忽略metadata選項。WebP orientation6仍以原始32×24方向實際取樣，flipY不同。這不是其他Chrome版本、Safari或所有WebP圖片的相容性裁決；無實體裝置、ICC、動畫、外部素材或畫質測試。資料只為驗證尺寸與四角色彩的類別，不能宣稱完整逐像素或顏色保真。

## 色彩 profile 的補充反例

同一研究目錄的 icc-probe.cjs 使用已授權的本機RGB profile（由環境變數 ICC_SOURCE_PROFILE 提供），不附載 profile檔案，也不將其編碼後影像保存至磁碟。此次本機描述 Compatible with Adobe RGB (1998)，SHA-256=76f4ad83ad4726d33e2291a5b3e3bf4f30b2f723c65a583b74a9365e30e097c7；Pillow13.0.0 LittleCMS2.19，以相對色度 intent 轉至生成的sRGB profile。可在上述兩個通用環境變數之外設定 ICC_SOURCE_PROFILE 後執行 node icc-probe.cjs。若換profile，結果不保證相同；不需下載指定profile來使用本知識。使用無損PNG／WebP、六個原創色塊數值，分別比較原色值帶profile、僅去profile、ICC轉換後帶或不帶sRGB profile。讀取PNG與WebP都出現同樣取捨：原本profile標記版與Pillow轉換最大每通道差1；僅去profile差80。真正已轉sRGB版帶／不帶profile都與此Pillow值一致。參見[icc-results.json](icc-results.json)，兩次輸出逐字一致；本探查不測廣色域顯示器、色差感知、印刷、HDR、ICC安全性、最佳渲染intent或正式美術，無輸出實際美術檔案。
