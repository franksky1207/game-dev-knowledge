# 複合清單的焦點連續性

以48筆合成物件、三種控制實作、相同介面、六視口比較 Tab 次數、dialog 開啟／ESC、反轉排序、刪除後焦點、篩選再進入。不是正式產品、真人／實機或輔助技術實測。

- [知識主題](../../knowledge/ui-ux/interaction-continuity.md)
- [本地原型](index.html)（可直接本機開啟；預設 identity，網址加 ?mode=native 或 ?mode=index 看對照）
- [腳本](run.cjs)、[觀察結果](results.json)、[390×844代表畫面](preview.png)

## 重現

已有 Node 與可用的 Playwright、Chromium 瀏覽器時，在本目錄執行：

    CHROME_PATH=/path/to/chromium node run.cjs

未指定 CHROME_PATH 使用現有 Playwright 的預設 Chromium。原實驗 Chromium headless 151.0.7922.34，桌機／手機尺寸 1280×900、1440×900、390×844、320×720、844×390、1024×360，共18輪。未下載依賴。腳本只讀本地 file URL，每輪關閉 page，最後關閉 browser，輸出 JSON 和單張代表圖。

## 設計與限制

native 使用標準按鈕與原生 dialog，但以全量替換 DOM 模擬重繪且不額外恢復失去的 opener。index 使用 grid 的單一 Tab 入口，閉合後依舊排序序位恢復。identity 依同一筆物件 ID 恢復；物件真的刪除才尋找原位置的近鄰。三者有同一布局和內容。這是明確的負例／對照，而非宣稱所有原生清單都失焦。grid 只有單列操作一層，方向鍵/Home/End 與 Tab 契約只適合此原型，不等於全能網格元件；多欄、虛擬化、巢狀編輯、實機觸控與螢幕閱讀器另驗。

六視口結果相同：每列 Tab 需要49次才到下個功能，單入口 grid 需2次；排序後 native 跌回 BODY、index 從24誤跳25、identity 保留24；刪除24後 index/identity 到有效近鄰23，native 跌回 BODY。正常 Escape 皆恢復原24。18輪均未見 JS error／水平頁面溢出，末次焦點在可見列表與 viewport 內。此結論僅為操作/狀態契約的機械證據。
