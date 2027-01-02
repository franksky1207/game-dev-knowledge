# 弧長取樣與查表誤差

現成本機 Python3.12、SciPy1.17.0、NumPy2.3.5、Matplotlib3.10.8，`python check.py` 輸出 `results.json` 與 `comparison.png`。五組原創控制點：一般曲線、直線t³、共線往返、近退化閉合、零長。真 quad norm(derivative)＋brentq反解數值參考、獨立 de Casteljau 二分弦/控制多邊形界、直線/往返解析長度核對。比較每條20個相等距離間隔下均勻t與16/64/200均勻t累積弦長表反插，計總長及各段真弧長偏差。零長先判固定控制點，無相對偏差。圖中共線點略作顯示偏移方便辨識。

嚴格幾何不等式的普通浮點實作僅為數值核對，非保證嚴格捨入的計算證書。沒有執行three.js、瀏覽器、真機動態畫面或正式遊戲路徑。未量實際幀率或主觀品質。

來源：[Gravesen1997](https://doi.org/10.1016/0925-7721(95)00054-2)、[SVG2 CR 2026-10-06](https://www.w3.org/TR/2026/CR-SVG2-20261006/single-page.html)、[three.js 0.188.0固定MIT原碼](https://github.com/mrdoob/three.js/blob/7ef6be65ee29a6abf82e21016c558d14357f61ec/src/extras/core/Curve.js)。
