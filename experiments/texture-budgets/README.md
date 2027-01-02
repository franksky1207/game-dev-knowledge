# 編碼與紋理預算隔離實驗

[正式知識](../../knowledge/performance-resources/texture-representation-budgets.md)｜[本庫自創程式](texture-budgets.py)｜[結果 JSON](texture-budgets.results.json)｜[固定裁切畫面](texture-budgets.preview.png)

2027-01-02，Python 預裝 Pillow 13.0.0、NumPy 2.3.5、libwebp 1.6.0、libavif 1.4.2、zlib 1.3.1；未下載／安裝新依賴或執行第三方程式。所有圖像由程式以種子 1729 自行生成，不含正式產品、網路原畫或外部模型。執行：

```sh
python texture-budgets.py /tmp/texture-results.json /tmp/texture-preview.png
cmp texture-budgets.results.json /tmp/texture-results.json
cmp texture-budgets.preview.png /tmp/texture-preview.png
```

其他 codec 版本與平台輸出可能改變；保存完整參數及版本、數據並重新比較，不要求跨版本 bytes 完全相同。六種編碼 × 四種合成圖像（512×512），用同一無損圖源比較 bytes、alpha、暗／淺背景中的 composited MAE、PSNR、最大單通道誤差；preview 為固定104×80裁切放大2倍展示彩色細線，未代表全圖。JSON中另有區塊對齊後的理論紋理容量，非真正 GPU 記憶體測量，沒有執行 KTX2/Basis、ASTC或BC編碼、硬體解碼及效能基準。WebP與AVIF的Q數值不是等品質。原始碼依賴僅為既有 Python 庫，不需把合成圖像或外部 codec 行為當正式美術驗收。
