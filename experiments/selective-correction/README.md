# 選擇性復原及結構化校正的交易邊界

原創同步記憶體模型（不是外部CRDT、非正式產品）。core.mjs共用欄位revision與穩定物件ID；執行 node selective-correction.mjs 重現六組 [結果](results.json)。全部合成資料，「其他作者」操作只是刻意安排的外來變更，沒有真正跨裝置通訊。

- A校正、B分數修改後，直接覆蓋舊快照會丟B；選擇性復原只回A欄位且保留B。
- 物件重排仍按ID回復，次序不變。已刪除目標不自動復活。
- 相同欄位被改到另一值又改回原值（ABA）：比較值會放行，但revision已變，拒絕舊復原。
- A/B同一群組，一欄衝突則全組不變；是否允許分拆部分復原需明確業務裁決。
- Redo是上次undo所產生新收據的反向操作，而非盲目重放舊狀態。後續同欄新改動會阻止過期Redo。

另用同一core建立[真 Chromium 操作試驗](correction-ui.cjs)：390×844 viewport，實際點「確認校正」「其他人修改 B 分數」「其他人重排項目」「復原上一筆校正」，A還原、B分數10、排序C/B/A均保留；再點重做、復原、兩列校正、B名稱外來修改、復原，顯示「未復原，其他作者已修改 B 名稱；所有資料保持不變」，兩列未部分覆蓋，0 JS error。[實際結果](correction-ui.results.json)。控制項只為研究fixture，不是正式協作UI或業務資料顯示規格。

使用現有合法 Playwright/Chromium：CHROME_EXECUTABLE=/path/to/chromium node correction-ui.cjs，可設 PLAYWRIGHT_MODULE 指向已安裝模組，末參數指定結果檔。localhost server與獨立瀏覽器finally關閉。未測真人閱讀、正式產品、CRDT、真正多客戶端並行、跨頁持久化；實際權威需要把核對及所有寫入置同一交易，revision或作者origin需可信，不能拿fixture中的全域nextRev模擬多主資料庫。

關聯正式知識：[操作入口與可撤銷創作](../../knowledge/ui-ux/action-discovery-and-reversibility.md)。

## 可重複資料清理配方 vs 一次性校正

同一實驗目錄另有 node batch-recipe.mjs（[數據](batch-results.json)），獨立的5筆虛構數值／缺席狀態資料。保留空白→null、明確缺席→absent、0→數字0、無法合法解析的字串79x→保持原樣並列invalid；Number('')為0、parseInt('79x')為79的寬鬆轉型會誤認。按具名欄位與明確單位檢查，接受預覽所選合法列後，重跑無新增轉型；不同單位同欄名、重複ID、預覽後插列/重排、選取非法列皆拒絕。新排序重新預覽後仍以ID校正正確列，非以原列號。只用JSON.stringify的整個fixture hash綁定預覽，並不證明實際canonicalization或多人身份、合法交易、完整外部數據清理；預覽物件是可信記憶體中的合成產物，正式執行需要權威重新計算或核對不可竄改票據，不能接受呼叫者任意改動其效果列。
