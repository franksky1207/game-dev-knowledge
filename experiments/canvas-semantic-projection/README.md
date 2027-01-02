# Canvas 語意投影與 Modal AX 反例

[prototype.html](prototype.html)｜[run.cjs](run.cjs)｜[results.json](results.json)。2027-01-03 台灣時間以既有 Chromium headless/Playwright，無第三方素材或新依賴。重現 `PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs`（預設 playwright 模組與其 Chromium）。

在320×720、1280×900，兩組 DPR=2 視口，對照5個方案、共10個案例。畫布內東門／書房只有兩個可知及可操作目標，第三個隱藏資料不投影。實際 mouse 座標操作、Tab、Enter、動態移除、modal、Esc 和真實瀏覽器 Accessibility.getFullAXTree。全部合法操作經同一函式，初始純 Canvas 無可聚焦圖內位置；其餘方案原生 click 同樣得到目標ID、移除原目標回到合法鄰居。

獨立的 AX 反例：Modal 中普通 Tab 與 Esc 行為正常，但 fallback（含在 canvas 元素設定 inert）仍出現在 CDP AX tree 的非 ignored 按鈕，重讀等待100ms相同。暫卸 fallback 的語意控制再重接可消除，普通 sibling DOM 在本案無此問題。這只是測得的 AX 表示，不意味實際 screen reader 操作已出現錯誤；不稱跨版本、WebKit、實體手機、真人或遊戲整體通過。測試 canvas backing resolution 600×320 與 CSS 寬度不同，DPR為2是設定而非完整 DPR 適配研究。

獨立複核發現第一次證據只等 Escape 及原焦點恢復，尚未等待 dialog close callback 的語意節點重接；1280×900 暫卸組偶見空 controls。已修正不使用固定延遲猜測復原，而等待模態已解除、目標書房節點存在，再讀 AX 書房、Tab及Enter真實執行相同合法ID，並儲存 restoredAX、restoredTab、restoredClick。兩視口10例重新執行均符合；純Canvas不具有這些語意控制，仍保留為反例。
