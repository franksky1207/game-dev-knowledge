# 可中斷動畫的解析式合成比較

[正式知識](../../knowledge/animation-game-feel/interruptible-motion.md)｜[自創程式](retarget-motion.mjs)｜[結果 JSON](retarget-motion.results.json)｜[曲線 SVG](retarget-motion.preview.svg)

2027-01-02，Node v24.24.0，無第三方依賴，不需運行 React Spring、Motion 或任何現成遊戲。固定 5 個 retarget 指令；280ms smoothstep tween、解析式 spring ζ=.65/1, ω=20 以及立即切換的低動態簡化策略；1ms sampling。位置跳變及速度跳變由解析式切換瞬間求取，區段外移動和末次命令後穩定時間依取樣判斷。穩定容差位置1px + 速度1px/s；對「瞬時」策略的 velocity 欄設0僅表示無物理運動模型，不能當 C1連續的證據。

重現：

```sh
node retarget-motion.mjs /tmp/retarget-motion-check.json /tmp/retarget-motion-check.svg
cmp retarget-motion.results.json /tmp/retarget-motion-check.json
cmp retarget-motion.preview.svg /tmp/retarget-motion-check.svg
```

已用 Inkscape rasterize 檢視圖表，未執行頁面或動畫引擎。所有曲線是合成數值，不證明真人手感、視覺偏好、實際 UI 輸入延遲、效能或正式產品採用價值。不同參數、初速度及指令節奏需按真實情境另測。
