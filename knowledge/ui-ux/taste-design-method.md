# Taste Skill：以需求、設計品味、實際操作和證據改善介面

## 來源及證據

- [原始儲存庫](https://github.com/Leonxlnx/taste-skill)，2027-01-01 實際讀取 main 快照 [033b4aa63209158a6a8dd90c8a20bc2e782efbca](https://github.com/Leonxlnx/taste-skill/tree/033b4aa63209158a6a8dd90c8a20bc2e782efbca)，plugin.json 宣告 v2.6.0，[LICENSE](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/LICENSE) 為 MIT（Copyright 2026 Leonxlnx）。若複製程式實質部分保留著作權告示；範例圖片、字型、第三方素材仍須個別查證。
- **原始碼確認**：讀取主技能、文案技能、設計方法、畫面與操作檢查、動態、效能及 gate 的實際程式。原本目標是網站、作品集、產品頁及工作型 dashboard，不是遊戲介面標準。未安裝或執行其 scripts、hooks，未取得它在遊戲內的隔離實測或正式導入證據。

## 可轉換為遊戲開發的三層準則

| 層次 | 指引 |
|---|---|
| Design principles | 尊重遊戲世界觀、語言、身份、行為規格及已完成素材；一個畫面的視覺重心清楚，重要行動靠近其結果。共用字體、間距、互動狀態、數值表現，局部差異服務內容而不是追求形式不重複。用自然語言辨識操作，不虛構效果或已完成成果。 |
| Project goals | 玩家能辨識所在位置、可做什麼、目前狀態、下一步、結果及返回方法；必要資源、條件、價格及限制在對應操作附近。手機不以不合理縮字、隱藏主要操作或橫向溢出維持桌機構圖。版面不得破壞合法遊戲流程、存檔及正式數值。 |
| Empirical research | 選實際主要玩家路徑，前後以同資料及裝置條件操作、截圖及量測，檢查畫面中段／結果／返回、快速連點、重試、焦點及觸控，從可證明的缺陷出發。保留版本、條件、結果與未測項目，不用自動化分數取代可玩性及使用者實際裁決。 |

## 原始碼索引及借鏡

| 檔案 | 實際機制 |
|---|---|
| [skills/taste-skill/SKILL.md](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/SKILL.md)、[skills/taste-copywriting/SKILL.md](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-copywriting/SKILL.md) | 設計先尊重已給需求，主要動作清楚、文字實際、控制靠近結果、快速實玩和手機／鍵盤檢查。文案應表示真實狀態及原因，給下一步，資訊與可操作元件相鄰。 |
| [skills/taste-skill/references/system.md](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/references/system.md)、同目錄 interactions.md／writing.md／compose.md | 統一間距、排版、色彩及互動，處理標籤與控制關係、行動與結果、可讀性。強調真正目標與正確內容，而非堆疊裝飾。 |
| [scripts/style.mjs L364–435](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/scripts/style.mjs#L364) | 先依網站 kind、brief、media 等篩候選，依 seed、歷史及構圖差異排序，再記錄已選方案。可借鏡選擇方法，不以抽樣取代已成立的遊戲設計。 |
| [scripts/look.mjs L44–78、218–285](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/scripts/look.mjs#L44)、[scripts/lib/look-task.mjs L14–67](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/scripts/lib/look-task.mjs#L14) | localhost/可信 HTML、CDP 真瀏覽器截圖及裝置模擬；有限 JSON 操作語言（1–24步，至少1個可見檢查點），目標須露在視口且可命中，請求與操作有安全限制，不是通用不可信網頁 sandbox。 |
| [scripts/screen-checks.mjs L435–599、691–832](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/scripts/screen-checks.mjs#L435)、[scripts/consistency.mjs L2008 起](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/scripts/consistency.mjs#L2008) | 量測標籤距離、對比、遮擋、裁切、畫面空白、導覽、多寬度版面與溢出；適合發現可讀性及操作問題，不能直接為藝術構圖或 Canvas 內容評分。 |
| [scripts/motion-lint.mjs L57、156、275 起](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/scripts/motion-lint.mjs#L57)、[scripts/copy-lint.mjs L832 起](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/scripts/copy-lint.mjs#L832) | 靜態讀取 CSS/JS 動態（布局屬性動畫、transition all、缺 reduced-motion 等），文案掃描英文／德文詞句。語言及動畫須依遊戲契約正確解釋。 |

## 遊戲介面實務

- **首頁**：身份與開始／繼續等真正主要行動，不必經過大量行銷式段落；設定及存檔管理有一致入口。正式遊戲與工程試玩需有不同資訊密度、明示用途。
- **探索**：地圖、人物、目的地及入口是主體；重要額度和追蹤資訊容易找到、不遮主要操作。返回、重設視角及空間定位清楚；環境裝飾不得擋角色或指引。地圖造景的合理空白不是空洞網頁。
- **任務／養成**：先目標、當前狀態和下一步，再完整要求、獎勵、詳細資料；預覽是預覽，權威成功及結算另有確切結果。錯誤解釋何事未完成、是否扣除資源及可採取的下一步；不增加無成本的多餘確認。
- **商店、館舍、收藏**：商品預覽與價格、已擁有狀態、交易行動並存；取消、分類、搜尋及返回保留位置，避免誤買或隱藏需求。
- **劇情／紀事錄**：文字與美術彼此不遮，閱讀進度及返回清楚；保留遊戲必要敘事與動畫，不被網站段落規則強制截斷。
- **戰鬥及競賽**：生命、目標、重要事件與結算最容易定位；工程參數、強制結果不是玩家控制。動態用來表現已發生事件，減少動態僅減少裝飾，不能修改正式時鐘、結果或技能時序。

## 驗收與限制

參考桌機1280×900或1440×900、手機390×844及橫向844×390，必要時320×720和 breakpoint 邊界。實際確認完整互動、回饋、焦點與進度，不只 DOM 是否存在；一般文字可用 4.5:1、關鍵控制及焦點3:1 作為初始對比參考，同時檢查色弱辨識、視覺遮擋、長文本及資源失敗。對 Canvas 或遮罩主體須看片或實玩。清楚區分模擬、真機、自動測試及實際使用者體驗。

不直接導入外部網站的八區塊、行銷 hero、固定中性色比例、禁紫色、巨型標題、英文／德文用字規則、捲動高潮或強制自動 gate。熟悉的遊戲控制、美術、必要的分類、階級色、HUD 與合理內容密度具有獨立價值。效能參考[效能與資源](../performance-resources/procedural-vfx-ui.md#程序化特效與介面效能)，工程採納規則見[AI開發工程](../ai-engineering/third-party-tools.md#第三方技能與設計工具的採納)。


## 先探索與比較，再選定方向精修

平行原型是降低過早固著的設計方法，不等於平行工作線數量越多越好。2027-01-03 查閱下列真人研究原文，僅提煉方法及證據，未重製圖樣或進行本庫人因實驗。

- Dow 等，[Parallel Prototyping（TOCHI 2010，DOI 10.1145/1879831.1879836，作者全文）](https://www.cs.cmu.edu/~spdow/files/PrototypingParallel-TOCHI10.pdf)（§3–7）：33名受試者各做5張網路廣告原型再做最終版本，時間與回饋量相同；比較每張完成即評論，與先做3張、一起評論、再做2張再評論。後者的方案差異、專業評價及點擊率較高；但前5天曝光接近時是44/79800對26/79658，之後平台會依表現調整曝光，所以總點擊不能直接作相同條件比較。廣告的專業評價亦不能由CTR替代，該研究部分最高點擊廣告的專業排序很低。另30人補充研究支持有針對性的評論優於亂給評論；未證明每種設計、專業團隊或必要的安全驗收都應延後回饋。
- Dow 等，[Prototyping Dynamics（CHI 2011，DOI 10.1145/1978942.1979359，作者全文）](https://hci.stanford.edu/publications/2011/PrototypingDynamics/PrototypingDynamics-CHI2011.pdf)：84人、42組兩人比較「做並分享3張」「做3張只分享自選最佳」「只做並分享1張」，個別設計及討論時間相同。分享多方案組在評論品質、發散及綜合結果上較佳；廣告主觀評價平均3.89/7，另兩組3.63、3.71，但不表示差異必然在每位設計者出現。分享多份未定案方向與單人多做但只展示得意作品，是不同協作工作法。
- Tohidi 等，[Getting the Right Design and the Design Right（CHI 2006，作者全文）](https://ron.taglab.ca/papers/D55.pdf)：48名受試者，比較只見一種家用溫控紙原型與以平衡順序體驗三種功能相同、呈現不同的原型。三組呈現中的兩種整體評分顯著低於獨立呈現；也更願意提出批評，但提出實質改良建議的數量沒有顯著增加。其[後續 User Sketches（NordiCHI 2006，作者全文）](https://www.billbuxton.com/UserSketches.pdf)讓原48人快速畫理想版本（平均3.9分鐘），取得新的組合與較具體的構想。後者是前一研究的延伸，不是又一組獨立受試者的重現。

自行整合：探索階段可在相同目標、資料、正式限制下，以低成本做數種真正不同的資訊結構、操作及構圖，而非只換色。把每份方案的優勢、不足與尚未實現項目並列，而不是用一份精修美術與一份粗糙線框比較。先讓測試者自行完成同等玩家目的，避免提示自己偏好的方案；比較受影響畫面、實際操作、誤解及回復，依次序與熟悉效應標示限制。因測試者未必是設計者，不強迫其提出解法；可邀其畫草圖、指出哪種情境不順、如何安排理想操作。無需為了多方案而引入假功能或改正式權威。當已確認是單一布局缺陷、相容性問題或有清楚證據的交易錯誤，直接精修和定點回歸，避免重開大規模發散。成果的真正判準是相同目標下的玩家價值及證據，見[體驗研究](../player-experience/experience-evidence.md)。
