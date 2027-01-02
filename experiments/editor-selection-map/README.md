# 真 DOM 選取方向及修訂映射反例

[run.cjs](run.cjs)｜[results.json](results.json)。2027-01-03 台灣時間、既有 Playwright Chromium headless，`PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node run.cjs`。獨立原創文字模型，未執行第三方編輯器或正式產品。

以 contenteditable 與 DOM Selection.setBaseAndExtent 真實形成逆向 beta 選取。插入前綴、刪除前綴、刪除beta；每步 DOM textContent替換後天然選取變空，重新設舊offset的對照組選中錯字，獨立自製簡單範圍 mapping 組保留 beta、方向並在全刪後收合。證據含 before/natural/after、anchor/head位置、revision；此 mapping 僅此原型純文字、不證明任意編輯、多人同步、undo、IME、格式、跨節點或真人／AT。
