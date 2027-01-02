# 地理座標、投影資料與地圖比較契約

適用於地理資料、教育可視化、位置／路線分析、世界地圖及有真實地理資料的數位產品；虛構遊戲內的平面座標、全球球面模型及畫面像素是另外的責任，不應將真實地球CRS強行套用。地圖上看起來正確、數值在合理範圍，不保證座標位置、距離、面積或經度跨界的語意正確。

## 來源的座標與顯示／分析座標分離

1. 明確保存來源CRS、軸次序、單位、必要基準面／曆元、資料範圍及轉換方法版本。座標欄位名x/y並不足以解釋經度、緯度／北向、東向；重新指定CRS並不自動改變原座標值，與真正座標轉換不同。合理範圍校驗不是軸次序的證明，應用已知地標或獨立數學見證驗證轉換方向。位置資料亦具隱私敏感性，僅保留必要精度及存取權。
2. [GeoJSON RFC7946](https://www.rfc-editor.org/rfc/rfc7946)第3與4節採WGS84經緯度，位置前兩值為longitude、latitude；EPSG:4326權威軸定義則經常呈緯度、經度次序。[GDAL官方座標轉換教學](https://gdal.org/en/stable/tutorials/osr_api_tut.html)及[RFC73](https://gdal.org/en/stable/development/rfc/rfc73_proj6_wkt2_srsbarn.html)明確分開CRS軸與實際資料軸 mapping。輸入的欄位順序、函式API採用的順序、儲存格式順序都需查明；不要用硬交換兩欄的單一補丁套所有來源。
3. 地圖顯示投影可為畫面及互動便利選擇，例如[PROJ Web Mercator](https://proj.org/en/stable/operations/projections/webmerc.html)；面積分析宜依研究範圍使用適當等面積或測地方法，距離亦需區分投影平面長、沿球面／橢球面路徑及實際道路路線長。[PROJ Mercator說明](https://proj.org/en/stable/operations/projections/merc.html)指出面積失真，不能將圖面面積視為地表面積。沒有一個全球平面投影能無條件保真所有位置、距離、面積及角度。高緯度與跨很大區域常需其他投影或測地方法。
4. 經度為週期量，跨180°日期線的幾何需以來源契約判斷是否切割或重新表示；GeoJSON第3.1.9節建議切割跨界幾何，第5.2節允許跨界bbox的東端經度小於西端。不可無條件以min/max經度或所有線段平面直線處理。空間查詢、顯示裁切、路線長度、相交等都須在邊界測試，極區另有特殊條件。混合raster與vector時還要保存像素中心/角與地理仿射變換，[GDAL Raster Data Model](https://gdal.org/en/stable/user/raster_data_model.html)明定geotransform將像素/line對應至座標，原點可為左上像素角而非中心。

## 實際GDAL隔離實驗

[可重現合成測資](../../experiments/geospatial-coordinate-contract/README.md)，2027-01-03系統GDAL3.10.3及其Python/ogr2ogr，不安裝新依賴或讀真實地理/個資。實際EPSG4326權威軸mapping[1,2]、傳統GIS[2,1]；合成(經20°,緯50°)兩種順序數值皆合法，卻轉EPSG3857得到不同座標，平面相距約5,344,979m（非地表距離）。正確mapping與依權威軸將值輸入為50,20一致。

同樣經緯跨度1°的兩個矩形轉EPSG3857與6933等面積投影，0度附近面積比1.00684、60度附近4.11026；此為投影面積的比對，非任意地表測量精確保證。179°E到179°W同緯合成線，直接Web Mercator平面連接約39,852,378m；真ogr2ogr wrapdateline RFC7946輸出為兩線段，投影長合計約222,639m，179倍差異，非地球最短路計算。跨界bbox以經度環繞的原創簡例正確包含±179.5、排除0。第二次結果位元一致，未證實所有極區、拓樸、所有GIS API、地理測量或真實產品。

具體採用建議：資料權威保留來源座標和可復驗轉換；地圖結果應依任務選適當的顯示／分析空間，各自以單位、已知位置、尺度、跨界及讀回結果驗收。應用於教育圖解與遊戲地圖時仍須區分屏幕像素、模型空間及使用者閱讀語意，不因投影看似自然就偷偷改動數學條件或遊戲碰撞規則。參見[幾何構造](../mathematical-methods/robust-geometric-construction.md)、[數量語意](../mathematical-methods/quantity-semantics.md)、[標籤布局](adaptive-labels.md)及[比較基準](simultaneous-comparison.md)。
