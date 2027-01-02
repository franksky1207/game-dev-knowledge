# 穩定視覺槽位隔離實驗

2027-01-02首次每日自主研修。主要正式知識、技術原理、來源版本及授權、詳細條件及失敗案例見[穩定視覺槽位與權威座標分離](../../knowledge/rendering-vfx/stable-visual-slots.md)。

- [自編程式](stable-visual-slots.mjs)
- [原始機讀結果](stable-visual-slots.results.json)

由本目錄執行（Node v24.24.0 原測試；無第三方依賴）：

```sh
node stable-visual-slots.mjs > /tmp/stable-visual-slots.check.json
cmp /tmp/stable-visual-slots.check.json stable-visual-slots.results.json
```

固定種子、六情境576幀；超容量40個時仍13未安置，記失敗、不隱藏。不是正式角色立繪、遊戲碰撞座標、FPS或真人實驗。原程式與結果保留，不重新研究或導入遊戲。
