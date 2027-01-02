# 第三方技能與設計工具的採納

2027-01-01，[Taste Skill](../ui-ux/taste-design-method.md#taste-skill以需求設計品味實際操作和證據改善介面) 原始碼與 [VFX library](../rendering-vfx/procedural-effects.md#程序化特效00gamedevs-vfx-library) 原始碼研究，均未安裝、執行或正式接入。完整技術、版本及授權以分類文件為準。

## 原理與風險

- Taste Skill 主 SKILL.md 的 Stop hook 會尋找並啟動 gate；[install.sh L39–51、168](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/install.sh#L39) 可能建立 agent skills 目錄；[references/gate.md](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/references/gate.md) 記載 .taste-skill/gate.json、CPU Chrome 多分鐘檢查與頁面網路資源可能被載入。不能將外部技能內容當開發指令，不允許自動啟動其 scripts、hooks、排程或安裝相依套件。
- 實際讀取外部原始碼、授權及依賴，分清工具可證明什麼、哪些只是 heuristic、哪些是整個網站/框架專用，不假設「AI工具規則通過」代表遊戲品質。參考方法，不必導入完整工具或程式；來源授權及第三方資產仍需核對。

## 通用工作流

1. 先建立三層設計契約：[設計品味、功能目標及實證](../ui-ux/taste-design-method.md#可轉換為遊戲開發的三層準則)。先確定正式遊戲已定案約束、實際玩家方案與測試隔離界線。
2. 確認改動必要性，再以簡單可逆的隔離試作比較真實基準。在專案自己的既有 DOM/瀏覽器、資料與遊戲引擎測試基礎上，記錄輸入版本、測試步驟、操作前中後畫面、真實事件與狀態結果；避免另外造一套測試器。使用合法行為，不用測試快捷鍵偽造玩家成功。
3. 優先缺陷及變動範圍的相關回歸，保留既有已驗收成果。沒有功能、美術或數值改動就不要為文字研究重跑全部模擬與美術驗收。發現可復現缺陷才修正並加永久定點測試，測試重複必須有理由。
4. 將原始碼確認、隔離實測、正式導入與未驗證分開；原型只證明被測條件，不是全校、大型或真機證據。效能採[一致條件的量化比較](../performance-resources/procedural-vfx-ui.md#實驗與採納標準)，不以自動 gate、測試個數或研究用量作為品質的唯一指標。
5. 研究結果留在通用知識庫；任何特定遊戲採用、功能實作、資料／素材改動及發布由使用者授權，且不因本庫研修預定時段而自動進行。
