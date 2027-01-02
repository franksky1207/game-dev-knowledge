# 三方結構修訂：隔離選擇、來源目標、業務約束與實際使用者確認

原創同步模型，兩個文字block和虛構 min/max 值，沒有實際文件、學生資料、Git專案寫入、網路或正式功能。執行 node test.mjs，[結果](results.json)。模型另在自建暫存檔上執行現有 Git 2.56.1 merge-file -p，純 stdout、沒有儲存庫／分支／提交。

| 實驗 | 結果 |
|---|---|
| 同 document/block ID，重命名、路徑與次序改變 | 內容及block revision未變，重驗後正確定位；另一段相同詞不受影響 |
| 插字後唯一候選 | 不自動提交，明確確認；確認前再編輯，即使仍有原文字也拒絕過期preview，重新確認後保留新增文字 |
| 原block內同詞重複、複製成另一document ID | 證據歧義或錯文件，拒絕自動覆寫 |
| 同block不同欄位 | 不互相覆蓋，保留現況文字並接納建議max |
| 同欄位有衝突、同批另有合法項目 | 未解決前整組不寫入；試圖提交舊preview因另一block已變拒絕，重新預覽後明確選擇保留現況，合法項仍提交 |
| min/max不同欄但聯合不合法 | 兩者各自合法，不變條件失敗，拒絕整個合併 |
| 實際 Git merge-file compact JSON 兩欄改動 | 狀態1、同一行文字衝突；結構化欄位可以合法合併 |
| 實際 Git merge-file 分行 min/max | 狀態0，生成min=8/max=5，文字無衝突但業務不變條件違反 |

提交成功才產生audit，記錄明確選擇、實際欄位before/after、來源、預期及最終revision；無解決或已過期的操作不產生成功audit。把正式輸出projection與完整歷史/決策projection分開的合成字串檢查亦通過。本測試不代表正式授權、資料保密或跨分頁交易；來源對應、祖先及preview物件是在本程式中可信建構，正式應用應重新檢查不可被竄改的票據/身分/權限與全部業務約束，並於同一事務中提交。

## 真正瀏覽器校正操作

以同一core建原創三方比較UI；執行 CHROME_EXECUTABLE=/path/to/chromium node review-ui.cjs（PLAYWRIGHT_MODULE可指定已備模組），[結果](review-ui.results.json)。390×844與1280×900兩視口各一輪。實際開預覽→核對原始／目前／建議文字及另一項「備註上限10→12」→未選定前禁止套用→選建議→隔離控制模擬另一作者補註→點舊套用→資料完全不變、明確通知需比較、先前選擇清空、顯示最新內容→選擇保留目前文字→合法備註改動仍提交，補註保留。兩視口0 JS錯誤、0外部橫向溢出。實際瀏覽器操作是對合成UI/同一記憶體模型，並未實測真多人、真人易用性、持久化、VS Code或正式資料合併。手機模擬非真機。

正式知識：[選擇性復原及校正](../../knowledge/ui-ux/action-discovery-and-reversibility.md)、[來源可追溯](../../knowledge/ai-engineering/artifact-provenance.md)。
