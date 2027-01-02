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

## 多版本教材：穩定題號、私有解答、產物依賴三個契約

成熟開源教材工具 [PreTeXt](https://pretextbook.org/doc/guide/html/private-solutions-file.html) 的設計避免在不同書版重複創作全文。題幹、提示、答案、解析、可互動元件及圖形來源可分開描述；生成靜態圖與印刷、網頁、互動版則由轉換流程處理。[官方圖形資產說明](https://pretextbook.org/doc/guide/html/processing-images-pretext.html)支持由作者的圖形程式來源生成所需格式；[互動題官方文件](https://pretextbook.org/doc/guide/html/topic-interactive-exercises.html)建議對Runestone元件、版本及文件使用穩定識別，而非編排位置推得的暫時ID。這亦適用大型練習題庫、教學影片腳本和遊戲敘事創作：穩定身分、題目語意版本、不同媒體的衍生關聯分工，不以頁碼或目前檔名作唯一主要識別。

固定 [PreTeXt 43a8ca7…](https://github.com/PreTeXtBook/pretext/tree/43a8ca7b9985824cd66759f7c90b07e8530a038c)，實讀XSL前置組裝[pretext-assembly.xsl L783–846](https://github.com/PreTeXtBook/pretext/blob/43a8ca7b9985824cd66759f7c90b07e8530a038c/xsl/pretext-assembly.xsl#L783-L846)依出版設定讀獨立私有檔，用解答 ref 匹配 exercise/task 的 xml:id，追加提示、答案及解析。該組裝段不比對題目內容digest；官方文件也提醒題幹修改後應同步更新私有解答。因此穩定ID用於連接不等於證明題圖、答案與本次修訂相符。針對正式輸出另設來源事實摘要、生成器及資源版本、衍生依賴摘要，[產物追溯](../ai-engineering/artifact-provenance.md)的失效檢查可以直接重用。源碼檔頭GPLv3或更新版；其他書籍／媒體各依個別授權，此處無重用原碼或教材。

另查 [publisher-variables.xsl L451–603](https://github.com/PreTeXtBook/pretext/blob/43a8ca7b9985824cd66759f7c90b07e8530a038c/xsl/publisher-variables.xsl#L451-L603) 的可見性開關是控制某位置的文本出現，不同解答列表有其他控制；無效yes/no設定可能警告後回預設可見。[pretext-solution-manual-latex.xsl L124–209](https://github.com/PreTeXtBook/pretext/blob/43a8ca7b9985824cd66759f7c90b07e8530a038c/xsl/pretext-solution-manual-latex.xsl#L124-L209)依組件設定生成解答手冊。因而不能只關一處「顯示答案」就當作保密邊界。官方私有來源指南也預警不要把私有答案檔誤推公開Git；對本機即時自我評分的練習頁，答案或判分資料在客戶端可能是合法功能所需，但不能稱該輸出是保密考試版。

**具版別作用域的傳遞依賴**：教材公開輸出以類型及已授權用途的根節點開始，只納入可公開的必需內容、圖及資料；查看所有傳遞依賴是否都具適當用途及版本。生成資產、描述／metadata、快取、原始計算表、生成source map、靜態互動結果、解答手冊均為審查範圍；不可直接拷貝整個生成目錄後只藏幾個解答按鈕。輸出須分別檢查關鍵引用、被引用題目／事實版本、封裝成品的完整內容；作用域分類本身仍需獨立審核。結合[用途最小化](../security-privacy/bounded-import-and-data-minimization.md)及[紙本評量](assessment-print-layout.md)對學生版、教師版分流，而不把此過程誤認為已完成正式測驗安全。

[本庫隔離實驗](../../experiments/edition-dependency-projection/README.md)以一題的穩定ID、兩直角邊事實、公開及解答SVG、教師解析及生成debug資料建立版本依賴；學生根閉包只取3成員，教師根5成員，全部複製有3含解答合成標記成員。以真正ZIP輸出後回讀內容驗證。六個注入錯誤（跨角色間接依賴、循環、漏列依賴、payload hash不符、同ID修改事實後沿用舊圖、內外ID錯誤）均安全拒絕。另故意在公開SVG desc內藏測試標記，更新digest且維持公開scope，結構驗證完全通過但ZIP回讀可見標記；這是重要失敗反例，證明完整性與授權欄位無法代替內容語意審查。實驗的簡易全題事實digest適合小模型；大型內容可依真實依賴子圖建立精細版本，清楚指定生成器、共用字體、外部圖等建置輸入，不為一個無關修訂重做全書。不把字串canary掃描當一般答案或秘密偵測器，也未處理任意圖像的視覺洩漏、實際PreTeXt建置、安全隔離或完整LMS評分。2027-01-03查閱官方文件及固定源碼，未安裝執行PreTeXt；實驗為原創標準庫實碼。

### 大型規格／知識庫遷移的語意核對與三方合流

知識庫長期重整常把同一主題移動、改名、拆合及更新索引；單看Git檔數、行數、diff rename比例或新舊節點數，不能分辨合法架構演進、內容更正與漏掉的規則。適當且可維護的做法是以穩定主題／規格ID辨識需要跨頁保留的內容與關聯，使用合法實際格式parser核對語意節點，再加全庫引用檢查及人工／數值權威驗證。不要求所有Markdown研究都建AST工具；小幅正文更新已有明確受影響範圍可使用簡單diff及必要連結檢查。對大量跨檔重整，結構化核對才有較高價值。

方法分工：標題與檔案位置、正文、實際參照目標、來源版本分別記錄。移動時可將經真正路徑＋錨點解析成功的相對連結正規化為穩定目標身份，比較跨路徑的內容；不能先去掉所有連結目標再hash，否則會掩蓋失效及錯指。新資料缺某語意ID、重複ID或同名不同義需報告；正文hash改變指出需要證據核對，而非直接判錯，更不能據此宣稱二種公式數學等價。保留必要原始資料／證據，對真正變動與授權一致性另作判斷。

[真 Pandoc 3.1.11.1 AST 隔離實驗](../../experiments/semantic-doc-move/README.md)使用原創繁中Markdown、有_math_、表格、fenced code及明確規格ID；移動規則段並改標題且更新真正連結後，正文語意hash不變、位置/標題差異獨立標出；ATX/Setext改寫hash相同；保留舊路徑、丟段、重複ID均被辨識，同節點數但12→21小時仍發現正文差異。此方法只對固定parser設定的AST、有限相對fragment及自訂全庫唯一H1 ID有效，不是Markdown所有方言的普遍契約，也不等同對每一字的人工複核。

三方合流若一方移動同一主題、另一方修改正文，可以依不同component提出合法合併；兩方不同方式修改同一正文，需進一步審查或比較，不以檔案最新者覆蓋。同一試驗對合成base/current/incoming分類：一方搬移/改標題，另一方改正文可列互補提案；同一正文12→13與12→21明確衝突。另一反例：一側合法移除無人引用主題，另一側合法新增指向它的連結；兩側獨立驗收均通過，直接合成後連結失效。故新架構及合併後產物須實際重新解析、核對所有受影響的錨點、索引與跨文件依賴，不能只加總彼此通過的報告。已有 [來源定位及版本漂移](../ai-engineering/artifact-provenance.md) 和 [結構校正及三方比較](../ui-ux/action-discovery-and-reversibility.md)可結合需要時使用；本實驗沒有自動修改正式文件、產生實際合併檔或驗證全庫內容。


## PDF 版面、標記結構與閱讀順序分開驗收

2027-01-03 查閱 W3C [WCAG PDF3 Tag/閱讀與Tab順序](https://www.w3.org/WAI/WCAG22/Techniques/pdf/PDF3.html)、[PDF6 表格標記](https://www.w3.org/WAI/WCAG22/Techniques/pdf/PDF6.html)、[文件授權](https://www.w3.org/copyright/document-license/)，以及 [Chromium 2020 年 Chrome85 tagged PDF 工程說明](https://blog.chromium.org/2020/07/) 與 [Playwright Page.pdf 文件](https://playwright.dev/docs/api/class-page#page-pdf)。前兩者是標準適用技術，Chrome版本說明不是所有未來版本／轉換器的行為保證。Tagged PDF可讓結構及閱讀順序包含在文件裡，並非匯出時打開一個選項就等於符合 PDF/UA 或所有可及性規範。

- 先在來源保留語意（真實標題、段、清單、表格header、連結名稱、語言等），版面樣式獨立；使用CSS將普通 div 做得像粗體標題，視覺可以完全一樣卻失去跳章能力。在來源及印刷兩個呈現中應從內容意義決定順序，特別是教材步驟、前後依存、數值欄標題、註解及表單，不只以畫面左右、CSS flex/grid order或頁高最佳化。
- 真實 PDF 需核對輸出實際有 MarkInfo、StructTreeRoot 及適當階層／MCID、文件語言、頁面與閱讀順序，表格實際有TH及適切關聯、必要 alt/連結名稱及標記。標記角色、數量只說明資料存在，不保證邏輯關係完整；多頁表格、巢狀區塊、公式或複雜圖需實際 AT／PDF閱讀器驗證。別以純 pdftotext 的排序或畫面看似可閱讀作整體合規證明。
- 圖文輸出保留契約及有語意的 DOM／文件模型；若實際渲染轉換改變了輸出順序、中文字的相容形或抽取結果，保留來源真值與結果定位，不以不受限NFKC或重新OCR取代原文字。數學符號、特殊名稱與公式的相容正規化可能有實際差異，需視用途逐項驗證。

[隔離 Chromium tagged PDF 實驗](../../experiments/tagged-pdf-order/README.md)：三份原創繁中一頁PDF皆標記且 Lang=zh-Hant，實際Poppler渲染、pypdf6.21.4重新讀回。semantic與visual-only的整頁PNG像素逐點完全相同、SHA同，前者 1 H1/2 H2/2 TH、後者3類皆0（只有視覺標題及資料格）；semantic PDF中兩H2 MCIDs 3→6，CSS order反向版 6→3，實際畫面及抽取順序亦SECOND→FIRST。這是輸出結構與流程意義衝突的具體反例；來源 DOM順序本來正確，列印版不能假定會保持其邏輯順序。未做 PDF/UA完整驗證、真人AT、所有PDF讀取器、複雜表單、真教材或多頁正式文件。


### 長文件導航：結構標題、PDF書籤與可跳轉連結是不同層

2027-01-03 查閱 W3C [PDF2 文件書籤](https://www.w3.org/WAI/WCAG21/Techniques/pdf/PDF2)、[PDF9 標題](https://www.w3.org/WAI/WCAG22/Techniques/pdf/PDF9)、[PDF11 標記連結](https://www.w3.org/WAI/WCAG21/Techniques/pdf/PDF11) 與 [Playwright v1.42 增添 tagged/outline](https://playwright.dev/docs/release-notes#version-142)。長文件讀者未必從第一頁逐頁瀏覽；需要章節跳轉、重複名稱的上下文及返回位置。適當文件設有語意標題階層、可查的目錄／書籤、內部參照連結、必要反向導航或引用，實際需求決定是否加入，不訂僵化幾頁才有書籤。

- 三種資料結構分別核對：tagged PDF 標題樹提供文字結構及輔具導覽；PDF outline書籤一般由閱讀器導航面板呈現；文章內連結則以 Link annotation 等轉到目的地。輸出時參數、格式轉換、ID生成或頁面重新分配可能讓其中缺漏／失效，不能只核對其中一種或只確認連結為藍色。
- 來源標題可以在不同父章節下同名；章節階層描述上下文，來源仍有各自合法唯一 ID，輸出目標頁及位置需由實際排版編譯。不要用章節顯示文字作唯一查找索引，也不硬編相對頁碼以期待改排後仍準確。重要參照連結要指向同一權威目標，名稱或路徑重構後驗證真目的地及可讀的連結上下文。
- 已附 tagged/outline 的PDF還要檢查所有主要書籤、層級、目的地頁與實際文字、named destination與Link annotations、必要讀取器操作及正文視覺。重複章名及不同格式輸出特別適合回歸；正式內容範圍與權限由來源判斷，不能因產生導航 metadata 透露原本不應存在的內容。

[隔離真PDF實證](../../experiments/pdf-outline-navigation/README.md)：兩份原創繁中二頁文件，tagged 均true、每頁實際PNG SHA完全相同；outline true 具兩章及各一同名「案例」子項，目標頁1與2，tags-only 無任何書籤。兩份均有 first-example / second-example named destinations、Linked annotation由1→2及2→1並有 StructParent。證明這些獨立層可保留或缺失於完全相同PDF畫面；僅生成及重新讀取結構，未實際在PDF閱覽器點導覽、真人AT及完整PDF/UA合規。


### 試算表及CSV：資料精度、型別和顯示不是同一欄

教育工具、報表、數學分析、研究資料與創作資料匯出時，先判斷每欄是識別字串、可運算數值、精確小數、日期／時間／時區、具名缺失狀態、作者公式或使用者自由文字。識別碼再長也不是數學量；數字格式不改變真實型別或原精度。資料缺失、尚無結果、明確0、空文字、缺席、不適用及文字NA是否不同由權威規格裁決，匯出格式應保留差別，不讓讀取器自動猜測成同一種值。真正公式亦須和其上次快取值、確定性作者答案、顯示精度及任意文字的安全語意分開。CSV沒有完整運算式/儲存型別/樣式權威，XLSX有型別/樣式/公式，但不能假設任意程式讀回皆無損。

來源：2027-01-03查閱 [Excel精確15位及其他規格](https://support.microsoft.com/en-us/excel/excel-specifications-and-limits)、[重新計算及precision](https://support.microsoft.com/en-us/excel/change-formula-recalculation-iteration-or-precision-in-excel)、[數字作文字](https://support.microsoft.com/en-gb/excel/format-numbers-as-text)，以固定產品官方說明理解Excel限制；[openpyxl日期時間文件](https://openpyxl.readthedocs.io/en/3.1.0/datetime.html)、[讀取data_only](https://openpyxl.readthedocs.io/en/stable/tutorial.html)、[Python csv writer](https://docs.python.org/3/library/csv.html)、[pandas.read_csv 2.2.3](https://pandas.pydata.org/pandas-docs/version/2.2.3/reference/api/pandas.read_csv.html)。實際唯讀現成openpyxl3.1.5（MIT）安裝原碼：cell._writer._set_attributes依data_type而非單看number_format輸出inlineStr/n/date；lxml_write_cell對空值沒有一般文字內容、公式輸出f而目前沒有可用v；compat.strings.safe_string用%.16g格式化一般numeric；utils.datetime.from_excel依Windows/Mac epoch，特殊1900日偏移相容處理。這是該版本實碼行為，不能假定所有Office實作完全一致；pandas2.2.3（BSD-3-Clause）在本輪真正執行預設與明示讀取組合，不安裝外部工具。

[真 openpyxl/pandas 隔離往返](../../experiments/spreadsheet-roundtrip/README.md)：19位識別碼1234567890123456789若以numeric輸出，即使Format=@，實際XML為n且讀回1.234567890123457e+18，字串則完整；123使用00000格式仍數字123，不能當作原始00123字串。精確0.1234567890123456789的numeric讀回0.1234567890123457，text保持；空inlineStr及無cell項在本版皆None，真正0不丟；公式=1+2有f且data_only讀回None，純文字=1+2維持text（沒有執行公式）。不同raw序號59、60讀回同一1900-02-28、兩epoch差1462日；特殊日期資料需要明確來源epoch或文字記錄。Python CSV預設None與空字串都輸出空欄，pandas預設00123→123、文字NA→缺失；dtype=str、keep_default_na=False保存文字，但不能恢復原已遺失的狀態。這些都是該工具的實際資料與XML讀回，不是Excel/Office畫面或計算引擎驗收。

**可重用方法：型別投影、結構恆等與語義差異三重驗收。** 首先在權威資料定義stable id、狀態標記、精確值及單位/日期制；匯出交換檔可用必要kind/status欄或明確schema保留缺失狀態，純顯示副本的取整及試算表內公式須另標示適用性。識別及需要超過目標精度的數值可保存字串／原始權威欄位（另輸出明確可運算數值投影，不能假裝字串可直接按原方式運算）；對原公式既不任意改成值，也不把外來字串解讀為公式，另見[安全匯入](../security-privacy/bounded-import-and-data-minimization.md)。讀回先檢查必要列、欄、身份、型別、公式與缺失狀態，再與確切來源版本的權威語義逐項比對，不能只檢查同表或numeric值和行數。若接收者已合法編輯，改動應列入[資料校正與選擇性復原](../ui-ux/action-discovery-and-reversibility.md)，不把所有差異默認資料丟失，也不可因格式合法默默採用錯身份。涉及真正Excel、LibreOffice、Safari、手機轉檔時以實際目標工具驗收，不以Python可讀回替代；公式重新計算是否已完成須有計算引擎/獨立結果證據。

同實驗第二段採具名ID/kind/raw的6筆合成型別契約，真CSV與XLSX各自讀回與來源完全相同；識別改numeric、精確decimal轉numeric、unexpected公式均拒絕，合理文字ID改錯或空文字狀態改missing則仍能解析但來源比對發現差異。這只是原創交換profile，沒有實際Office開啟/另存、正式學生成績或所有格式與隱私安全驗收；能證明型別合法與來源完整是獨立的兩層必要檢查。


**再深入：計算快取新鮮度及公式依賴核對。** 真公式字串仍在、cache是有效數字亦不證明計算與目前input一致。隔離故障注入把自創XLSX公式SUM(B2:B3)其中一個資料值由1改10，保留過去cache=3；實際data_only讀出3，獨立計算10+2=12拒絕該值為目前答案。[openpyxl插入及刪除列文件](https://openpyxl.readthedocs.io/en/stable/editing_worksheets.html)明示不會替使用者管理所有公式、圖表及資料表依賴；真insert_rows移動總計公式B4→B5卻仍SUM(B2:B3)，舊range只含空白與第一個穩定ID（已知合計1），按原應參與的兩筆ID重新定位得到SUM(B3:B4)（合計3），實際保存讀回公式正確。相對reference Translator在這一簡單例也正確，但不能從單一位置位移推論任意跨表、absolute、named range或公式依賴皆已修正。[Microsoft的structured references](https://support.microsoft.com/en-us/excel/using-structured-references-with-excel-tables)則提供以Table/Column名稱為公式邏輯引用的選擇；真Excel的表格更新行為不等同檔案函式庫直接插列。這一段的[實驗證據](../../experiments/spreadsheet-roundtrip/README.md#實際公式依賴與舊計算值)不執行任意公式，也非Office recalculation實測。

一般方法：公開可運算報表先由權威來源定義公式的輸入stable IDs、量綱、合法值及版本；重新生成目標工作表位置及公式依賴，而非照抄老座標；若只需發布已核對數值，可另供不含可執行公式的結果檔及來源版本，避免「未重新計算」被誤認為正確。公式型檔案保留實際公式、cache狀態及必要計算規則；真實目標計算引擎驗證後比對獨立答案與來源資料，不只對照公式字串、格式、下載成功或舊cache。若更新一欄應核對其依賴的總計、圖表、輸出及歷史結果適用版本，避免以顯示取整或手動覆寫快取掩蓋不一致。
