# 長歷史壓縮、資料身分與離線舊事件

原創單權威、分世代、有序actor命令序列的記憶體模型，非CRDT、真同步或資料庫。node compress.mjs，結果[JSON](results.json)。

- 刪除a後，若簡化為無tombstone並對離線舊修改使用upsert，a復活；有明確刪除/身份契約的set拒絕目標失效。
- 同一actor先收到sequence2，不得直接把high-water設2；必須等待gap，1完成再2才能維持預期意圖順序。
- 壓縮舊receipt內容但保留已消費的連續watermark，再來相同序列不重做；原確切意圖/結果已無法聲稱，回覆「已處理序列，完整收據已壓縮」而非偽造成功。
- 世代切換拒絕舊排隊create，保留原草稿候選；模擬使用者明確承接為新世代、新ID後合法保留。即使用新世代票據，試圖重用舊ID仍拒絕。這只是顯式世代政策，不表示舊正式交易可以在改世代後無條件重新提交。
- 收據存在且intent hash不同，同一actor+序列拒絕；收據刪後watermark只能拒絕再次寫入，不能辨別是否原payload。

以上為5組小型反例，固定原創資料，不涉及真正CRDT tombstone GC、同步協定、跨裝置、權限、儲存壓力或持久事務。世代重建時的ID與權威序列需與正式備份/恢復/外部副作用一起裁決，不能用此模型當通用解法。

正式知識：[離線同步及業務不變條件](../../knowledge/data-reliability/local-first-and-convergence.md)。
