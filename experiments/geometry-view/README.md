# 圖形座標、等比例視圖及多輸入方式

本庫自製原型（HTML、CSS、SVG、JavaScript，不使用外部套件）。比較固定語意資料在不同視窗由X/Y分別伸展和共用尺度投影的差異；操作同樣的點和評分，不以畫素座標判分。參見[數學圖文與視覺互動](../../knowledge/education-learning/math-visual-interaction.md)。

## 重現

直接開啟 [geometry-view.html](geometry-view.html)，`?fit=stretch` 為不等比例投影，其他為等比例。兩者可拖曳B點、數字欄位、按鍵移動；使用同一目標，旋轉不改題目或答案。

若已有Python Playwright和Chromium（本輪未安裝新套件），執行：

```sh
python3 verify-geometry.py --chrome /path/to/chrome-headless-shell --output /tmp/geometry-view.results.json --screenshots /tmp/geometry-view
```
[測試結果](geometry-view.results.json)採 Chromium 151.0.7922.34、DPR=1，12個隔離context逐一關閉。完整畫面組合見[preview.jpg](geometry-view.preview.jpg)。

## 實證與失敗

六種視口（1280×900、1440×900、390×844、320×720、844×390、1024×360）各2方案12情境。圓原始半徑2，X／Y權威尺度需相同時，共用尺度使圓寬高比始終1（包括旋轉）；不等比例版原視口為0.859375～2.688965、旋轉後最小0.661920。兩者使用同一資料與斜率條件、按鍵／數字輸入／滑鼠拖曳及 CDP 模擬觸控拖曳均正確，旋轉後保留模型，無橫向溢出，指定案例的A/B文字框無超出圖形區域，無page error。

**觸控初版失敗及改正**：SVG的透明圓形手柄雖設`touch-action:none`，本次 Chromium CDP 模擬拖曳在第一個 pointermove 後仍收到 pointercancel、最後B未移動。現版將局部46 CSS px命中區設為與同一座標投影同步的HTML層，只在該區域設touch-action:none及保留指標捕捉。其他區域不全域禁止瀏覽器手勢，並保留原生數字與按鍵的非拖曳操作。測試重新通過所有12情境。此為特定原型與環境的觀察，不代表SVG手柄普遍不能使用。

**限制**：理想幾何必須等比例時才需要此限制；統計圖表常可合法使用不同軸單位。等比例版的短橫視口空間仍有左右空白，控制區較高需垂直捲動；本次沒有做無捲動滿版、一般版面最佳化、所有相鄰點標籤碰撞、真正的觸控螢幕／Safari／螢幕報讀器或真人閱讀成效驗收。實驗只檢查合法模型、指定操作與視角改變，未建立正式產品。
