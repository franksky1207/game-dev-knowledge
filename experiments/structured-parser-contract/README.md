# 結構資料解析邊界與schema驗證的不同職責

2027-01-03，既有Python3.12.16、PyYAML6.0.3、jsonschema4.26.0及stdlib json/tomllib。全為短合成配置文字，未下載外部資料或執行不可信程式。執行 python run.py [結果路徑]，預設results.json；兩次位元一致。

- JSON與YAML的同名cap=1000後cap=10，預設解析保留10且schema驗證成功；JSON逸出同名鍵也相同。提前保留pair並檢查可拒絕。
- PyYAML safe_load 的yes→布林、00123→83、日期→date值；yes/true兩個mapping鍵也可能成為同一布林鍵。字串引用加上schema可拒絕不符型別。
- Python預設JSON可讀NaN及1e9999轉inf；parse_constant只處理字面extension，額外有限float檢查才攔截大指數轉換。
- 9組明確不被此資料profile允許的輸入均拒絕：重複JSON（一般/逸出/巢狀）、NaN、極大指數、重複YAML、不同詞映為同型鍵、merge key及重複TOML。有效正例通過。

此原型的YAML loader仍採PyYAML scalar resolver，並非YAML1.2或完整嚴格parser；只展示共同鍵合約，並未完整防止所有alias/cycle/resource、所有非有限YAML值、數值精度、字串正規化或輸入安全。真產品另定安全限制及每欄業務型別。
