# 結構化文件、轉換與往返驗證

## 文章、講義、長篇故事與匯出資料的共用問題

同一份內容要成為網頁、可編輯Word、PDF或互動教學時，不能假設 Markdown 字串、網頁的視覺樣式及Word內部結構等價。共用的應是語意與內容權威（標題、段落、表格欄列、數學式、圖的資料和描述、腳註、引用、連結和閱讀順序），再由目標格式的能力呈現。對長篇內容使用穩定區塊ID和來源版本，不依目前頁碼或HTML元素序號做永久引用；改變樣式、語言及紙張時內容層保持可查。

- 讀取來源後建立AST或有明確節點型別的中間結構；數學、程式碼及字面文字是不同型別，不能僅用字串替換把所有標記當可格式化文字。
- 格式若不支援某功能，應保存正確等價內容、可追溯的附件或明確列出降級，而非靜默刪掉或稱轉換成功。DOCX要可編輯數學、HTML要語意可讀、PDF要排版及閱讀結構，各有不同驗收。
- 大文檔需要控制解析及轉碼成本：先量測實際區塊、媒體大小和峰值記憶體、全檔耗時及失敗重試；可按獨立語意區塊做增量／批次、共用媒體索引或分段產物。但跨段腳註、標號、連結與目錄需要全域識別及第二遍解析；不要只按字數或任意截斷分檔。未測過的格式與大檔不能硬保證上限。
- 若處理外部資料，標記、連結、嵌入資源、宏或轉換器filter都在信任界線之外；用已核可工具及隔離本機資源、容量限制、不自動執行外部文件程式或抓取私密／受保護內容。輸出驗收應核對外部資源及授權，而非只看格式副檔名。相關[安全匯入](../security-privacy/bounded-import-and-data-minimization.md)、[來源追溯](../ai-engineering/artifact-provenance.md)。

## 成熟開源實作

2027-01-02 查閱。未安裝外部依賴；實驗使用環境原有Pandoc。

- [Pandoc 3.1.11.1 固定快照714ed522](https://github.com/jgm/pandoc/tree/714ed52213fd6649350ccebe741caefc11cc5a04)，[COPYING](https://github.com/jgm/pandoc/blob/714ed52213fd6649350ccebe741caefc11cc5a04/COPYING.md) GPL-2.0-or-later（文件及附屬資產各自核對）。[官方Filters說明](https://pandoc.org/filters.html)與[Manual](https://pandoc.org/MANUAL.html)將Reader→AST→Filter→Writer分工；[Docx寫入實碼](https://github.com/jgm/pandoc/blob/714ed52213fd6649350ccebe741caefc11cc5a04/src/Text/Pandoc/Writers/Docx.hs)以結構化區塊處理math、Word XML關聯、腳註、樣式與package；[Docx讀取實碼](https://github.com/jgm/pandoc/blob/714ed52213fd6649350ccebe741caefc11cc5a04/src/Text/Pandoc/Readers/Docx.hs)把OOXML math、table及各body part還原為AST，顯示程序讀寫不必然是對稱可逆的同構。
- [pandoc-types 固定快照eb8f610](https://github.com/jgm/pandoc-types/tree/eb8f610a915e5a805ddd1f2ec5150ace9468f80f)（BSD授權，詳[LICENSE](https://github.com/jgm/pandoc-types/blob/eb8f610a915e5a805ddd1f2ec5150ace9468f80f/LICENSE)）的 [Definition.hs](https://github.com/jgm/pandoc-types/blob/eb8f610a915e5a805ddd1f2ec5150ace9468f80f/src/Text/Pandoc/Definition.hs)區別Meta、Block、Inline、MathType以及具欄差、跨欄及對齊的表格資料，該快照不宣稱等於本機Pandoc連結版本，實驗實際 AST API為1.23.1。
- [CommonMark 0.31.2](https://spec.commonmark.org/0.31.2/)的區塊、inline解析規則明確區分 fenced code及真標題；HTML、表格、腳注、數學等擴充能力取決於reader設定，不是所有Markdown方言通用。
- [Typst 固定快照172df91](https://github.com/typst/typst/tree/172df910adba27499c471d187b2b4461ea109828) [架構](https://github.com/typst/typst/blob/172df910adba27499c471d187b2b4461ea109828/docs/dev/architecture.md)介紹解析→評估依賴→版面→輸出、以module及element為增量粒度；內文中的引用與頁碼需要版面結果再迭代。這是作者和快速出版的不同工作模式：用語意化標題、標籤及引用，而非目測粗體或手打頁碼。另見[可及性指南](https://typst.app/docs/guides/accessibility/)。Typst核心Apache-2.0（[LICENSE](https://github.com/typst/typst/blob/172df910adba27499c471d187b2b4461ea109828/LICENSE)）；此輪只查官方架構，未執行Typst，不宣稱其PDF語意、速度或真實排版通過。

## 隔離實證：節點數都一樣也可能破壞引用

[原創繁中合成文檔](../../experiments/document-roundtrip/README.md)用本機Pandoc3.1.11.1同一Markdown生成DOCX及MathML HTML，讀回AST及ZIP內實際XML。DOCX讀回2標題、2數學、1表、1腳注、1張合成圖及巢狀清單等11類節點數一致；實際OOXML含 bookmark、internal hyperlink、Office Math及媒體／腳註part。但DOCX讀回AST時原本自訂標題ID `proof-chapter` 被轉成「第一章推理」、連結仍是 `#proof-chapter`；**Word原始package裡的bookmark和hyperlink其實一致**，破壞出現在讀回中間結構後，不能據此宣稱Word內連結失效。HTML roundtrip將文件標題和腳註轉為一般區塊及超連結（Header2→3、Note1→0、Link2→4），可見節點數不同不一定是實際資訊遺失，須檢查語意等價及目標格式。

兩次重跑結構性數據逐位元一致。此實驗未測實際Word/Office渲染器、PDF版面、多頁書或記憶體壓測，不能泛化到大文檔或任意MathML。實用驗收可從原始AST與目標文件的標準XML/DOM檢查可核對要素，追蹤參照的指向、數學等價（不僅字串）、圖文與實際資料、腳註、表格列序／合併及閱讀順序，再在真目標閱讀器抽看版面及人工操作，尤其繁中與長程閱讀。若支援再轉換，應回原始權威而非把一次匯出內容當新母檔。發現落差保留重現及限制，不擅自改原本的合法文件內容。
