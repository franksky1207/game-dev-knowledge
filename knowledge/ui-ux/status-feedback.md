# 動態狀態、進度與低干擾可及回饋

適用於長時間下載、搜尋、儲存、批次作業、遊戲獎勵、連線更新及其他非同步互動。狀態告知不是每次變動都強制聚焦、讀出或播放聲效。

## 狀態與互動分流

2027-01-03 查閱 [WCAG 2.2 4.1.3 狀態訊息](https://www.w3.org/WAI/WCAG22/Understanding/status-messages)、[ARIA22 status 技術](https://www.w3.org/WAI/WCAG22/Techniques/aria/ARIA22.html)、[ARIA25 進度技術](https://www.w3.org/WAI/WCAG22/Techniques/aria/ARIA25)、[WAI-ARIA 1.2 Recommendation](https://www.w3.org/TR/wai-aria-1.2/)。W3C文件授權[說明](https://www.w3.org/copyright/document-license/)；引用標準及技術方法、自行歸納，未複製原文。WCAG 是網站可及性標準，參考講解與技術頁面會更新，不等同產品整體合規。

- 靜態狀態與最新數值應始終可重新找到，不因通知短暫消失而失去重要資訊；例如進度、實際完成數、待驗證狀態、錯誤原因與重試方式。名稱、單位、分母與 indeterminate（未知進度）等語意應反映真實資料，而非以百分比假裝知道完成時間。
- 一般動作結果、等待或可稍後閱讀的動態更新，可使用已建立的 role=status（預設 polite、atomic）。不要搶焦點或將完整介面變成 live region。進度原生 progress 或 progressbar 的數值語意本身不是 live notification；仍需狀態訊息讓不在進度控制上的人知悉有意義的變化。
- 重大且需要即時注意的錯誤才用 alert（assertive）；文字通知不是對話框，不把互動按鈕藏進純 alert，也不要求所有一般錯誤立即打斷。需要使用者選擇且阻礙操作的流程另按模態合約處理。
- 多個有關 DOM 更新可用 aria-busy 標記短暫組裝／更新過程，完成後解除；不能一直 busy 讓所有變更都無法察覺。ARIA 不保證實際助讀器發聲順序，不應以設定 attribute 就宣稱已被讀出。

## 自行推導：三個輸出通道共用同一狀態

(1) 逐次更新的精確視覺及可查數值（如已驗證容量、檔案數、百分比）。
(2) 低干擾狀態訊息依階段、具有意義的進度里程碑、完成或中斷事件發送，避免大量重複更新；條件可依等待長度、活動及使用者設定調節，不硬性每25%才通知。
(3) 必須即時處理的問題才使用 urgent 通道，完整原因與恢復操作持續存在，不只出現一次 toast。

三通道均由同一權威狀態及版本/操作世代投影，不因延遲回呼或舊活動通知誤報新活動已完成。相同文字可能來自不同合法操作，抑制重複需結合操作 ID、事件 ID 及語意，不能全域永遠封鎖曾出現的訊息。重要的開始、階段轉換（如下載100%後驗證仍未完成）、完成、錯誤及取消不能被節流吞掉；低頻精確進度仍可主動查閱。視覺動畫、音訊與 AT 通道可分別配置，但都不能漏掉真正結果。遊戲的小型連續事件宜成組匯報，重要事件例如危險或獎勵依玩家操作需要評估。

## 隔離實驗：減少不必要的 live-region 寫入

[程式、條件與原始資料](../../experiments/status-channel/README.md) 使用自製進度事件0–100、合法失敗與過期回呼。Chromium Accessibility.getFullAXTree 確認 progressbar 值31、status polite、alert assertive、備註輸入仍聚焦。每次更新通知共104次（首段101次），里程碑策略8次（首段5次）；兩者最終真實數值與錯誤一致，舊世代無寫入。僅比較 DOM通知寫入密度及最終 AX 語意；非發聲次數、真人可用性、端到端助讀器或裝置耗時實驗。實際驗收需在不同瀏覽器、語音輸出及真實 AT 觀察確切結果、打斷程度及能否查閱細節。

關聯：[焦點連續性與事件所有權](interaction-continuity.md)｜[Game Feel回饋強度](../animation-game-feel/feedback-intensity.md)｜[資源版本一致性](../performance-resources/web-release-cache-consistency.md)。
