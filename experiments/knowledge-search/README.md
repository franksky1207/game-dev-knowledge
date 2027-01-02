# 混合繁中與英數的知識檢索比較

2027-01-02 自編標準函式庫隔離實驗，輸入為知識庫的已公開固定快照 [128e3f5](https://github.com/franksky1207/game-dev-knowledge/tree/128e3f50422864019e097a4e473ef2aad321b8af)。只納入13份主要知識正文，共30個非空章節。沒有使用或執行外部程式、向量服務或新依賴。查詢及預期相關文件在執行排名之前先寫入 [queries.json](queries.json)，包含10關鍵詞、15自然改寫、2短詞、3無直接答案。正例相關文件是AI參閱主題後手工判斷，不是盲測、真人標註或獨立留出集；部分查詢可有其他合理答案。

## 重現

在保有上述Git提交的儲存庫根目錄（Python 3.10+）執行：

```sh
python3 tools/search-knowledge.py --ref 128e3f50422864019e097a4e473ef2aad321b8af --evaluate experiments/knowledge-search/queries.json > /tmp/knowledge-search.json
cmp /tmp/knowledge-search.json experiments/knowledge-search/results.json
```

[程式](../../tools/search-knowledge.py)統一NFKC、casefold，保留中日漢字連續部分和英數詞，去除Markdown連結網址（文字保留）。字串基線對空格分段採OR，按命中字詞數排序；其餘BM25比較文件／標題章節、2／3字元及標題權重1／3，按檔案去重回傳前5名。ATX標題分段，跳過 fenced code 的標題解讀；非完整Markdown解析器。標題3倍是並列的比較候選，而非從多個權重挑出最佳。指標分母僅27個有相關文件的查詢；負例列是否回傳任何候選，不等同答案真偽。

| 策略 | 首筆/27 | 前三至少一筆/27 | MRR | 平均Recall@5 | 負例有候選/3 |
|---|---:|---:|---:|---:|---:|
| 檔案文字查找 | 9 | 12 | .3889 | .4444 | 0 |
| 文件bigram | 23 | 24 | .8796 | .9074 | 2 |
| 章節bigram | 24 | 25 | .9012 | .9074 | 2 |
| 章節bigram、標題3倍 | 24 | 25 | .9012 | .9074 | 2 |
| 章節trigram、標題3倍 | 16 | 16 | .5926 | .5556 | 0 |

[機讀結果](results.json)含每查詢排序、第一候選原始行號及分數。對自然改寫，字串首筆2/15，bigram章節13/15。仍有實際反例：「傳統遊戲數值和畫面分開管理」未把權威事件列進正確首位；「固定位置」是模糊詞；「保留避免活動成果重複結算」無明確契合的第一候選；無直接答案的「傅立葉快速變換 FFT」與「金融債券存續期間」誤匹配部分詞彙。簡單升高重合率閾值亦可能排除真實自然改寫，本次不根據三負例擬合置信門檻。

以同指令再次執行結果逐位元一致。本實驗只比較在本固定快照的候選排序，沒有真實人工搜尋完成率、記憶體綜合基準、HTTP流量、實際語義模型及大庫效能。相關一般方法、原碼和決策界線見[分段取證知識](../../knowledge/information-retrieval/lexical-retrieval.md)。


## 擴增後的獨立新題組複核

另一獨立AI工作者在執行排名前撰寫12個新主題自然改寫及2個根本沒有正文的查詢，固定快照[64bf912](https://github.com/franksky1207/game-dev-knowledge/tree/64bf912cc480a08b4c2e07c1c6c5d4eac963c540)有28主要主題、119章節。原來的排名演算法不改；[新題組](holdout.json)及[完整結果](holdout-results.json)：章節bigram標題3倍首筆10/12，前3 11/12、前5 12/12、MRR .8958；兩個負例都回傳誤匹配。仍為獨立AI標註的小資料集，不是真人研究，不能據此設定自動答覆信心門檻。

```sh
python3 tools/search-knowledge.py --ref 64bf912cc480a08b4c2e07c1c6c5d4eac963c540 --evaluate experiments/knowledge-search/holdout.json > /tmp/knowledge-holdout.json
cmp /tmp/knowledge-holdout.json experiments/knowledge-search/holdout-results.json
```


第二組獨立新增主題查詢：[74cc90e](https://github.com/franksky1207/game-dev-knowledge/tree/74cc90e8af32c24c8b2fa59be52c47d9cd2eed3c) 的49正文、233章節。新10正例+2負例，bigram章節標題3倍首筆9/10、前三10/10、MRR .9333；無標題加權章節 MRR .9500，故既有權重不是普遍最佳。兩負例仍誤匹配。此項亦為另一AI工作者先寫標註再跑，非真人驗證。見[題組](holdout74.json)／[結果](holdout74-results.json)。

```sh
python3 tools/search-knowledge.py --ref 74cc90e8af32c24c8b2fa59be52c47d9cd2eed3c --evaluate experiments/knowledge-search/holdout74.json > /tmp/knowledge-holdout74.json
cmp /tmp/knowledge-holdout74.json experiments/knowledge-search/holdout74-results.json
```


## 實體倒排索引與正文漂移反例

固定 3993eca837d2fe41870b04450b3f38b9ee6d77ca，以本機 SQLite 3.55.0 的 FTS5 比較現行 Python 分段查詢，保留原題組 holdout74 的10正例與2歷史負例。使用同一分段及詞元、標題權重3，排名公式不同。原始測量 [fts5-results.json](fts5-results.json)，重現 [fts5-probe.py](fts5-probe.py)（需 Python SQLite 支援 FTS5）。

```sh
PYTHONDONTWRITEBYTECODE=1 python3 experiments/knowledge-search/fts5-probe.py
```

單次測量的效能隨硬體／其他工作變動，不要求逐位元相等；檢查順位、故障反例及固定快照。含外部 content 故意遺漏索引、完整性檢出與 rebuild；不是正式知識搜尋服務，未更動查詢工具。詳[正式知識](../../knowledge/information-retrieval/lexical-retrieval.md#可拋棄的實體倒排與正文一致性)。

### 候選排名融合反例

沿用上述兩組歷史獨立 AI 相關性標註，固定 3993eca837d2fe41870b04450b3f38b9ee6d77ca，三個 lexical 排名清單比較 RRF (k=60，每清單最多20候選)。不是語意模型、真人搜尋或完整相關性標註。結果顯示弱候選及重複投票有負作用，沒有改正式搜尋工具。見 [程式](rank-fusion.py)、[結果](rank-fusion-results.json)與[結論](../../knowledge/information-retrieval/lexical-retrieval.md#排名融合不是無條件改善)。

```sh
PYTHONDONTWRITEBYTECODE=1 python3 experiments/knowledge-search/rank-fusion.py
```

### 78 正文新增主題獨立檢索組：自然需求改寫仍有落差

獨立工作者先設12個新主題的自然繁中情境查詢及2個無答案查詢，再執行固定快照（78正文407分段）既有工具；先驗標註留在[題組](holdout-jan3.json)，並保存[完整排序](holdout-jan3-results.json)及[正文指紋](holdout-jan3-corpus.json)。不是使用者真人查找或人工相關性完整標註。既有帶標題3倍權重的bigram章節法首筆8/12、前三9/12、Recall@5 .9167、MRR .7361；兩個無答案均有候選。所需正文存在但「下載檔案的SHA一致，怎樣知道清單本身不是被替換或舊版」沒有進前五；改寫成「清冊簽名可信 版本回退 metadata」才首筆命中。其餘三個近失題重新用「拖曳 取消提交 pointercapture 單點替代」、「資源封包 member hash Range 增量」、「正規化搜尋鍵 NFKC 身分 主鍵」，均首筆命中。這些二次查詢為觀察後人工／AI重寫，不能計入首輪測試結果或泛化成功率。以專業別名、英文原稱、問題索引以及必要上下文再查比盲目套相似度更有價值；沒有擬合權重或拒答閾值，沒有修改工具。

固定重現：

```sh
python3 tools/search-knowledge.py --ref 88c82e247ec8fda5c9e8acdecb9ce5a25c62b346 --evaluate experiments/knowledge-search/holdout-jan3.json
```

### 跨題深化後86正文的自然語句近失

另一研究工作者固定6705f679c5292edf236983563d5813546ec63d68（86正文、500分段），先撰寫[10正例+2無答案題](holdout-jan3-later.json)，再比較原搜尋策略。[保存完整結果](holdout-jan3-later-results.json)。現行標題3倍bigram首筆7/10、前三8/10、Recall@5 .9、兩負例仍回候選；普通bigram首筆6/10。信任「簽章、舊版本與過期」相關正文未進前5，應以固定研究術語及問題分類再查，不能宣稱正確拒答或調整權重後保證泛化。仍是小型AI相關性標註，非真人或地面真值全集。

```sh
python3 tools/search-knowledge.py --ref 6705f679c5292edf236983563d5813546ec63d68 --evaluate experiments/knowledge-search/holdout-jan3-later.json
```

### 同義詞探索（不改現行排序）

固定2cf64075af9dfe0c0d640f7edf5987043cf7b207（93正文），以小型常見英中技術詞彙探索 OR 擴展而非學習模型，沿用4組歷史標註，非新的盲測。結果首筆分別 baseline 9/7/7/6，擴展 9/8/7/6；前三 12/8/9/7 → 12/8/9/8。改善有限，擴展觸發不等於語意等價、也可能引入噪音。保留原工具，使用者或代理必要時可用領域術語明確改寫，再查原文與限制。沒有擬合新權重、引入固定同義詞政策或聲稱真人搜尋改良。
[程式](alias-study.py)、[保存結果](alias-study-results.json)；執行 `PYTHONDONTWRITEBYTECODE=1 python3 experiments/knowledge-search/alias-study.py`。
