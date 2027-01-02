# 數學公式圖像與一般 OCR 實測

依賴現成 Python3.12、Matplotlib3.10.8、Pillow、SymPy1.14.0、命令列 Tesseract5.5.0（eng）；無新套件或模型下載。執行 `python check.py` 產出終端 JSON（本庫保存為 `results.json`）及 `comparison.png`。圖為自作14式，使用 MathText 渲染；Tesseract 分別以單行 PSM7與單文字區塊 PSM6實際辨識，沒有數學專業模型。比較圖和json保存原文、實際輸出及影像比例。

獨立手建 SymPy 表達式取得 x=3 的數值反例，未將 OCR 文字送 parser、未推斷其真實語意。下標及直接平面 x2 因作者語意未定義，在結果中填 null，不假造數值。刻意剝除結構的 `flatten` 不是 OCR，再比較四組會產生不同數學值的同一扁平文。重畫 x^{2} 與 x^2 像素相同的格式別名，以對照文字完全相同的限制。

來源： [MathWriting 官方資料與程式](https://github.com/google-research/google-research/tree/c44fd359ce786bf536bf25f1add33835474b1036/mathwriting)（資料/程式授權分見說明）、[CROHME2016](https://tc11.cvc.uab.es/datasets/ICFHR-CROHME-2016_1/task_1_1)、[ICML2017 image-to-markup](https://proceedings.mlr.press/v70/deng17a.html)。未下載資料集或專用模型。小樣本只暴露普通 OCR 與平面表示的特定限制，不涵蓋實際講義/手寫品質、整頁版序、專業數學辨識模型效能或公平性；不得以本實驗宣稱一般或專業模型的準確率。
