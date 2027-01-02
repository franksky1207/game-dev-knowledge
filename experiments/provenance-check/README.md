# 產物摘要與父版本對照的合成測試

2027-01-02 自編 Python 標準函式庫；全部為人工字串資料（無實際媒體、授權資料、憑證、金鑰或真實個資）。三層依存：原始→衍生縮覽→打包。驗內容digest、父版本、可追溯來源欄位、審查存在及循環。明確不是完整SBOM、SPDX、REUSE、SLSA或C2PA驗證器，不檢查簽章或權利真實性。

```sh
python3 experiments/provenance-check/provenance.py > /tmp/provenance-results.json
cmp /tmp/provenance-results.json experiments/provenance-check/results.json
```

[程式](provenance.py)、[結果](results.json)，兩次重跑一致。正常接受；資料更動、父資料重算摘要但舊子版本、缺父項、缺來源版本、缺審查、無核准、循環等7個不一致拒絕。刻意偽造但欄位完整的權利字串仍通過，故此機械檢查不能單獨依賴。詳[來源追溯知識](../../knowledge/ai-engineering/artifact-provenance.md)。

另以真 Git archive、Python zipfile/zipapp 比較提交、語意成員與封裝bytes：[重現程式](reproducible-artifacts.py)、[結果](reproducible-artifacts-results.json)。原始碼核對及限制見[正式知識](../../knowledge/ai-engineering/artifact-provenance.md)。
