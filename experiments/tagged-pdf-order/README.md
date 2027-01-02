# Tagged PDF：畫面相同不代表語意相同

[generate.cjs](generate.cjs)｜[verify-tags.py](verify-tags.py)｜[results.json](results.json)；真實PDF與渲染頁 [semantic](semantic.pdf)／[PNG](semantic-1.png)、[css-reordered](css-reordered.pdf)／[PNG](css-reordered-1.png)、[visual-only](visual-only.pdf)／[PNG](visual-only-1.png)。2027-01-03 台灣時間既有 Chromium headless/Playwright、pypdf 6.21.4、Pillow、Poppler；未安裝新套件與第三方素材，原創一頁繁中步驟與表格。

重現：`PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node generate.cjs`；對三個PDF各執行 `pdftoppm -f 1 -l 1 -r 80 -png NAME.pdf NAME`，再 `python verify-tags.py`。全部 tagged=true，檔案 MarkInfo Marked=true、Lang zh-Hant，均實際渲染且目視確認。semantic與visual-only的PNG完全相同（像素差無、SHA相同），但前者一H1兩H2兩TH，後者全0；原視覺布局相同不能推論語意等價。CSS order 反轉使真頁及標記樹的兩個H2 MCID交換，抽出文字SECOND precedes FIRST（任務要求先第一步）；這不是所有 CSS 布局、PDF轉換器都會同樣排序的保證。抽取文字另保留實際相容字形差異，不自動做NFKC。未測真實PDF AT、PDF/UA全面驗證、表單、複雜跨頁或所有渲染器。
