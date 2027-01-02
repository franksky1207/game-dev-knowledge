# 局部球面環景的跨視口構圖合成實驗

[正式知識](../../knowledge/rendering-vfx/panorama-framing.md)｜[原創 Python 程式](panorama-framing.py)｜[結果 JSON](panorama-framing.results.json)｜[構圖縮覽](panorama-framing.preview.png)

2027-01-02，既有 Python、NumPy 2.3.5、Pillow 13.0.0，無新依賴與外部圖片。所有圖為自行建立的球面角度網格，非真實室內、建築、遊戲場景或 Pannellum/Marzipano screenshot。六視口、三個鏡頭姿勢、三種 FOV 軸策略，逐視口像素中心方向計算是否落在合法局部球面，六個固定方向 landmark 以逆方向投影計算可見及 screen point，另算視線中央橫／縱軸邊緣放大近似（不是完整 distortion 面積指標）。

重現：

```sh
python panorama-framing.py /tmp/pano-check.json /tmp/pano-check.png
cmp panorama-framing.results.json /tmp/pano-check.json
cmp panorama-framing.preview.png /tmp/pano-check.png
```

實際量測數字只對指定合成方向範圍（yaw±90°, pitch−30~60°）、FOV與姿勢成立。縮覽採同一角度模型及近似視口長寬比、較低像素尺寸（原 JSON 為全視口取樣），紫色顯示超出來源範圍、金色標示可見方向。未測人類舒適／美感、實機 GPU、真實 equirect 取樣畫質，不能用縮覽冒稱瀏覽器或正式環景實測。
