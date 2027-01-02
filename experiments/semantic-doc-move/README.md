# Markdown 知識遷移與結構合併核對（真 Pandoc parser）

Python標準函式庫與現有 Pandoc 3.1.11.1，不安裝新工具。執行 python audit.py > results.json。它只讀自編Markdown字串，不讀正式知識庫、不寫使用者檔或外部來源。以具有全庫唯一明確ID的H1作為此fixture的語意分段；Markdown通常只要求每頁anchor，這是模型加上的穩定身份契約。Pandoc AST真解析標題、表格、Math、code fence、link；對指定scope的相對內部fragment，先核對路徑與真存在目標ID，再正規化為穩定身份作比較。未解析頁面全部類型的HTML錨點、Markdown方言、資產、外部連結；實際知識庫需要原有連結檢查另行補齊。

[結果](results.json)：

- 改檔名／移動+標題改名，實際相對引用同步更新 → 無body hash差異、唯一ID無遺失，仍記錄移動和標題改變。
- ATX與Setext H1換表示 → AST內容與標題hash相同。
- 忘記更新舊路徑 → broken anchor。
- 12小時改21小時 → AST節點種類與數完全一樣但正文hash變，不能當成純移動。
- 刪掉規則段與重複ID副本 → 明確標記 missing / duplicate；code fence的偽標題不被當成真section。
- 三方變更分類：一方搬移及改標題，另一方改同段正文 → 不同component，可提出合併；同一方正文12→13、另一方12→21 → 衝突。真正產物未自動寫出；對人工作成的合併候選再跑整體結構、保留內容、引用檢查。
- 共同祖先兩檔原本無跨連結；一方合法移除某段，另一方合法新增指向該段的新連結，各自均無錯；兩側直接合成導致失效引用。需全局驗證，不能因每個文件無文字衝突就宣稱整庫通過。

AST hash只是指定parser/settings的結構比較，不證明文章真實、數學等價、視覺一致、所有語義保留或連結正確。不同但等價的內容可能hash不同；不同原格式也可能被parser正規化。不能用hash直接批准刪除、改裁決及不受檢查的內容輸入。實際應明確列哪些變動是已授權/需複核，版本固定，對真正數值、公式、引用、外部資源、格式、權威狀態做附加驗證。關聯：[文件轉換及語意驗收](../../knowledge/document-publishing/structured-document-conversion.md)。
