# 真瀏覽器備份下載、外部檔案讀回及乾淨儲存區復原

原創localhost fixture，2個IDB object store（document、receipt）共享revision，無真實資料。使用Chromium151/Playwright既有環境；執行 `CHROME_EXECUTABLE=/path/to/chromium node web-origin-recovery.cjs`，可設 PLAYWRIGHT_MODULE 指向既有模組及末參數指定JSON結果。瀏覽器/server/finally及自行建立的temp檔案皆關閉清理。實際[結果](web-origin-recovery.results.json)。

- 兩個頁面：一次讀取revision1 document，另一頁確認原子提交revision2 document+receipt；再讀receipt成為revision2，混合快照即使重新產生正確checksum仍拒絕（revision不一致）。
- 同一跨store只讀交易取得快照，等待完成後用實際Blob download，Playwright下載事件與saveAs將207byte原始檔保存到browser context以外暫存目錄。關閉來源context並建立全新context，document及receipt確實都不存在。
- 真正file input選取錯誤檔，原hash不符，無有效待匯入且原資料不變；合法檔預覽確認後，在首store寫入後刻意abort，兩store回復空值。合法重試完成、實際重新載入讀回document及receipt都為revision2。
- 已確認預覽時revision2；另一頁合法更新至revision3；以預覽時revision2當預期條件的restore拒絕，revision3完整保留。

本測試模擬來源資料全失後的可攜檔 restoration，而不是實際瀏覽器eviction、真OS磁碟已滿或斷電。來源context釋放不代表真實私人瀏覽器storage清除。測試用資料版本及receipt不等於正式業務，範例可以把revision2匯入空資料庫，在真有進度的應用須另立不可復用writer epoch與明確恢復分支，本文不提供正式匯入函式。只測小型純JSON，未處理大量資產、保密、檔案系統實體durability、手機下載UI、Safari或真實遠端備份。

主題：[Web本機資料的可恢復性](../../knowledge/data-reliability/web-origin-recovery.md)。
