# 小型動態距離場修復

原創Python標準庫，24×24合成網格，固定目標及seed，正整數邊權或封閉。比較全量Dijkstra與自製零啟發式局部Bellman一致性修復。每輪全部節點距離及四個路徑見證核對，共133輪。兩次JSON輸出一致。[程式](probe.py)、[結果](results.json)、[正式知識](../../knowledge/mathematical-methods/navigation-topology.md)。有效出佇列次數不是實際時間或產品效能；不當成完整 LPA*/D* Lite 或真地圖驗收。
