# 結構化文檔的 DOCX／HTML 往返驗證

2027-01-02 原創合成繁中Markdown（包含自訂ID、內外連結、行內／區塊數學、腳注、巢狀列表、表格、字面程式碼及自製8×8雙色PNG），只使用本機既有 Pandoc3.1.11.1 和 Python 標準函式庫，僅在暫存目錄轉換、沒有開啟外部網址、不含使用者實際內容。轉換後實際讀取DOCX OOXML package，並將兩格式再次解析成AST比較主要結構及參照。

```sh
python3 experiments/document-roundtrip/document-roundtrip.py > /tmp/document-roundtrip.json
cmp /tmp/document-roundtrip.json experiments/document-roundtrip/document-roundtrip.results.json
```

[程式](document-roundtrip.py)、[完整結果](document-roundtrip.results.json)兩次重跑一致。DOCX 11類節點計數一致，XML中有1表、2 OfficeMath、脚註及媒體、內部hyperlink bookmark驗證無缺漏；但讀回AST後自訂ID改為自動生成中文名，原連結未改，故再用該AST輸出可能失去參照。HTML的title及footnote重新解析為標題、清單和連結，結構計數有差異而不是直接宣稱原註解已完全消失。

這是可重現結構驗證，不是真正Word版面、無障礙閱讀器、多語PDF、萬頁文檔或任何正式產品測試。[結構化文件知識](../../knowledge/document-publishing/structured-document-conversion.md)。
