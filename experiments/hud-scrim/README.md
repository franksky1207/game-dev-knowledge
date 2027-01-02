# HUD局部襯底與對比比較

2027-01-02指定專題。主要正式知識、來源及完整實驗比較與限制見[遊戲視覺語言與場景主導介面](../../knowledge/art-direction/scene-led-interfaces.md#可重現隔離比較局部襯底全屏染色及穩定透明度)。

- [自編程式](hud-scrim.mjs)
- [原始機讀結果](hud-scrim.results.json)
- [實際Chromium縮覽](hud-scrim.preview.jpg)

由本目錄執行（Node v24.24.0 原測試；無第三方依賴）：

```sh
node hud-scrim.mjs > /tmp/hud-scrim.check.json
cmp /tmp/hud-scrim.check.json hud-scrim.results.json
node hud-scrim.mjs --svg > /tmp/hud-scrim.preview.svg
```

縮覽可用瀏覽器打開自編SVG重現（原JPEG為Chromium151縮覽）。六尺寸、三合成背景、432場景視口幀；每策略138,240文字區取樣位置。對比／染色代理並非實際字形像素、審美、GPU成本、操控或真人實驗，不把透明度候選直接設定為正式遊戲數值。
