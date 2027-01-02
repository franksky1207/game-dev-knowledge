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

## 隔離實證：同一命令、顯式執行與復原

[自製創作工具](../../experiments/command-workflow/README.md) 以2個合成圖形、可見 toolbar、searchable command dialog、Ctrl+K、群組復原／重做為樣本，實測桌機1280×900、390×844、844×390，三輪各12個記錄狀態，無 JS error。

- toolbar 右移與 command palette 右移都調同一 handler、各生一次歷史；方向鍵預覽、ESC 取消皆不寫資料。 
- 對齊兩物件是一個歷史步；undo 還原完整對齊前座標、redo 還原對齊後，新的合法編輯清掉先前 redo。
- 模擬較慢「刪除」查詢後立即改「移動」，晚查詢被 generation 檢查丟棄，候選只剩目前命令。
- 模擬其他來源改變資料版本後，過期 command ticket 拒絕；上一筆 undo 的資料前提不同亦拒絕，沒有覆蓋其他來源結果。

此為單一記憶體演示，查詢用簡單文字 includes，不測檢索排名；故障與外部改動為人工注入，不是多頁或多人真實同步，undo 比對座標快照也不代表已建成通用 transaction 或資料合併。未做實際 IME、真人首次探索及快捷鍵學習時間。介面是否應加入命令搜尋，必須看真正功能規模、熟練者頻率與操作價值，不能只因研究了 VS Code 就強制所有遊戲有命令面板。

關聯：[首次體驗、可發現性](first-time-experience.md)｜[自適應多面板](adaptive-pane-architecture.md)｜[焦點連續性](interaction-continuity.md)。
