# 可重用知識管理工具

- [check-doc-links.py](check-doc-links.py)：調整知識、目錄、來源或索引後，唯讀檢查全庫Markdown內的相對連結、檔案與Markdown標題／明示錨點。另列出外部URL的出現次數及唯一數，檢查URL基本語法；不開啟外部網路。

執行（倉庫根目錄，Python 3.10+，無外部套件）：

```sh
python3 tools/check-doc-links.py
# 另外檢查知識、實驗及所有 Markdown 是否自根入口可達
python3 tools/check-doc-links.py --coverage
```

返回0表示被支持的本地連結檢查無錯誤，非0列出文件、行號和錯誤。此工具是針對本庫常用Markdown行內連結、參照定義、ATX標題、明示錨點及GitHub行號的輕量檢查，不是完整CommonMark或GitHub渲染器（單層平衡括號目的地已支援；多層巢狀括號、任意HTML連結、非Markdown頁面的片段須另查），覆蓋選項由能解析的 Markdown 連結（含參照定義）建立方向圖；可發現孤立文件，不表示每個路徑實際閱讀便利、每個參照定義都被使用，或應刪除刻意未索引的證據。不代表外部網站仍可存取、授權已重新核對或研究本身正確。固定版本引用及授權仍應按知識需要查原始來源。

- [search-knowledge.py](search-knowledge.py)：唯讀搜尋目前知識正文，依中文 bigram 及英數詞彙的BM25回傳候選檔案、章節與行號。不把候選當答案，分數與重合率不等於正確機率；不掃管理、日誌與外部專案，不送網路、不儲存索引。Python 3.10+，無外部套件。

```sh
python3 tools/search-knowledge.py '手機 場景 畫面閱讀'
# 選用：顯示每個候選最多8行的原文與解碼文字SHA256（非Git blob）
python3 tools/search-knowledge.py --limit 3 --evidence-lines 8 '清冊 簽名 版本回退'
python3 tools/search-knowledge.py --ref 128e3f50422864019e097a4e473ef2aad321b8af 'HUD 局部襯底'
```

[搜尋比較與限制](../experiments/knowledge-search/README.md)；[檢索方法](../knowledge/information-retrieval/lexical-retrieval.md)。

小型專題的可重現實驗程式見[實驗目錄](../experiments/README.md)，不當成所有研修的強制gate。

工具定點回歸：[test-knowledge-tools.py](test-knowledge-tools.py)，以 `PYTHONDONTWRITEBYTECODE=1 python3 tools/test-knowledge-tools.py` 執行。2027-01-03 參考 [GitHub 文件](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax)、[github-slugger 2.0.0 原碼](https://github.com/Flet/github-slugger/blob/3461c4350868329c8530904d170358bca1d31448/index.js)及 [CommonMark](https://spec.commonmark.org/0.31.2/) 觀察唯一錨點及平衡括號語法，僅自編輕量修正，無移植或安裝外部程式。

架構重整或大型研修後，可用 `python3 tools/check-doc-links.py --coverage --against FIXED_COMMIT` 比較前後正式知識主題路徑、文字變更及標題多重集合。診斷「移動／更名」及「待核對標題」不判定內容遺失，不阻擋合法重構，也不能代替逐章證據及現行權威複核。
