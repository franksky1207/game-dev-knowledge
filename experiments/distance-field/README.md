# 可縮放形狀的距離場與覆蓋率比較

原創 Python 數值／縮覽實驗；環境 Python、NumPy 2.3.5、Pillow 13.0.0（既有，不額外安裝）。`python probe.py` 更新 [results.json](results.json) 和 [preview.png](preview.png)。樣本 coverage 32×32 子格參考，固定 .23px 位移；不是連續真面積或人眼驗收。SDF 是帶號解析距離採樣後 8-bit 量化及雙線性重建；無 MSDF、GPU 實際渲染、效能或外部圖像。分析、條件、限制與來源參見[正式知識](../../knowledge/rendering-vfx/distance-field-shapes.md)。
