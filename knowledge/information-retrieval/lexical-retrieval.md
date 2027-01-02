# 從可追溯的文字檢索到分段取證

## 問題與取捨

長期知識庫、產品說明、教育教材或創作資源長大後，目錄索引很適合已知主題導航，但未知術語或跨領域問題需要檢索。檢索的目的是找到能查證的內容，不是以高相似度宣稱已回答問題。

| 方法 | 適用條件 | 限制 |
|---|---|---|
| 目錄／精確字串 | 確切名稱、檔名、版本、ID、引用 | 同義改寫、不定字詞邊界、未知名稱可能找不到 |
| 語言斷詞＋倒排 | 大量文件、成熟分詞器、跨語言分開建索引 | 中文術語、專名、混合寫法可能切錯；同義不同字仍有落差 |
| CJK 字元 n-gram＋英數詞 | 免外部字典、中文專名及字串局部重疊；適合小型多語知識庫 | 短片段可能誤匹配，不理解語義或反義；長度、分詞及文件分段影響排序 |
| 語意向量／重排 | 查詢與知識詞彙不同、需要找同義脈絡，且有標註評估及適當成本預算 | 增加模型、嵌入更新、授權及運算成本；不天然知道真偽、版本與來源權威 |

BM25令重複字詞的得分逐漸飽和、考慮文件長度及字詞跨文件的常見程度。常見式的單詞分數為 $\mathrm{IDF}(t)\,(k_1+1)f/(f+k_1(1-b+bL/\bar L))$，本庫實驗採平滑正 IDF $\log(1+(N-df+0.5)/(df+0.5))$、$k_1=1.2,b=0.75$。分數是相對候選排序，不能當作跨查詢通用的正確機率。重複詞不必一直加分、章節標題可作線索，但不可把標題權重調到只靠熱門術語取代正文。

## 成熟方法與實碼

2027-01-02 查閱，未安裝／執行第三方程式。

- [Pagefind 固定原碼](https://github.com/pagefind/pagefind/tree/189c45f2c8544937d685aad71b0a5f3020f34f97)（MIT，[LICENSE](https://github.com/pagefind/pagefind/blob/189c45f2c8544937d685aad71b0a5f3020f34f97/LICENSE)）。[splitting.rs](https://github.com/pagefind/pagefind/blob/189c45f2c8544937d685aad71b0a5f3020f34f97/pagefind/src/fossick/splitting.rs)同時處理正規化、複合詞、字素群相鄰 bigram 及跨分詞邊界的配對；[index_words.rs](https://github.com/pagefind/pagefind/blob/189c45f2c8544937d685aad71b0a5f3020f34f97/pagefind/src/index/index_words.rs)以 word→page→位置形成倒排資料；[search.rs](https://github.com/pagefind/pagefind/blob/189c45f2c8544937d685aad71b0a5f3020f34f97/pagefind_web/src/search.rs)計算詞重、詞長、BM25及metadata加權；[coupled_search.ts](https://github.com/pagefind/pagefind/blob/189c45f2c8544937d685aad71b0a5f3020f34f97/pagefind_web_js/lib/coupled_search.ts)按語言取索引、限制並行下載、快取分塊與失敗後移除快取、先取版本入口避免舊索引混用。官方[多語](https://pagefind.app/docs/multilingual/)及[頁內段落結果](https://pagefind.app/docs/sub-results/)適合靜態網站。此處只借鑑原理，未量測其大小、搜尋速度或品質，未把最新main實作假稱特定已發行版本。
- [SQLite FTS5](https://sqlite.org/fts5.html)是本機／嵌入式搜尋候選。unicode61、porter、trigram 不同；trigram 為連續3個 Unicode 字元索引，短於3字元的全文查詢受限，應保留精確查詢或另行分詞。其 rank/bm25 與權重依正式文件，分數方向不同於本庫自編工具。SQLite核心公有領域（[授權](https://sqlite.org/copyright.html)）；初輪只確認文件；後續以本機 SQLite 3.55.0 實測預分詞候選排名與索引一致性，見下節，不直接推薦遷移。
- [BEIR，Thakur等，2021](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/65b9eea6e1cc6bb9f0cd2a47751a186f-Abstract-round2.html)以18個不同資料集衡量零樣本檢索，結果支持BM25應是基準，複雜重排通常有代價；[MIRACL，Zhang等，2023](https://aclanthology.org/2023.tacl-1.63/)18語言Wikipedia檢索，原生語言評審標註。兩者不是本庫或台灣繁體技術文檔的品質保證，未下載模型、資料集或重跑原論文；原始資料、各下載資料集與程式授權須分別核對。

## 自編實驗與應用方法

[固定知識快照的13主題、30章節、30查詢比較](../../experiments/knowledge-search/README.md)中，精確字串、中文 bigram＋英數詞 BM25、章節及標題加權與 trigram 方案均可重跑。正例27筆，字串首筆9/27；文件bigram 23/27；分段bigram 24/27、top3 25/27、MRR 0.9012；標題加權3倍未提高總指標；trigram 首筆16/27。bigram 兩個缺乏答案的查詢仍回傳候選，故不能以其排名自動回答。這是同一AI設計正解的極小封閉資料集，非人工獨立評審，不代表全部主題、長期規模、同義詞或跨語言能力。其後另一AI獨立工作者先標註14個新查詢，再針對28個主題的固定第二快照驗證：12正例首筆10、前三11、前五12，兩負例仍回傳候選；詳實驗。下一快照49正文、233章節另有10改寫正例，前三10/10，無標題加權章節MRR .9500高於3倍 .9333；兩負例仍誤匹配。權重不可據小樣本選成普遍最佳。這些都不是人工盲評或跨庫泛化證明。

可重用的檢索工作流：

1. 正常內容按主題與階層整理，索引從正文建構而非手工複製。不把研究日誌、舊規則或來源列表當現行答案正文。
2. 以標題／段落作檢索定位，保留檔名、原始行號、版本；長節再在不斷開公式、表格及必要前提下切分。多節可合併到同一文件結果，避免首屏被一份重複文件占滿。
3. 先查目錄和詞彙候選；改用關鍵詞、同義詞、英文原名或跨領域引用再試。若無直接證據，不強行回答。結果分數、字詞重合只是診斷，不是置信度；檢查相鄰必要內容與引用的原始資料。
4. 搜尋正規化鍵不等於權威ID，見[文字識別與正規化](../security-privacy/text-identity-normalization.md)。小庫可暫時逐次重建；規模擴大且量測證明重複掃描、流量或啟動成本明顯，才引入持久化倒排索引或網站靜態分塊。索引應是可丟棄的衍生資料，與正文SHA對應，版本不一致應重建或降級回原文，不讓舊索引變成權威。
5. 用不同領域、查詢型態（專名、自然語句、短詞、跨主題、根本無答案）、人工獨立相關性判斷比較。量測 top-k 命中、MRR、召回、沒有答案時誤推薦比例、檢索後實際取證成本，再決定是否需要向量、融合或重排。若混合架構，保留字面精確查詢路徑，特別對ID、版本、符號與程式名，勿只追求單一整體平均。

本庫[唯讀原型工具](../../tools/README.md)預設只看 knowledge 正文，不傳內容到外部服務、不下載依賴、不儲存模型或索引、不進行答案生成。管理及研究日誌仍走各自索引。實測未包括真人、百萬文件、持久索引、語意模型與其他語言分詞。可在實際知識成長時以新獨立題組重驗，而不是固定擴充同一測試來最佳化。


## 可拋棄的實體倒排與正文一致性

2027-01-03 深化 SQLite [FTS5 排名與完整性](https://www.sqlite.org/fts5.html#the_integrity_check_command)（公有領域，官方文件及本機3.55.0）。預先以既有 CJK bigram／英數 tokenizer 轉成空白分隔詞，再用 FTS5 欄位權重，能將重複全庫切詞與排名移到可重建索引。FTS5 原生 BM25 較佳結果是較小值，其 IDF 與本庫平滑正 IDF 不全相同（實讀 [SQLite 3.55.0 固定原碼](https://github.com/sqlite/sqlite/blob/65ceee7c97b1ec3db2c2e76a78f3c254abc1d473/ext/fts5/fts5_aux.c#L684-L771)：對非正 IDF 採下限 1e−6，標題權重乘詞頻但文件大小仍為未加權 token 數；公有領域）；預分詞也不保留原句片段定位，因此不可假設兩排名等價。中文單字查詢、片語、符號與 ID 仍保留精確原文路徑。

[固定64正文、333分段快照](../../experiments/knowledge-search/README.md#實體倒排索引與正文漂移反例)用既有獨立題組（10正例）比較：本庫 Python 基準首筆9、前三9、MRR .925；SQLite 首筆8、前三9、MRR .875。此單次環境觀測索引建立約703→190 ms，持久檔約2.02 MB，重新開啟約0.32 ms，但**不能以速度取代檢索品質**。原本題組非現行全庫人工完整相關性標註，兩舊負例不宜當更新後的絕對無答案；不把此結果當採用建議。

外部內容模式另有反例：正文已1筆，外部索引未重建時普通 SELECT 為1、MATCH 卻為0；FTS5 的外部完整性比較（integrity-check 且 rank=1）檢出，重建後 MATCH 才是1。新索引即使看似正常啟動或通過內部一致性，也可能與最新正文分離。需要綁定正文版本指紋及 tokenizer／分段器版本；先完整建立、比對與寫入版本，再原子發布，錯誤保留可用舊索引並標示版本，或退回原文檢索。只需小型按需查詢時，保留無持久依賴的原工具反而較容易避免漂移。

### 排名融合不是無條件改善

[Cormack、Clarke、Büttcher，SIGIR 2009](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf) 的 Reciprocal Rank Fusion（RRF）按候選在各檢索清單中的倒數名次加權，避免直接合併不同分數尺度。k=60 是其實驗採用的參數，非通用最佳值；同質甚至複製的清單仍會重複投票，弱檢索器可能拉低強檢索器。[COLING 2025 法文法律檢索研究](https://aclanthology.org/2025.coling-main.290/)也觀察到跨域融合有益、但域內最佳單模型可能優於融合。兩篇只讀原始研究，未下載或重跑其資料及模型，授權仍依各原始發行。

本庫[固定快照排名融合](../../experiments/knowledge-search/README.md#候選排名融合反例)證明有負面案例：使用既有兩組獨立AI標註的12與10正例、20候選及 k=60，strong bigram MRR@5 為 .875／.925；bigram＋trigram 為 .5583／.7000；再加文件排名 .5625／.7750。重複 trigram 更可能把弱檢索擴大。此為稀疏檢索的局部比較，不能據此否定語意重排或其他融合配置；也不把候選排名視為答案證據。採用融合前要分開驗證各候選、真正互補性、無答案時的證據門檻與成本；不要把多次同質搜尋誤寫成獨立證據。

新增[78正文獨立查詢複核](../../experiments/knowledge-search/README.md#78-正文新增主題獨立檢索組自然需求改寫仍有落差)：12正例首筆8、前三9、兩負例仍回候選；四項近失以原始英文術語、明確契約及索引二次定位改善但不列為原本命中。新增選用的原文視窗只輸出候選原始行與文字指紋，提高取證便利，不是自動判斷答案。

### 搜尋結果要回到正確原文：正規化偏移、命中範圍與高亮

搜尋鍵正規化不可直接替換權威文字，亦不可把搜尋鍵偏移直接拿去畫原文高亮。Unicode相容映射可能擴張（ligature → 多個字元）、收縮（分解音標 → 合成字元），PDF／長文跨行或去除連字又增加偏移差異。原始文字、查詢正規化鍵、命中範圍與顯示位置應可追溯；參考[正規化與權威ID](../security-privacy/text-identity-normalization.md)及[跨語字元與文字簇](../ui-ux/cjk-typography.md)。

實際原始碼：2027-01-03 唯讀取得 [Mozilla PDF.js 702008699f1cc9771e08bb4ba8a9953e0bb4c181](https://github.com/mozilla/pdf.js/tree/702008699f1cc9771e08bb4ba8a9953e0bb4c181) [Apache-2.0 LICENSE](https://github.com/mozilla/pdf.js/blob/702008699f1cc9771e08bb4ba8a9953e0bb4c181/LICENSE)，未安裝／執行第三方程式。
- [pdf_find_controller.js L95–206、362–418](https://github.com/mozilla/pdf.js/blob/702008699f1cc9771e08bb4ba8a9953e0bb4c181/web/pdf_find_controller.js#L95-L206) 搜尋對抽取文本進行 NFD、特定相容字元與其他規則，保存位置差異，包含換行造成的空格等特殊情境；[L362–418](https://github.com/mozilla/pdf.js/blob/702008699f1cc9771e08bb4ba8a9953e0bb4c181/web/pdf_find_controller.js#L362-L418) getOriginalIndex 把 normalized match 頭尾轉回原位置，這是實際程式不只存命中 key 的證據。
- [L793–802](https://github.com/mozilla/pdf.js/blob/702008699f1cc9771e08bb4ba8a9953e0bb4c181/web/pdf_find_controller.js#L793-L802) 使用 mapped offset/length 保存頁內結果，[text_highlighter.js L103–151、273–298](https://github.com/mozilla/pdf.js/blob/702008699f1cc9771e08bb4ba8a9953e0bb4c181/web/text_highlighter.js#L103-L151) 再轉為文字層各div位置；[L273–298](https://github.com/mozilla/pdf.js/blob/702008699f1cc9771e08bb4ba8a9953e0bb4c181/web/text_highlighter.js#L273-L298) 清除舊命中並按當前匹配重畫。PDF本身抽取文字及字型、段落順序可能有不確定性；不能由個別實作直接推廣到任意DOM或所有搜尋鍵策略。

可重用契約：
1. 正式結果返回固定的文件/段落 ID、版本及原文範圍；正規化命中經映射才畫來源片段，不將原文字串就地改寫以配合高亮。
2. 若擴張/壓縮一個來源簇，多個正規化位置可對應同一原簇；呈現高亮整個原簇及明確寬鬆搜尋性質，必要時合併重複範圍，避免把 x² 與 x2 的寬鬆命中冒充公式等價。上下文依原文截取，避免切開 UTF-16 surrogate 或 grapheme。
3. 對可長期追溯的命中保留偏移單位及正規化版本（UTF16/Unicode scalar/bytes不可互換）；文章版本已不同、映射不完整或抽取錯誤就重新查索引、回傳完整候選片段／標示無法精確定位，而非不相干的高亮。
4. 原碼位元組比例及跨邊界正規化有較複雜情境；簡單逐 grapheme 正規化及其映射只能在對應策略確實可組合時採用，必要時用整體變換的可靠追蹤或重新求證。不可因此實作宣稱涵蓋所有 Unicode/語系。DOM高亮使用文字節點及合法 mark 元素而非未轉義 innerHTML；保留原文、語意與可輔助閱讀；新增畫面提醒不替代結果名稱、語境及實際定位。

[新隔離 Chromium 證據](../../experiments/normalized-highlight/README.md)：同一原創6組 Unicode文本／7個命中。在來源「甲 ﬁ 乙 ＡＢ」NFKC後搜尋 AB，錯誤直用偏移只標Ｂ，原映射標ＡＢ；合成音標收縮的「甲 e加音標 乙 AB」直用偏移標空白+A，映射標AB；ligature 尋找 i 直接標空白，映射標整個ﬁ。x² 與 x2 均被此寬鬆鍵找到，但各自原文保留。實際 mark 可見且每例完整DOM文字不變，目視實圖。自編範例用 Segmenter 分簇、對照整體正規化確保此次能組合；若不相等則拒絕，而非假稱普遍算法。未測複雜語系、跨元件長文、真人檢索品質、實際 PDF.js或AT。
## 按需取證與上下文充分性：不以塞入全文代替研究

知識庫越大，AI使用的關鍵不是能否一次讀完，而是取得適當版本、覆蓋問題所需證據並保留上下文與限制。長上下文、候選檢索、生成回答是不同能力。查閱2027-01-03的原始研究：

- [Liu 等 (2024), Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/)在多文件問答與鍵值檢索控制相關內容的位置，觀察到中間位置表現可較差；所測模型及任務有特定時代與分布，不可宣稱所有現行模型必然如此。
- [Attribute or Abstain (2024)](https://aclanthology.org/2024.emnlp-main.463/)針對長文歸因及拒答，沒有在該歸因任務觀察到相同的位置效應；複雜回答的證據與回答品質也不能簡單等同。這個負面／差異結果提示需針對使用目的測試。
- [Sufficient Context (2024)](https://arxiv.org/abs/2411.06037)從檢索是否提供了足夠資訊，分開模型未善用上下文和原本資料不足；[Genuinely Difficult Long Context NLP (2024)](https://aclanthology.org/2024.emnlp-main.924/)區分普通檢索與真的需要跨長篇彙整推理。

可運用的取捨：先把使用者問題轉成若干必要事實／約束／條件，再用索引、關鍵詞、精確原文或主題間連結查相應證據，優先保留確切版本及可驗證的例外。需要跨文件一致性時不能單靠首筆排序或最短摘錄，為每項主張查明缺漏，回看真正權威與鄰近段落；整合前對反例與待決定的假設明確註記。重要結論若不足以回答，標示缺失或重新尋源，而不是增加同質摘要、猜答案或以共識替代原文。

不需對每個問題重讀全庫，也不應為追求節省任意切斷表格、定義域及例外。面向實際工程的驗證要覆蓋「答案含有來源但在長上下文中不明顯」、「必要條件分散在不同來源」、「相似候選但沒有答案」三類；測的是來源充分性、證據與回答一致性、額外成本，而非只數文字或命中率。既有小型檢索題組只測候選，不等同長上下文推理benchmark；本輪未大量呼叫模型、未宣稱目前模型的效能提升百分比。
