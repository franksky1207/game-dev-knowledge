# 功能可發現性、命令入口與可撤銷創作操作

## 不是把功能全部放進畫面，也不是把功能全部藏進搜尋

一個介面有首次學習、低頻功能探索與熟練者反覆工作的不同需求。遊戲、網站、編輯器、行政及研究工具若把可操作功能全部平鋪，主體可能被控制淹沒；若只靠搜尋、長按或快捷鍵，初次使用者不知道有何功能與如何描述其意圖。

以使用者任務與風險決定入口：

- 常用且下一步明確的動作靠近相關內容，清楚的文字／圖示、原因及結果，無須先搜尋。遊戲中的高頻、情境性、沉浸操作尤其應自然可找到；命令列表不是所有自主探索的替代。
- 較少用的功能有具名、合理的分組與可查閱層級；第一次出現可有精簡說明，提供可返回、可試錯的範圍。
- 大型創作工具的命令搜尋、快捷鍵可縮短熟練路徑，但搜尋不必是唯一方法。首次開啟可提示可用類別或常用功能；近期用過、目前情境可用及相似命令應有區別，不把「建議可能相關」顯示成已執行、已確認操作。
- 重要動作的語意應統一，讓 toolbar、選單、context、快捷鍵與命令入口调用同一 authority。停用原因、必要選擇、是否會改資料、等待期間狀態不應依不同入口漂移。快捷操作不應無條件搶走正常文字輸入、既有 OS／瀏覽器操作，或因 IME 組字中 Enter 就觸發執行。

## 成熟產品：VS Code 命令／Quick Access 架構

[官方使用說明](https://code.visualstudio.com/docs/editing/getting-started/userinterface) 與 [Command Palette UX 指引](https://code.visualstudio.com/api/ux-guidelines/command-palette) 強調可找到的命令名稱、適當快捷鍵與情境入口；[鍵盤快捷鍵](https://code.visualstudio.com/docs/configure/keybindings)另支持按上下文的 when 條件。[歷史產品測試議題 #172050](https://github.com/microsoft/vscode/issues/172050) 記錄設計目標：首次的 Commonly Used 指引不應干擾既有使用者與操作記憶。這是產品設計／測試紀錄，不是獨立真人效益研究。

2027-01-02 實際讀取 [microsoft/vscode 3d82c900](https://github.com/microsoft/vscode/tree/3d82c900b387d9694f7bdc6ebda7218fb334b910)，開源儲存庫 MIT 授權，正式 VS Code 二進位、擴充、服務另有條款；本庫未安裝或執行 VS Code 外部程式。

- [actions.ts L831–854](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/platform/actions/common/actions.ts#L831-L854) 由 Action 實際註冊 command ID、處理函式，再配置選單與命令入口；重複 ID 不允許。讓各入口共享執行而非複製行為。
- [commands.ts L74–126](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/platform/commands/common/commands.ts#L74-L126) command 註冊時支援參數約束與 alias；[workbench commandsQuickAccess.ts L226–262](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/workbench/contrib/quickaccess/browser/commandsQuickAccess.ts#L226-L262) 從目前 editor context 取得 enabled commands，只產生命令描述和類別，避免每次查詢建立大量實際 action。系統資料與 command ID 不等同使用者看見的在地化標籤。
- [platform commandsQuickAccess.ts L91–145、L147–235](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/platform/quickinput/browser/commandsQuickAccess.ts#L91-L145) 同時處理 label、alias 及相同文字的命令區別；[L147–235](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/platform/quickinput/browser/commandsQuickAccess.ts#L147-L235) 將最近、常用、相似結果等區分，不單靠一種分數決定呈現。本篇不重新評估檢索排序演算法。
- [pickerQuickAccess.ts L155–270](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/platform/quickinput/browser/pickerQuickAccess.ts#L155-L270) 每輪查詢先取消上一輪 token，fast picks 與 slow picks 可合併並在晚結果套用前核對取消狀態，以降低閃爍、避免過期結果覆蓋。高頻互動不必等待全量索引或網路查詢才能展開。

## 可逆操作與危險操作不是相同合約

[Apple HIG Design Principles](https://developer.apple.com/design/human-interface-guidelines/design-principles) 將可逆與容易回到上一狀態視為鼓勵探索的方法。借鏡專業創作工具的原則不是取消所有確認，而是讓不同操作成本匹配不同保護：

| 行為性質 | 介面契約 |
|---|---|
| 單純查看、切換 tab、預覽 | 不改正式資料、不記錄為資料異動、不增加無意義確認。 |
| 可逆且低風險的本地創作操作 | 直接做，提供清楚的結果與最近操作復原；相同意圖的多步變動並成一次合理記錄。 |
| 會影響他人、永久提交、付費或不可逆狀態變化 | 顯示實際代價、對象、結果與是否可復原；正式權威需重新驗證，必要時預覽／確認，不能以「以後可 Undo」捏造不存在的保障。 |
| 已過期或會衝突的 Undo | 說明無法安全復原及可採替代。多人、跨資源、交易、伺服器與外部通知都不能簡單回寫舊快照覆蓋新資料。 |

成熟工具的細節可從 VS Code [undoRedo.ts L17–70、L149–174](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/platform/undoRedo/common/undoRedo.ts#L17-L70) 看出：區分 resource/workspace undo-redo element、影響資源、確認要求與群組／來源；[L149–174](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/platform/undoRedo/common/undoRedo.ts#L149-L174) 壓入新的 history element 會清除 redo，亦可以標記失效。實際 [undoRedoService.ts L432–452](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/platform/undoRedo/common/undoRedoService.ts#L432-L452) 捕捉資源 edit stack 版本，跨檔案 undo 前檢查 [L853–897](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/platform/undoRedo/common/undoRedoService.ts#L853-L897) 是否各項資源的最後操作一致、是否已有 undo/redo 在運行及版本是否變動。[L1032–1055、L1090–1127](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/platform/undoRedo/common/undoRedoService.ts#L1032-L1055) 依 groupOrder 進行多步逆序，並於不同來源或指定確認條件時提示。這不構成通用跨資源原子交易保證；是在特定編輯器的可逆操作生命週期管理。

## 自行歸納：意圖、預覽與正式變更的最小契約

穩定的 command ID 與詳細／在地化名稱，註冊實際 authority handler；呈現入口可依裝置重排，但命令身份及前提一致。執行前核對目前資料版本、選擇／文件 ID、權威與可用性；預覽與候選高亮不能偷偷消耗或寫入。確認發出唯一操作時才交換意圖與正式命令。晚到查詢使用 cancellation/generation fencing，不能使目前錯誤的候選被執行。重試與去重涉及權威時另設交易、持久化與 idempotency 規則，不由 UI 自行保證。

同一個使用者意圖可能牽涉多個底層步驟（例如對齊多個物件、套用樣式到一組物件）；Undo 以完整使用者意圖分組，不讓使用者撤銷底層每一像素變更。每項操作應能清楚說明動作及對象，不靠內部 ID 文案。若新操作後的 undo 無法保證不影響其他已改動資料，拒絕或採符合產品設計的補償／合併提示。UI 不能因「資料目前看似相同」就假裝已檢查真正版本與寫入；跨資料源需要明確的版本／來源／鎖定合約。

### 結構化資料：選擇性復原不應以整個文件的版本拒絕所有合法操作

對專業文字、表格、圖層、結構資料、AI批次校正等編輯器，Undo 的意圖常是「取消我剛才改的這一組」，而不是「把整份文件和其他作者全部退回過去」。除非業務明確要求全文件恢復，先記錄可辨識的結構ID、每個預期值及版本／寫入因果、反向操作；非相關欄位、次序及其他人的變更應保留。相同欄位若已被另一作者改動，即使最終值與當時相同（ABA），也不能憑字面相等認定可安全覆蓋。以欄位或動作依賴的最小有效 scope 判斷，而非全域改版即一律拒絕；跨欄位公式、階段遷移、唯一ID或權威守恆等需擴大 scope。已刪除物件、不同語義新版欄位或復原會重新發動外部行為時，不能把它們當成普通文字操作。

**成熟實碼（2027-01-03唯讀核對，未安裝／執行套件）：** [ProseMirror history 1.5.0](https://github.com/ProseMirror/prosemirror-history/tree/445409bc99c88550c2312f5610829ecb25105a5f)、[MIT](https://github.com/ProseMirror/prosemirror-history/blob/445409bc99c88550c2312f5610829ecb25105a5f/LICENSE) 的 [src/history.ts](https://github.com/ProseMirror/prosemirror-history/blob/445409bc99c88550c2312f5610829ecb25105a5f/src/history.ts) 以 done/undone Branch 保存 invert step、position map與 selection bookmark；addTransform 依當步文件產生逆操作，popEvent 用映射更新舊逆操作的位置後試套用，不能套用的步驟不直接寫回舊全文。addToHistory:false 的非歷史變更仍用 addMaps 保留映射；collab rebase 另有 rebased，快速相鄰編輯分組、closeHistory可斷組、branch compress保存有限歷史。原始 [test/test-history.ts](https://github.com/ProseMirror/prosemirror-history/blob/445409bc99c88550c2312f5610829ecb25105a5f/test/test-history.ts)含非history插入、替換及刪除對undo的定點案例。其位置重映射及可跳過失效step語義不等同商業交易的全組成功承諾。另 [Yjs 固定預發行程式](https://github.com/yjs/yjs/blob/6f37fde1837f6c6957df155b640165abf00ea456/src/utils/UndoManager.js) (14.0.0-rc.31, MIT，見[離線同步原碼版本](../data-reliability/local-first-and-convergence.md)) 以scope、trackedOrigins、captureTimeout、stopCapturing區分來源及群組，支援stack-item事件；不能把應用任意origin metadata視為安全授權。兩個案例的歷史深度、分組時間配置是實作品質選擇，不是玩家或編輯器須採的固定值。

**自主校正契約：** 預覽顯示來源、舊值／修訂值、受影響物件及範圍；接受校正才產生正式變更收據，一組不可分割修改先核對全部條件、再於同一權威transaction寫入。若有同欄衝突，以明確提示保留現在狀態，允許使用者重新比較資料、選擇合併或新修訂，而不是靜默執行其餘欄位。重做應檢查上次復原的新收據，不再使用先前已過期的寫入票據。可逆局部編輯不須每次增加無意義確認；跨業務權威的實質改變另遵守[版本遷移](../data-reliability/schema-evolution-and-migration.md)、[快照及恢復契約](../data-reliability/web-origin-recovery.md)。歷史收據可保存意圖與來源線索供追查，但不應保存不必要私人草稿或推定AI校正必對；仍須實證資料及作者評估。

[原創選擇性校正模型與實際瀏覽器操作](../../experiments/selective-correction/README.md)：6組同步資料案例檢查非重疊復原、重排、ABA、群組衝突、刪除及redo過期；額外在390×844真Chromium點擊校正、獨立B分數修改＋重排、復原，A還原、B與新順序保留；兩列校正中B其後被改，單次復原提示受影響B名稱且兩列保持不變。這是自編模型與真畫面操作，不是ProseMirror/Yjs執行驗證、正式協作演算法、真人UX或跨頁交易驗收。

#### 一次性人工校正與可重放清理配方的差異

[OpenRefine 3.10-SNAPSHOT 固定0236f91](https://github.com/OpenRefine/OpenRefine/tree/0236f9106bfceec143d0f0769b8cbd4391046af3)（[BSD-3-Clause](https://github.com/OpenRefine/OpenRefine/blob/0236f9106bfceec143d0f0769b8cbd4391046af3/LICENSE.txt)，2027-01-03唯讀，非建議正式版本）[ApplyOperationsCommand.java L89–144](https://github.com/OpenRefine/OpenRefine/blob/0236f9106bfceec143d0f0769b8cbd4391046af3/main/src/com/google/refine/commands/history/ApplyOperationsCommand.java#L89-L144)先驗配方、依明確對應重新命名欄位、避免內部欄位撞名、檢查必要與新增欄位，然後依序佇列操作並區分仍pending；這不代表執行期每步均成功或全配方原子rollback。[MassEditOperation.java](https://github.com/OpenRefine/OpenRefine/blob/0236f9106bfceec143d0f0769b8cbd4391046af3/main/src/com/google/refine/operations/cell/MassEditOperation.java)定義表達式、fromBlank、fromError及to值，另有欄位依賴與改名重寫機制。[官方 Undo/Redo 與歷史提取](https://openrefine.org/docs/manual/running)、[匯出文件](https://openrefine.org/docs/manual/exporting)說明原專案保留操作歷史，可選擇提取/重用適當操作，清理結果與可能保留原值及歷史的project archive應區分用途。未安裝或執行OpenRefine。

對資料清理與AI校正，建議分開儲存可重用、帶型別單位／適用條件的規則，以及僅適用已確認資料ID的人工修正。相同列號與欄位名稱並不能證明是同一資料或同一單位；先確認欄位語義、資料身分、缺失與錯誤狀態、重複值及實際影響範圍。預覽除before/after，也應列「已符合」「可修正」「保留缺失／特殊狀態」「需人工檢查」，允許正確的合法子集合；正式權威資料不應把不明值自動改為0或為配方通過直接丟棄。提交前重檢預覽版本及資格，若業務規則依整個資料集，採保守全資料fingerprint或有效依賴驗證；純獨立列改動可用上一段較細scope避免無謂拒絕，但須重新確認實際欄位／列是否仍合法。專案歷史或配方也可能包含原始值、私密資料及操作證據；即使畫面內容已清理也不能把含歷史之備份當已匿名資料。

[同一校正隔離實驗的配方模型](../../experiments/selective-correction/README.md#可重複資料清理配方-vs-一次性校正)5筆虛構值：空欄保留為缺失null、明確缺席保留、0保留為0、42類正確字串轉型、79x等非法字串留待確認；寬鬆Number/parseInt會把空值誤轉0、79x誤轉79。重跑已合法轉型的資料沒有新增轉型，同名不同單位、重複ID、預覽後插列/重排及錯誤列選取均拒絕；重新預覽重排資料仍命中穩定ID。這是原創小型確定性模型，不是全域資料清理、正式學生成績或可上線的匯入權威。

#### 三方比較：保留目前、接納修訂或重新校正

[VS Code 官方 Merge Editor](https://code.visualstudio.com/docs/sourcecontrol/merge-conflicts)同時展示目前、傳入及合併結果，必要時回查base及未解決數。實讀 [VS Code 固定3d82c900](https://github.com/microsoft/vscode/tree/3d82c900b387d9694f7bdc6ebda7218fb334b910)、MIT，[mergeEditorModel.ts](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/workbench/contrib/mergeEditor/browser/model/mergeEditorModel.ts#L53-L147)由base至兩來源的diff導出修改範圍與未處理數；[L211–277](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/workbench/contrib/mergeEditor/browser/model/mergeEditorModel.ts#L211-L277) reset明確區分單側、相同變更及雙側不同（後者回base、unhandled）。[modifiedBaseRange.ts](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/workbench/contrib/mergeEditor/browser/model/modifiedBaseRange.ts#L69-L176) 判斷可組合範圍、嘗試細粒度合成、追蹤實際接納狀態。原碼唯讀查閱，未安裝／執行VS Code。成熟文字合併流程可借鏡但不能視其文字無衝突即代表結構資料符合業務約束。

結構化修訂若有可靠共同祖先：某欄位只一方變更可保留，雙方成為相同值可辨識為已達成而非重複改動，雙方不同則明示原始／目前／建議，不擅自覆蓋使用者目前成果。對於取消作者原有操作、同值ABA、刪除/復活或安全規則，不能把一般狀態值相等當成作者因果等價。合併無直接文字衝突也可能破壞跨欄位、關聯、唯一ID或資料守恆，需要按業務驗證。真 Git 2.56.1 的 [merge-file -p](https://git-scm.com/docs/git-merge-file)隔離實例：同一行JSON各改不同欄位仍報文字衝突（exit1），反之兩行min/max各自合法改動，合併exit0卻得到min=8/max=5（非法）。應依結構的語義依賴選較精準比較層，而非靠行號、欄位差異數量或文字merge結果保證合法。

與[跨版本引用](../ai-engineering/artifact-provenance.md)一起應用時，文件title、路徑、排列是可變表示；若穩定文件/段落身份和原內容證據仍有效，可驗證後繼續操作，不能任意綁死於舊行號。若來源內容已變而文字仍唯一匹配，顯示是重定位候選，更新比較後由使用者確認；候選有歧義、錯文件、來源已刪除時禁止直接套用。已選過的建議綁定當前來源、目標及全部合法依賴版本，提交前重新核對，在新改動出現時保持目前資料，更新預覽並明確要求重新比較，不能重用過期radio決策。呈現其他可安全變更的實際範圍/值，未解決的正式群組不得靜默部分寫入。成功後才保留正式決策收據，必要欄位、前後值、來源及預期/新revision；匯出目前結果不附不必要的完整歷史，另在適當授權下提供可稽核備份。

[原創三方校正實證](../../experiments/structured-review/README.md)7組合成結構及真正git文字合併正反例；真Chromium 390×844及1280×900各執行比較→選建議→模擬後續編輯→拒絕陳舊選擇，資料不變、清除舊選取、顯示最新原文→明確選擇保留目前文字→同批另一項合法備註上限10→12完成，外來補註保留，兩視口0 JS錯誤及0橫向溢出。模型以可信記憶體內票據及同步提交呈現，不是正式CRDT、真多人、持久化、真人UX、VS Code實境或實機驗收；正式產品需相同事務內驗證所有依賴與授權再提交，不以fixture代替。

### 多工作線宣告式合併：欄位管理責任與覆寫權限

不同工作者長期維護同一份資料、文件投影、資源設定的不同區域時，只用整份JSON覆寫、最新版本勝出或整物件revision衝突，可能造成無意義的相互覆蓋／反覆重試。除了前述選擇性回復及JSON Patch先決條件，可考慮為每個可獨立管理的欄位／具名集合記錄管理者與其明確意圖。這適用於有穩定欄位schema且存在長期、有限責任分工的宣告式配置，不必為每個短期編輯、單使用者表單或所有文件導入複雜欄級權威。

[Kubernetes 1.35 Server-Side Apply](https://v1-35.docs.kubernetes.io/docs/reference/using-api/server-side-apply/)提供成熟對照：某管理者apply的內容不是整物件快照，而是其要管理的欄位；欄值已由其他管理者且試圖改變時產生衝突，相同值可以共同管理，放棄共有欄位管理權不會立即刪除其值。某管理者先前有聲明、此次省略且無他人繼續管理的欄位可能刪除或回到預設，故「省略」不是一律不修改；update則屬不同運作契約、不因managed-field衝突必然失敗。[API概念](https://kubernetes.io/docs/reference/using-api/api-concepts/)另提供resourceVersion先決條件偵測失去更新，欄級管理與讀取版本不是替代手段。

2027-01-03實讀 [structured-merge-diff v6.4.2 固定15d0754](https://github.com/kubernetes-sigs/structured-merge-diff/tree/15d075473efece0367330fd20a7cc2aad2eeb998) ([Apache-2.0](https://github.com/kubernetes-sigs/structured-merge-diff/blob/15d075473efece0367330fd20a7cc2aad2eeb998/LICENSE))：[merge/update.go L131–157](https://github.com/kubernetes-sigs/structured-merge-diff/blob/15d075473efece0367330fd20a7cc2aad2eeb998/merge/update.go#L131-L157)以修改／新增欄位和他人管理集合交集建立衝突，非force且有衝突則拒絕，強制時更新其他管理集合；[L209–279](https://github.com/kubernetes-sigs/structured-merge-diff/blob/15d075473efece0367330fd20a7cc2aad2eeb998/merge/update.go#L209-L279)合併typed value、計算此次field set、依前次責任prune並補回仍有人管理的欄位。官方schema另區分整體atomic list/map/struct、關鍵欄位辨識的associative list及granular欄；從atomic改至granular時無法自然推回細欄管理責任，需另定遷移。

可借鑑的最小工作流：主協調者明定可管理範圍與欄位粒度、穩定集合ID、目前管理者及合法轉交契約；明確區分單次partial修改（省略=沒有意圖）與完整的管理責任聲明（省略=可能放棄之前管理）。發生同欄不同值時保留目前值並呈現衝突來源，允許接受目前值、放棄責任或經授權逐欄轉交；不能把force當通用排除衝突模式。共享管理需要維護身份與作用域，管理者識別只是一種責任證據，不是安全認證、寫入授權或對外行動的同意。整組變更仍須經權威版本、跨欄不變式、存檔及必要稽核驗證；不同欄互不衝突不代表組合一定合法。原工作已退役時可按明確範圍清理責任記錄，但不無條件刪除共用內容。此次只做固定原始碼和官方契約研究，未運行Kubernetes／structured-merge-diff、未聲稱上述輕量原則等同完整實作。與[版本與遷移](../data-reliability/schema-evolution-and-migration.md)及[原子命令](../data-reliability/atomic-command-persistence.md)互補。

## 創作畫布、時間軸與數值控制：吸附是操作幫手，不是資料限制

成熟畫布實作 [Excalidraw snapping.ts](https://github.com/excalidraw/excalidraw/blob/master/packages/excalidraw/snapping.ts)（2027-01-03唯讀 master，未固定版本、未執行套件）及 [tldraw 官方 snapping 說明](https://tldraw.dev/sdk-features/snapping) 均採螢幕閾值換算畫布座標（距離8 CSS px／縮放倍數），由候選點、邊線、間距等決定校正量，再呈現實際對齊指示。此為來源實作與設計例，不預設8px適用所有裝置；CSS px也不是裝置實體像素或固定毫米。縮放0.5/1/2時，8 CSS px 對應場景16/8/4單位，讓操控距離不因畫布縮放而失衡。

傳統磁吸會突然移動物件，並使對齊線附近的合法位置無法直接拖到。Baudisch 等 [Snap-and-go（CHI 2005）](https://patrickbaudisch.com/publications/2005-Baudisch-CHI05-SnapAndGo.pdf) 改為到達對齊線後短暫停住，增加相對滑鼠移動空間，而不吞掉鄰近輸出值。Fernquist 等 [Oh Snap（UBC，2011研究論文）](https://www.cs.ubc.ca/labs/imager/tr/2011/OhSnap/ohsnap.pdf) 發現相對裝置的黏滯作法移植直接觸控後，跨越多條線會令指尖與物件偏差累積；改用先停止、再加速追上指尖的非對稱速度曲線，原作者真人實驗對特定平移／旋轉對齊任務有改善。無法宣稱所有現代手機、畫布或時間軸同樣有效。若對齊後立即跳回手指也會失去可精確停在鄰近位置的優點。引用原始研究與概念，不重發圖文。

自編一維小算例（非真人或外部套件測試）：輸入0～100整數，對齊線20/40/60。固定8單位吸引最近線使101種整數輸出中48種無法達到；跨線後停4單位再等速移動，相對位置偏差累積12，輸入100只到88。每條線採停4、再以1.5倍速度在8輸入單位追上，最大偏差4，終點100恢復原映射。追上曲線於0～4的相對輸入輸出0、4～12輸出1.5×(輸入−4)、之後回正常，僅證連續一維非重疊區域的性質；整數取樣仍可能略過部分輸出。兩個吸附線0／6、游標2.9／3.1交替60筆，無狀態挑最近線切換59次；外離門檻8的暫鎖沒有切換，但相鄰密集線可能造成不易轉移，須允許退出。後三種比較均是原創數學模型，不是任何來源演算法的完整實作或人類成效。

實務上自始點的合法 raw intent 計算候選及校正，避免將上次吸附位置再當此次原始位移造成累積漂移；貼齊指示只對應實際採用的校正，不因兩條候選近似就顯示兩個矛盾結果。滑鼠、觸控筆、直接觸控可採不同輔助，明示吸附關閉或暫停選擇，另保留數值輸入、鍵盤微調及精確對齊工具作可及性替代；鍵盤方式需能抵達同一業務合法值。對時間軸，幀格或拍子若只是建議，不應限制合法的細時間差；若是媒體格式必須整幀等真正硬限制，應獨立宣告。拖曳期間顯示暫態，放開後才將同一合法意圖送入歷史；取消則回原資料，不把每次吸附越界記成一個Undo。驗收需包含近線但不對齊、密集候選、邊界、取消、縮放旋轉、鍵盤與觸控的真正操作，不能只確認精確對齊成功率。

## 隔離實證：同一命令、顯式執行與復原

[自製創作工具](../../experiments/command-workflow/README.md) 以2個合成圖形、可見 toolbar、searchable command dialog、Ctrl+K、群組復原／重做為樣本，實測桌機1280×900、390×844、844×390，三輪各12個記錄狀態，無 JS error。

- toolbar 右移與 command palette 右移都調同一 handler、各生一次歷史；方向鍵預覽、ESC 取消皆不寫資料。
- 對齊兩物件是一個歷史步；undo 還原完整對齊前座標、redo 還原對齊後，新的合法編輯清掉先前 redo。
- 模擬較慢「刪除」查詢後立即改「移動」，晚查詢被 generation 檢查丟棄，候選只剩目前命令。
- 模擬其他來源改變資料版本後，過期 command ticket 拒絕；上一筆 undo 的資料前提不同亦拒絕，沒有覆蓋其他來源結果。

此為單一記憶體演示，查詢用簡單文字 includes，不測檢索排名；故障與外部改動為人工注入，不是多頁或多人真實同步，undo 比對座標快照也不代表已建成通用 transaction 或資料合併。未做實際 IME、真人首次探索及快捷鍵學習時間。介面是否應加入命令搜尋，必須看真正功能規模、熟練者頻率與操作價值，不能只因研究了 VS Code 就強制所有遊戲有命令面板。

關聯：[首次體驗、可發現性](first-time-experience.md)｜[自適應多面板](adaptive-pane-architecture.md)｜[焦點連續性](interaction-continuity.md)。

對共享來源、實例及批次創作的非破壞性變更，見[批次套用及繼承影響](../document-publishing/interactive-document-state.md#非破壞性創作批次套用與繼承影響)。
