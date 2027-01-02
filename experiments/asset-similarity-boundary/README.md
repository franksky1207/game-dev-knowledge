# 素材近似候選與精確識別的界線

原創幾何圖形，用 Pillow 13.0.0、NumPy 2.3.5、SciPy 1.17.0，無外部圖檔、無生成模型或安裝。於此目錄執行 `python check.py > results.json`，同環境兩次逐位元一致。比較檔案SHA-256、尺寸及解碼RGBA序列SHA-256、自製64位平均亮度、水平差、截取低頻DCT後中位二值化三類候選距離。三種簡式**不保證**與 ImageHash 或 OpenCV 的位元結果相容。固定亮底及暗底分別合成後再做同樣比較。不以此評價圖像藝術、語意或品質。

[正式知識](../../knowledge/art-direction/procedural-visual-language.md)列出結果及不自動退役素材的準則。來源：[ImageHash 固定60556df，BSD二條款](https://github.com/JohannesBuchner/imagehash/blob/60556dfd72fb9cfc9bb4c48a22ec31e1f5bb6221/imagehash/__init__.py#L231-L343)、[OpenCV 4.8 img_hash](https://docs.opencv.org/4.8.0/d4/d93/group__img__hash.html)。只唯讀上游原碼，未執行上游、省略檔案中的素材。
