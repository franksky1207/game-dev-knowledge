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

### 長時作業的控制權交接與儲存／進度真值

下載、匯入、備份、離線同步等介面，先提供可理解的狀態機而非單一百分比。區分等待、下載/處理、暫停、驗證、完成、失敗、清除及更新；進入門禁必須依權威完成及有效版本，而不是進度條滿了或請求返回。必要且具真實恢復能力的操作才提供，失敗應交代可重用成果、恢復手段與是否仍能安全使用舊版本。資源驗證、版本鎖、實際刪除界線另見[資源版本及快取一致性](../performance-resources/web-release-cache-consistency.md)。

- 可重用已驗證邏輯資源、實際下載本次網路量、已驗證檔案數、實際儲存使用、解碼記憶體、版本與完整性是不同量綱；內容去重、多版本保留、部分中斷及瀏覽器記錄開銷更不能混為同一 MB。只在真正量測時呈現實際儲存值；若掃描過昂貴，低頻快照可標「上次檢查」並註明時間，正在量測／未有讀值顯示未知，而非以0冒充真值。可用進度應即時根據權威已完成資料更新，不因調整測量頻率而失真。
- 切換作業狀態時按鍵可能被隱藏或替換。使用鍵盤觸發開始後，若開始從 DOM 可互動集合移除，將焦點移至明確、可操作的暫停／進度；暫停後移至繼續；清除確認預設保留資料，取消後回到原清除入口，成功後返回合法起點。若背景工作完成時使用者正在編輯或讀其他區，不搶焦點，以狀態通知交流；避免未確認就將焦點放到破壞性按鈕。若可維持同一穩定控制 ID 且語意明確更佳，勿為每次 progress render 重建按鈕。
- 清除下載的範圍、保留資料及下一步先描述，特別是會再次增加資料流量或影響其他正在使用的頁面。確認不是安全證明，底層仍須驗證操作權、版本及其他存活頁面隔離；過期世代的進度或錯誤回呼不可在清除、重新開始或其他工作接管後寫入新狀態。
- 可及性驗收可在鍵盤使用者觸發、普通指標、背景更新、切換焦點、重試、取消、模態及跨頁資源使用時，對照真實 domain phase、progress、舊回呼及 focus。正式資源安全另外驗證實際資料（包括物理儲存、網路、版本與真孤立資料），不可用 UI 代理欄位代替。

[小型隔離 Chromium 測試](../../experiments/long-operation-focus/README.md)：相同開始／暫停、背景完成、確認保留及清除流程。只是隱藏控制的方案使開始、暫停、確認清除後焦點都落 BODY；有條件焦點交接策略各落暫停／繼續／開始，背景完成兩者都保留備註輸入。取消確認都回清除入口。過期世代的合成進度99被拒，合法新作業25、確認完成100。僅焦點及狀態邏輯隔離測試，沒有真正下載／儲存，storedSnapshot=0為刻意示例不代表實際物理容量，更不表示任何正式產品有該缺陷。

### 成熟通知器：React Aria 與延遲掛載的生命週期

2027-01-03 透過唯讀 GitHub 檔案取得 [React Spectrum 5b5b089cd856dbf76a2b893fb75a588fb381838c LiveAnnouncer.tsx](https://github.com/adobe/react-spectrum/blob/5b5b089cd856dbf76a2b893fb75a588fb381838c/packages/react-aria/src/live-announcer/LiveAnnouncer.tsx)，檔案 blob SHA 90637487aa16f9448226f0df1b7f9d28e1fb4dde，Apache-2.0（檔案原始碼授權首段）。同一版本的 [焦點與事件研究](interaction-continuity.md) 已查授權。未安裝、執行或複製外部程式。

- [L26–53](https://github.com/adobe/react-spectrum/blob/5b5b089cd856dbf76a2b893fb75a588fb381838c/packages/react-aria/src/live-announcer/LiveAnnouncer.tsx#L26-L53) 首次建立 global announcer 後會延遲100ms才加入訊息，註解指出 Safari 太快掛入時曾不穩定，測試模式則跳過等待。這是該框架的觀察與相容策略，非所有瀏覽器應強制等待100ms，也不應用延遲完成通知掩蓋其餘同步問題。
- [L83–122](https://github.com/adobe/react-spectrum/blob/5b5b089cd856dbf76a2b893fb75a588fb381838c/packages/react-aria/src/live-announcer/LiveAnnouncer.tsx#L83-L122) 直接建獨立 visually-hidden DOM 根節點，polite/assertive 各一個 role=log，aria-relevant additions。隱藏視覺不能等同 display:none 或 aria-hidden（否則訊息可能不可及）。[L132–166](https://github.com/adobe/react-spectrum/blob/5b5b089cd856dbf76a2b893fb75a588fb381838c/packages/react-aria/src/live-announcer/LiveAnnouncer.tsx#L132-L166) 新增訊息子節點，支援文字與 aria-labelledby引用，逾時移除；清除一類／全部日誌採 replaceChildren（支援 Trusted Types 情境）。短生命通知與可重新讀取的持久狀態仍分開。
- [L56–73](https://github.com/adobe/react-spectrum/blob/5b5b089cd856dbf76a2b893fb75a588fb381838c/packages/react-aria/src/live-announcer/LiveAnnouncer.tsx#L56-L73) 提供 clear/destroy。專案[歷史討論 #4915](https://github.com/adobe/react-spectrum/discussions/4915) 記錄獨立 DOM 通知器在測試間殘留；處理掛載、解除與測試隔離是必要設計，不將該歷史問題視為現版全部未修正。另 [#8328](https://github.com/adobe/react-spectrum/issues/8328) 記錄表單輸入有焦點時動態錯誤未必可靠發聲，正是必須分開驗證 DOM、AX 及實際 AT 的原因。

由此衍生的**應用層**契約：若通知需要等待 DOM attach，在等待前捕獲業務 owner 或世代，離場、清除或重新建立後核對；僅確認目前有某個 announcer 已接到 DOM 不等於舊訊息仍合法。例如來源 A 提交通知、暫未掛入，來源切換 B，若晚回呼只依現用容器寫入，可能將 A 的完成誤報給 B。框架的全域通用公告有正當跨頁用途，不應把所有通知都綁死場景；有意義的跨場景事件需明確登記持續 owner，而非場景解除一律取消。

[自製 Chromium 反例](../../experiments/announcement-owner/README.md)：延遲30ms後只確認目前容器已掛入，舊及新兩則都出現在同一新 log 中；capture owner＋世代核對只留下新公告，皆未移走原焦點。未執行 React Aria 本身，不將抽象反例稱作該固定版 bug；未做真人 AT 發聲。採用通用公告器前仍應依產品情境確定優先級、老化、已讀及世代隔離。

## 錯誤回復的定位目標，是看懂問題再完成修正

2027-01-03 實讀 [GOV.UK Error message](https://design-system.service.gov.uk/components/error-message/) 與 [Error summary](https://design-system.service.gov.uk/components/error-summary/) 官方設計與原碼。該指引區分真正可修正的欄位錯誤與服務故障／資格不符，並要求保留已輸入資料。前者需指出問題及修法；後者不應將使用者正確欄位標紅、叫他重填。錯誤摘要對多欄表單有價值，簡單單欄且可原位理解則不宜增加視窗或重複打斷。提交後有明確錯誤才轉移注意；背景即時檢查不宜任意搶焦點。

實讀 [GOV.UK Frontend固定62070ee7343e6b35f3cca7d8bc3524a12fa6219a 的 error-summary.mjs L45–149](https://github.com/alphagov/govuk-frontend/blob/62070ee7343e6b35f3cca7d8bc3524a12fa6219a/packages/govuk-frontend/src/govuk/components/error-summary/error-summary.mjs#L45-L149)，[MIT授權](https://github.com/alphagov/govuk-frontend/blob/62070ee7343e6b35f3cca7d8bc3524a12fa6219a/LICENSE.txt)。重點：摘要跳連結時先找最相關題目legend/label並捲動，而非直接捲入input、使其上方文字無法閱讀；接著聚焦input避免第二次捲動。radio/checkbox採相關legend，其他欄位須考量題幹離input是否太遠；原碼甚至以視口一半為判斷以減少難以看到input／軟鍵盤遮擋的問題。這不是任何產品都用一半當硬上限；輸入位置、真實視口、標籤、重要錯誤提示皆須驗。

[小型真瀏覽器原型](../../experiments/error-context-navigation/README.md) 三視口兩組（390×844、844×390、1280×900），原生fragment雖已正確focus input、草稿「數」也沒丟失，卻將其置於top=0、被52px header整個遮住，label及error均在上方不可見。先捲題目label到安全區，再focus input且preventScroll後，三視口的問題、錯誤及input全部可見。實際查看844×390的改良前後截圖：原版點摘要只看到空白及較細焦點框，改良版可直接閱讀並修正。這不是GOV.UK套件實跑、所有CSS方案比較或AT/真機軟鍵盤認證。對超長題幹、可摺疊段落、虛擬化或分頁，先確保合法目標掛載及可讀，再移動焦點，並應允許再返回摘要；不能只測activeElement或scrollTop。
