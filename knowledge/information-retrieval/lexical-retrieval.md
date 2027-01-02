# 從可追溯的文字檢索到分段取證

## 問題與取捨

長期知識庫、產品說明、教育教材或創作資源長大後，目錄索引很適合已知主題導航，但未知術語或跨領域問題需要檢索。檢索的目的是找到能查證的內容，不是以高相似度宣稱已回答問題。

| 方法 | 適用條件 | 限制 |
|---|---|---|
| 目錄／精確字串 | 確切名稱、檔名、版本、ID、引用 | 同義改寫、不定字詞邊界、未知名稱可能找不到 |
| 語言斷詞＋倒排 | 大量文件、成熟分詞器、跨語言分開建索引 | 中文術語、專名、混合寫法可能切錯；同義不同字仍有落差 |
| CJK 字元 n-gram＋英數詞 | 免外部字典、中文專名及字串局部重疊；適合小型多語知識庫 | 短片段可能誤匹配，不理解語義或反義；長度、分詞及文件分段影響排序 |
| 語意向量／重排 | 查詢與知識詞彙不同、需要找同義脈絡，且有標註評估及適當成本預算 | 增加模型、嵌入更新、授權及運算成本；不天然知道真偽、版本與來源權威 |

BM25令重複字詞的得分逐漸飽和、考慮文件長度及字詞跨文件的常見程度。常見式的單詞分數為 (\mathrm{IDF}(t)\,(k_1+1)f/(f+k_1(1-b+bL/\bar L))\)，本庫實驗採平滑正 IDF \(\log(1+(N-df+0.5)/(df+0.5))\)、\(k_1=1.2,b=0.75\)。分數是相對候選排序，不能當作跨查詢通用的正確機率。重複詞不必一直加分、章節標題可作線索，但不可把標題權重調到只靠熱門術語取代正文。

## 成熟方法與實碼

2027-01-02 查閱，未安裝／執行第三方程式。

- [Pagefind 固定原碼](https://github.com/pagefind/pagefind/tree/189c45f2c8544937d685aad71b0a5f3020f34f97)（MIT，[LICENSE](https://github.com/pagefind/pagefind/blob/189c45f2c8544937d685aad71b0a5f3020f34f97/LICENSE)）。[splitting.rs](https://github.com/pagefind/pagefind/blob/189c45f2c8544937d685aad71b0a5f3020f34f97/pagefind/src/fossick/splitting.rs)同時處理正規化、複合詞、字素群相鄰 bigram 及跨分詞邊界的配對；[index_words.rs](https://github.com/pagefind/pagefind/blob/189c45f2c8544937d685aad71b0a5f3020f34f97/pagefind/src/index/index_words.rs)以 word→page→位置形成倒排資料；[search.rs](https://github.com/pagefind/pagefind/blob/189c45f2c8544937d685aad71b0a5f3020f34f97/pagefind_web/src/search.rs)計算詞重、詞長、BM25及metadata加權；[coupled_search.ts](https://github.com/pagefind/pagefind/blob/189c45f2c8544937d685aad71b0a5f3020f34f97/pagefind_web_js/lib/coupled_search.ts)按語言取索引、限制並行下載、快取分塊與失敗後移除快取、先取版本入口避免舊索引混用。官方[多語](https://pagefind.app/docs/multilingual/)及[頁內段落結果](https://pagefind.app/docs/sub-results/)適合靜態網站。此處只借鑑原理，未量測其大小、搜尋速度或品質，未把最新main實作假稱特定已發行版本。
- [SQLite FTS5](https://sqlite.org/fts5.html)是本機／嵌入式搜尋候選。unicode61、porter、trigram 不同；trigram 為連續3個 Unicode 字元索引，短於3字元的全文查詢受限，應保留精確查詢或另行分詞。其 rank/bm25 與權重依正式文件，分數方向不同於本庫自編工具。SQLite核心公有領域（[授權](https://sqlite.org/copyright.html)）；此輪只確認文件並查得環境SQLite 3.55.0，不實測FTS5排名、不直接推薦遷移。
- [BEIR，Thakur等，2021](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/65b9eea6e1cc6bb9f0cd2a47751a186f-Abstract-round2.html)以18個不同資料集衡量零樣本檢索，結果支持BM25應是基準，複雜重排通常有代價；[MIRACL，Zhang等，2023](https://aclanthology.org/2023.tacl-1.63/)18語言Wikipedia檢索，原生語言評審標註。兩者不是本庫或台灣繁體技術文檔的品質保證，未下載模型、資料集或重跑原論文；原始資料、各下載資料集與程式授權須分別核對。

## 自編實驗與應用方法

[固定知識快照的13主題、30章節、30查詢比較](../../experiments/knowledge-search/README.md)中，精確字串、中文 bigram＋英數詞 BM25、章節及標題加權與 trigram 方案均可重跑。正例27筆，字串首筆9/27；文件bigram 23/27；分段bigram 24/27、top3 25/27、MRR 0.9012；標題加權3倍未提高總指標；trigram 首筆16/27。bigram 兩個缺乏答案的查詢仍回傳候選，故不能以其排名自動回答。這是同一AI設計正解的極小封閉資料集，非人工獨立評審，不代表全部主題、長期規模、同義詞或跨語言能力。

可重用的檢索工作流：

1. 正常內容按主題與階層整理，索引從正文建構而非手工複製。不把研究日誌、舊規則或來源列表當現行答案正文。
2. 以標題／段落作檢索定位，保留檔名、原始行號、版本；長節再在不斷開公式、表格及必要前提下切分。多節可合併到同一文件結果，避免首屏被一份重複文件占滿。
3. 先查目錄和詞彙候選；改用關鍵詞、同義詞、英文原名或跨領域引用再試。若無直接證據，不強行回答。結果分數、字詞重合只是診斷，不是置信度；檢查相鄰必要內容與引用的原始資料。
4. 小庫可暫時逐次重建；規模擴大且量測證明重複掃描、流量或啟動成本明顯，才引入持久化倒排索引或網站靜態分塊。索引應是可丟棄的衍生資料，與正文SHA對應，版本不一致應重建或降級回原文，不讓舊索引變成權威。
5. 用不同領域、查詢型態（專名、自然語句、短詞、跨主題、根本無答案）、人工獨立相關性判斷比較。量測 top-k 命中、MRR、召回、沒有答案時誤推薦比例、檢索後實際取證成本，再決定是否需要向量、融合或重排。若混合架構，保留字面精確查詢路徑，特別對ID、版本、符號與程式名，勿只追求單一整體平均。

本庫[唯讀原型工具](../../tools/README.md)預設只看 knowledge 正文，不傳內容到外部服務、不下載依賴、不儲存模型或索引、不進行答案生成。管理及研究日誌仍走各自索引。實測未包括真人、百萬文件、持久索引、語意模型與其他語言分詞。可在實際知識成長時以新獨立題組重驗，而不是固定擴充同一測試來最佳化。
