# JSON delta 路徑、前提與HTTP PATCH的原子結果

原創限定模型，僅對預先設計合成物件 path支持test/replace及JSON Merge Patch核心行為；不是完整規格parser、安全函式、外部套件或正式資料權威。執行 node check.mjs，結果[JSON](results.json)。

- 陣列A/B score同為50，重排後 /rows/0/score 的test 仍正確，卻會改到B；明確test目標ID可拒絕錯定位。
- 順序in-place先replace成功，再test失敗，前一改動已寫，雖整組失敗；以副本staging後丟棄錯誤候選，authority維持50。
- 格式合法的test/replace導致min>max，業務核對拒絕。staging完成後權威revision改變，提交拒絕保留新值。
- Merge Patch null刪欄無法表達「維持明確null」，陣列整體替換可失去另一列。不要套在此資料型別的局部並行校正。
- RFC6901路徑跳脫先~1再~0，~01解析為文字~1；fixture確實命中class/~ID屬性及~1字面欄位。

另執行 node http-atomic.mjs 真localhost HTTP伺服器和Node fetch。壞patch回422後實際GET完全不變；相同strong形狀本地revision ETag的兩PATCH同時送，只有一個200、另一412，history只有一筆；重新GET確認失敗那筆的目標／前提仍成立後再送，200且其他人已改動欄位保留。最終兩筆收據，兩欄61/71。[HTTP結果](http-results.json)。本試驗的原子性來自受控同步event-loop的stage/commit，不是真持久transaction、跨程序競爭、斷電、真實ETag cache或服務授權；不寓意所有HTTP失敗應自動重試。順序於並行本機可能反轉，應以狀態集合及最終資料確認，而非固定先後。伺服器finally關閉，不寫入正式網站或使用者資料。

正式知識：[命令、收據與可靠本機存檔](../../knowledge/data-reliability/atomic-command-persistence.md)。
