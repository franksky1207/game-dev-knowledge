# Canvas2D 全重畫／裁切／全圖快取／區塊快取比較

[正式知識](../../knowledge/rendering-vfx/retained-rendering.md)｜[原創合成畫面](chunk-cache.html)｜[自動操作程式](chunk-cache.cjs)｜[實際結果 JSON](chunk-cache.results.json)

2027-01-02，既有 Chromium headless shell 151.0.7922.34，Playwright 既有安裝，--disable-gpu、DPR 1。以桌機雲端模擬 640×360 及390×844視口；非實際手機、遊戲引擎或 GPU 效能量測。原創4800矩形（2048×2048底景）、80移動標記、HUD，共96 frame：

- 一路相機移動、相機跳轉＋每24 frame 改10個矩形顏色。
- 四方法：完整逐圖形 redraw、CPU 逐 bbox 可見裁切、全圖 raster cache、256×256 LRU24區塊 lazy cache（以固定索引知哪些矩形重畫，局部改色使對應區塊失效）。
- 每組案例先對七個 frame 的三種候選相對 full-redraw 逐RGBA比較，另頁進行每方法兩次96frame rAF實測，反轉方法次序，前12 frame 不列入穩態分位數。最終 84 個等圖比較全數一致，無 pageerror，測試 context/browser 已關閉。
- 效能記的是 Canvas JS 繪製命令送出時間（非 GPU 執行或真實像素 scanout）、rAF timestamp 間隔、第一次 frame submit；圖形繪製 JS 呼叫數（非GPU draw call count）、cache rebuild 次數及名目 RGBA8 cache payload（非實際 process/GPU 記憶體，未計底層 allocator、暫存或未回收資源）。原始結果種子／畫面相同，可重跑畫面一致性、呼叫計數及快取容量；牆鐘實測因環境負載會不同，不要求 byte-identical。

執行前確認已有合法的 Playwright、相容 Chromium/headless shell，並指定其執行檔，不自動下載／安裝：

```sh
CHROME_EXECUTABLE=/path/to/chrome-headless-shell node chunk-cache.cjs /tmp/chunk-cache-results.json
```

重要觀察（本次兩輪數據範圍，不是一般產品最佳策略）：

| 案例 | full-redraw p95 submit ms | viewport-cull | world-cache | tile-cache |
|---|---:|---:|---:|---:|
| 640×360 sweep | 2.3–2.4 | 0.4–0.6 | 0.2–0.5 | 3.6–3.7 |
| 640×360 jump+edits | 5.7–6.0 | 2.1 | 0.7–4.6 | 3.1–5.4 |
| 390×844 sweep | 3.6–3.8 | 0.5–4.5 | 0.4–0.7 | 1.6–3.7 |
| 390×844 jump+edits | 3.2–3.3 | 0.5 | 1.1 | 10.8–12.4 |

全圖 cache 穩態 submission 常低，但名目 16 MiB、第一次大圖提交本次最高177.1ms，局部編輯仍重畫全圖（640×360 jump 組其中一輪 submit max153.9ms、rAF max233.3ms）。區塊 cache 名目峰值6 MiB、繪製呼叫少，然而 390×844 jump+edits 需76次小 cache 生成，p95 submission 不降反升。簡單 culling 反而在該組低且穩定。兩輪大多 rAF p95 接近 16.7–16.8ms、許多方法偶發上百 ms 的 frame 間隔，因此不宣稱 FPS 改善；共享雲端可能存在負載干擾。這些數字說明 cache、指令量、冷起動、繪製忙時／尾延遲與記憶體都要分開比較；並非 GPU 真機或正式場景實證。

限制：不含高DPI、相機旋轉/zoom、圖像解碼、半透明、材質、mask、真實美術與 atlas、GPU driver 或真人操作效應；合成矩形色塊、整數相機位置、Canvas raster renderer 只提供範式的局部證據。真實應用可先對照目前 renderer 是否 GPU retained-mode，不能直接用 Canvas2D 數據決定 PixiJS/Godot 的效能或引擎採用。
