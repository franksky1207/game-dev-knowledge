# PDF 標記、書籤和文件內連結各自驗收

[generate.cjs](generate.cjs)｜[verify.py](verify.py)｜[results.json](results.json)。[tags-only.pdf](tags-only.pdf)／[第1頁](tags-only-1.png)、[第2頁](tags-only-2.png)；[outline.pdf](outline.pdf)／[第1頁](outline-1.png)、[第2頁](outline-2.png)。2027-01-03 台灣時間既有 Chromium headless/Playwright、pypdf6.21.4、Poppler，原創二頁繁中資料。

重現 `PLAYWRIGHT_MODULE=/path/to/playwright CHROMIUM_PATH=/path/to/chromium node generate.cjs`；各 `pdftoppm -r 80 -png NAME.pdf NAME`，然後 `python verify.py`。兩PDF均Tagged true、頁面PNG SHA完全一致，四頁皆已實際目視。只有 outline true 有4層級項目（2頂層與各一同名「案例」子項，目標頁分別1/2）；兩者均保留來源不同id的 named destinations，兩內部Link annotation分別從1→2、2→1並有StructParent。這證明三種導航結構須獨立測試，未實際點 PDF 閱覽器導覽或真人AT，也未驗一般跨頁複雜書籤與PDF/UA合規。
