# 自創程序式向量家族：角色鍵、局部修改與相關噪聲

[正式知識](../../knowledge/art-direction/procedural-visual-language.md)｜[獨立程式](procedural-visual-family.mjs)｜[結果與參數 JSON](procedural-visual-family.results.json)｜[母型與變體實際 SVG](procedural-visual-family.preview.svg)｜[獨立／相關噪聲比較 SVG](procedural-noise.preview.svg)

2027-01-02，Node v24.24.0，僅內建 crypto、fs，無第三方 library、程式碼、素材或 AI 生圖。創作中性幾何徽飾，不是正式遊戲圖示、外部品牌或現有藝術作品的模仿。64個種子、全域順序／角色鍵隨機兩類、加同一額外7項裝飾抽取前後。程式斷言角色鍵的8欄主體及3欄原裝飾參數不因新增裝飾而改變；包絡半徑、primary ink 對比代理、分離語法扇區與中心關係守門。orbit 允許刻意交錯，不假設所有形狀無重疊。另一小實驗取64個座標，計獨立值／平滑座標 noise／多尺度疊加的平均鄰點差與二階差，不執行 p5.js 或 Paper.js。

```sh
node procedural-visual-family.mjs /tmp/art-check.json /tmp/art-check.svg /tmp/art-noise-check.svg
cmp procedural-visual-family.results.json /tmp/art-check.json
cmp procedural-visual-family.preview.svg /tmp/art-check.svg
cmp procedural-noise.preview.svg /tmp/art-noise-check.svg
```

已在既有 Inkscape rasterize 檢視兩個 SVG，程式輸出可重現。限制：64個不同參數組合不代表64個都美觀或有辨識度；幾何包絡不是全部路徑相交驗證、對比只測 primary ink／ground，非完整 WCAG 檢驗，未評估小尺寸實際讀圖、色域管理、真人、美術商用品質、手機與渲染效能。座標 noise 的相鄰差異只代表這組固定採樣、尺度、權重，不是品質評分。
