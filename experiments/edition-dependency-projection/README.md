# 富數學教材：課本版/教師版的傳遞依賴及修訂一致性

Python標準庫，python check.py > results.json。原創假想題、題圖SVG、教師解答及生成暫存，使用合成識別字串（非真實答案或個資）。輸出角色根節點的閉包，檢查作用域、ID、事實修訂及payload SHA；實際記憶體ZIP輸出／解碼回讀。故意把解答標記放入SVG描述後重新計算digest，證明分類與hash通過不保證內容本身適合學生。驗證拒絕跨作用域間接依賴、循環、缺檔、不一致hash、同ID新版引用舊圖及錯ID。

[程式](check.py)｜[結果](results.json)｜[文件結構化知識](../../knowledge/document-publishing/structured-document-conversion.md)
