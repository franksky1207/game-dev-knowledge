# CSV、XLSX型別與精確資料的讀回驗證

現有 openpyxl3.1.5、pandas2.2.3 真讀寫，Python標準庫CSV及XML。執行 python check.py > results.json 及 python typed-export.py > typed-results.json。所有資料及試算表皆自創、記憶體中產生，不含真實個資、不開Excel或執行公式、不安裝工具。

[14個XLSX cell及CSV比對](results.json)：

- 把19位代碼作number，即使number_format='@'，寫入XML為n、數值1.234567890123457e+18，讀回不等於原始1234567890123456789；真正text保留完整19字元。數字123套00000仍讀回數字123而非字串00123。
- 精確decimal 0.1234567890123456789經numeric寫入讀回0.1234567890123457；原文text保持。真正數學運算需求須另外選擇可接受的精度，不能把所有資料轉文字再宣稱Excel可運算。
- 明確空文字的cell XML仍見inlineStr但無文字，missing cell無XML項，openpyxl兩者讀回均None；0仍0、NA text仍NA。
- 作者公式=1+2 vs 同字面純文在讀回及XML型別不同。真正公式在生成檔無快取計算值，data_only=True得到None，不能判定結果錯、缺資料或0；純文字保持。
- 1900系統59、60是不同raw serial，但同為Python 1900-02-28 datetime；2027-01-03在Windows1900、Mac1904序號相差1462。這是openpyxl實際解析與轉碼，非Excel顯示畫面。史料日期可能需要保留raw serial/epoch，不默默更正。
- 標準CSV丟失None與空字串差異，pandas預設把00123轉123、文字NA讀成缺失。dtype=str/keep_default_na=False保留文本，但不能恢復已丟的空值語義；需要來源狀態欄或明示契約。

[第二輪6筆明確型別往返與5反例](typed-results.json)：id/kind/raw分離，明確缺失、缺席、空文字、一般文字、精確decimal字串；真CSV與XLSX分別讀回與來源逐值相同。numeric id、exact decimal轉numeric、unexpected公式拒絕；把id合理文字改掉或把空文字狀態改成missing仍能解析，但與來源不同，證明型別合法和原內容完整不是一回事。對每個欄位的資料用途和版本須另行確認，不通用於任意Office格式、公式、圖表、巨集、外部連結、國際化顯示、真實手機／Excel/Safari。未執行公式；非資料洩漏或完整安全驗收。

正式知識：[結構化文件轉換與讀回](../../knowledge/document-publishing/structured-document-conversion.md)，安全公式與字面語義另見[安全匯入](../../knowledge/security-privacy/bounded-import-and-data-minimization.md)。

## 實際公式依賴與舊計算值

執行 python formula-dependencies.py > formula-results.json，[結果](formula-results.json)。

- 自創XLSX公式=SUM(B2:B3)，在隔離ZIP XML中故意把B2從1改成10、保留人工舊cache 3。真openpyxl data_only讀出3，公式仍相同；以已知合成式獨立核對10+2=12，揭示有效快取值可能過時。故障注入非真正Excel recalculation；不執行任何任意公式。
- 實際openpyxl insert_rows(2)移動原B2/B3及total B4→B5，但B5公式仍SUM(B2:B3)，舊range只含空白與r-a，已知總和1而非原兩筆3。根據穩定IDs找新列，重新生成SUM(B3:B4)，實際保存並讀回相同；Translator相對公式位移在這一簡單例也得到同式。不能泛化到任意公式引用、外部資料或真Office的列插入行為，實驗是openpyxl檔案操作。
