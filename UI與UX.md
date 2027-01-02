# UI與UX

研究範圍：介面、資訊層次、操作及設計驗收。

## Taste Skill：以需求、設計品味、實際操作和證據改善介面

### 來源及證據

- [原始儲存庫](https://github.com/Leonxlnx/taste-skill)，2027-01-01 實際讀取 main 快照 [033b4aa63209158a6a8dd90c8a20bc2e782efbca](https://github.com/Leonxlnx/taste-skill/tree/033b4aa63209158a6a8dd90c8a20bc2e782efbca)，plugin.json 宣告 v2.6.0，[LICENSE](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/LICENSE) 為 MIT（Copyright 2026 Leonxlnx）。若複製程式實質部分保留著作權告示；範例圖片、字型、第三方素材仍須個別查證。
- **原始碼確認**：讀取主技能、文案技能、設計方法、畫面與操作檢查、動態、效能及 gate 的實際程式。原本目標是網站、作品集、產品頁及工作型 dashboard，不是遊戲介面標準。未安裝或執行其 scripts、hooks，未取得它在遊戲內的隔離實測或正式導入證據。

### 可轉換為遊戲開發的三層準則

| 層次 | 指引 |
|---|---|
| Design principles | 尊重遊戲世界觀、語言、身份、行為規格及已完成素材；一個畫面的視覺重心清楚，重要行動靠近其結果。共用字體、間距、互動狀態、數值表現，局部差異服務內容而不是追求形式不重複。用自然語言辨識操作，不虛構效果或已完成成果。 |
| Project goals | 玩家能辨識所在位置、可做什麼、目前狀態、下一步、結果及返回方法；必要資源、條件、價格及限制在對應操作附近。手機不以不合理縮字、隱藏主要操作或橫向溢出維持桌機構圖。版面不得破壞合法遊戲流程、存檔及正式數值。 |
| Empirical research | 選實際主要玩家路徑，前後以同資料及裝置條件操作、截圖及量測，檢查畫面中段／結果／返回、快速連點、重試、焦點及觸控，從可證明的缺陷出發。保留版本、條件、結果與未測項目，不用自動化分數取代可玩性及使用者實際裁決。 |

### 原始碼索引及借鏡

| 檔案 | 實際機制 |
|---|---|
| [skills/taste-skill/SKILL.md](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/SKILL.md)、[skills/taste-copywriting/SKILL.md](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-copywriting/SKILL.md) | 設計先尊重已給需求，主要動作清楚、文字實際、控制靠近結果、快速實玩和手機／鍵盤檢查。文案應表示真實狀態及原因，給下一步，資訊與可操作元件相鄰。 |
| [skills/taste-skill/references/system.md](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/references/system.md)、同目錄 interactions.md／writing.md／compose.md | 統一間距、排版、色彩及互動，處理標籤與控制關係、行動與結果、可讀性。強調真正目標與正確內容，而非堆疊裝飾。 |
| [scripts/style.mjs L364–435](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/scripts/style.mjs#L364) | 先依網站 kind、brief、media 等篩候選，依 seed、歷史及構圖差異排序，再記錄已選方案。可借鏡選擇方法，不以抽樣取代已成立的遊戲設計。 |
| [scripts/look.mjs L44–78、218–285](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/scripts/look.mjs#L44)、[scripts/lib/look-task.mjs L14–67](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/scripts/lib/look-task.mjs#L14) | localhost/可信 HTML、CDP 真瀏覽器截圖及裝置模擬；有限 JSON 操作語言（1–24步，至少1個可見檢查點），目標須露在視口且可命中，請求與操作有安全限制，不是通用不可信網頁 sandbox。 |
| [scripts/screen-checks.mjs L435–599、691–832](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/scripts/screen-checks.mjs#L435)、[scripts/consistency.mjs L2008 起](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/scripts/consistency.mjs#L2008) | 量測標籤距離、對比、遮擋、裁切、畫面空白、導覽、多寬度版面與溢出；適合發現可讀性及操作問題，不能直接為藝術構圖或 Canvas 內容評分。 |
| [scripts/motion-lint.mjs L57、156、275 起](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/scripts/motion-lint.mjs#L57)、[scripts/copy-lint.mjs L832 起](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/scripts/copy-lint.mjs#L832) | 靜態讀取 CSS/JS 動態（布局屬性動畫、transition all、缺 reduced-motion 等），文案掃描英文／德文詞句。語言及動畫須依遊戲契約正確解釋。 |

### 遊戲介面實務

- **首頁**：身份與開始／繼續等真正主要行動，不必經過大量行銷式段落；設定及存檔管理有一致入口。正式遊戲與工程試玩需有不同資訊密度、明示用途。
- **探索**：地圖、人物、目的地及入口是主體；重要額度和追蹤資訊容易找到、不遮主要操作。返回、重設視角及空間定位清楚；環境裝飾不得擋角色或指引。地圖造景的合理空白不是空洞網頁。
- **任務／養成**：先目標、當前狀態和下一步，再完整要求、獎勵、詳細資料；預覽是預覽，權威成功及結算另有確切結果。錯誤解釋何事未完成、是否扣除資源及可採取的下一步；不增加無成本的多餘確認。
- **商店、館舍、收藏**：商品預覽與價格、已擁有狀態、交易行動並存；取消、分類、搜尋及返回保留位置，避免誤買或隱藏需求。
- **劇情／紀事錄**：文字與美術彼此不遮，閱讀進度及返回清楚；保留遊戲必要敘事與動畫，不被網站段落規則強制截斷。
- **戰鬥及競賽**：生命、目標、重要事件與結算最容易定位；工程參數、強制結果不是玩家控制。動態用來表現已發生事件，減少動態僅減少裝飾，不能修改正式時鐘、結果或技能時序。

### 驗收與限制

參考桌機1280×900或1440×900、手機390×844及橫向844×390，必要時320×720和 breakpoint 邊界。實際確認完整互動、回饋、焦點與進度，不只 DOM 是否存在；一般文字可用 4.5:1、關鍵控制及焦點3:1 作為初始對比參考，同時檢查色弱辨識、視覺遮擋、長文本及資源失敗。對 Canvas 或遮罩主體須看片或實玩。清楚區分模擬、真機、自動測試及實際使用者體驗。

不直接導入外部網站的八區塊、行銷 hero、固定中性色比例、禁紫色、巨型標題、英文／德文用字規則、捲動高潮或強制自動 gate。熟悉的遊戲控制、美術、必要的分類、階級色、HUD 與合理內容密度具有獨立價值。效能參考[效能與資源](效能與資源.md#程序化特效與介面效能)，工程採納規則見[AI開發工程](AI開發工程.md#第三方技能與設計工具的採納)。

## 遊戲視覺語言與場景主導介面的比較

2027-01-02 指定專題。結合成熟遊戲原開發者報告、官方可用性指引與本庫自編隔離實驗。未複製任何第三方遊戲素材，也未實際遊玩來源案例；以下原作畫面限已查閱的官方示意及設計稿，不冒稱全遊戲驗收。

### 成熟案例的設計取捨

| 來源及實際觀察 | 可重用方法／不宜照搬處 |
|---|---|
| [Riot Games：Spirit Blossom跨遊戲設計](https://www.riotgames.com/en/news/complementary-visual-design-in-spirit-blossom)，2020，親自查看[雲紋工序示意](https://www.riotgames.com/darkroom/630/9489c7ee2b4d1f6f8cbe3aef45ae92c1%3A0bc8d21417b1f120247de2e32601bcb8/clouds-ts-eh-01.png)與[LoR活動概念畫面](https://www.riotgames.com/darkroom/1120/03fe7f80a1f36eae9b05998688c642e5%3A3c842c969f8eeafade6daf65860878d7/events-ts-eh-01.png)。共同雲紋輪廓經線條、立體金屬邊及陰影成為LoR部件，活動稿用花景、前後層次、卡片獎勵與進度提示建立焦點，並有placeholder文字。 | 共用識別不等於共用每張框。先確立世界視覺母題、資訊優先級與材質分工，再依功能變體設計；可讓遊戲場景、裝備、活動有自身性格。卡片適合特定獎勵選擇，不必套遍探索／AVG／戰鬥。概念稿未證明正式版本的操作品質。 |
| [PlatinumGames：Anarchy Reigns UI](https://www.platinumgames.com/official-blog/article/9922)，2012-11-13。開發者先收斂分散HUD資料與風格，再用共同畫面板放進大量資料；親自查看[四種配置比較稿](https://www.platinumgames.co.jp/dev-max-anarchy/wp-content/uploads/sites/7/2012/05/img_03-1-1024x599.jpg)：多人列表、人物預覽、裝備選擇及倒數的不同布局，導覽列位置可預測。 | 設計「最忙時」的同畫面狀態板，再決定哪些資訊常駐、情境喚出、可放到詳情，不逐功能獨自增框。共用穩定操作位置而非強迫每種畫面同構；其多人科幻與標清TV背景不可直接用作手機奇幻RPG比例或字型標準。 |
| [Microsoft XAG 102](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102)、[XAG 112](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/112)、[XAG 114](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/114)，2027-01-02查閱官方遊戲可用性指引。對比指引給一般重要文字4.5:1、大字3:1、高對比7:1，混合背景用對比最低區域判斷；導覽和操作語境應同位置、同含意、可預知焦點及結果。 | 對比是閱讀可用性的候選檢查，不是藝術品味總分。普通資訊以字色對局部背景評估，實際查亮點、場景變化、長字／小字；查焦點與回退，行動名稱直接說明下一步及代價。設定、HUD、玩法各有合適資訊密度；不因此另加未授權操作或高對比功能。 |

來源皆為官方報告／指引；圖片保留原站連結，不下載入庫，不假定素材可重用或文章有程式授權。頁面無固定版本SHA時以標題、官方網址及查閱日追溯。

### 可重現隔離比較：局部襯底、全屏染色及穩定透明度

目標：同樣合法資訊位置、尺寸及字色，是否能保留更多美術畫面，同時避免亮色或移動背景使重要文字看不清。不是設計某個正式遊戲的最終配色。

[自編程式](experiments/hud-scrim.mjs)、[機讀數據](experiments/hud-scrim.results.json)、[Chromium實際渲染縮覽](experiments/hud-scrim.preview.jpg)。Node v24.24.0 兩次輸出逐字一致；六尺寸320×720、390×844、844×390、1024×360、1280×900、1440×900，三種合成背景（日夜中的暗場、明亮雪景、移動光源）各24幀，共432個場景視口幀。每幀兩個相同資訊區，各抽160個文字背後位置；每策略138,240點。以sRGB近似混色後相對亮度計算4.5:1門檻；前景暖白、襯底深藍黑、透明度以0、0.15、0.30、0.45、0.60、0.75、0.90、1候選級距。局部面積×透明度／畫面面積是**染色量代理**，不是美術評分、實體遮擋率或GPU成本。

| 比較方案 | 未達門檻位置／全部 | 最低對比 | 平均加權染色面積 | 資訊區透明度變化次數 |
|---|---:|---:|---:|---:|
| 無襯底 | 57,372／138,240 | 1.000 | 0% | 0 |
| 全屏固定75% | 0 | 7.202 | 75.000% | 0 |
| 只在資訊區固定75% | 0 | 7.202 | 12.575% | 0 |
| 只在資訊區逐幀最小合格級距 | 0 | 4.509 | 5.835% | 4 |
| 只在資訊區每場景／視口固定最小合格級距 | 0 | 4.509 | 6.088% | 0 |

**結論只對樣本成立：** 加權染色量固定局部較同透明度全屏少、而最差對比相同。在樣本中每場景預算選固定襯底，比逐幀自適應只多0.253個百分點染色代理、卻不需逐幀改透明度。暗場兩區可0、雪景兩區需0.75、移動光源依視口各區0～0.45（該固定測試的最小級距）；不宜讓每張畫面一律厚卡片或整屏變暗，也不宜為了透明而放棄必要文字閱讀。建議先做場景／狀態級局部襯底及必要高對比備援，再視真正畫面波動決定是否值得做即時光度分析。**不得將這些數字直接當成正式遊戲透明度或擅自修圖。**

證據：Headless Chromium 151.0.7922.34在1250×680輸出15張縮覽（來源畫面844×390，第18幀的不同襯底；數值標籤涵蓋各24幀）；已目視確認明亮背景裸字難辨、全屏染色降低場景亮度、局部襯底保留中央景物。縮覽可用 `node experiments/hud-scrim.mjs --svg > preview.svg` 重新產生，再以瀏覽器開啟；圖像是自編合成色塊而非遊戲資產。量化自樣本公式，未做Chrome實際字形像素採樣，縮覽顏色使用較粗格網，抗鋸齒、字體大小、半透明材質、FX、HDR／色彩管理、動態位置與透明度插值不在證明之內，最低值4.509的餘裕很小；正式候選須以真實圖片、明暗極限幀、角色及操作位置重新測量並保守留餘裕，量測前後截圖與裝置實玩；現未測GPU、FPS、真機或人類閱讀速度。

## 首次體驗、操作可發現性及內容閱讀

- [Andersen等，CHI 2012：The Impact of Tutorials on Games of Varying Complexity](https://grail.cs.washington.edu/projects/game-abtesting/chi2012/)（[原論文](https://grail.cs.washington.edu/wp-content/uploads/2015/08/andersen2012tio.pdf)；2027-01-02查閱）。三款不同複雜度遊戲、八種教學設計、45,000多名玩家。較複雜Foldit的情境內說明較有利（論文相較前置手冊的遊玩時間＋16%、進度＋40%），較簡單的Refraction及Hello Worlds無相同顯著效果。不是所有玩家都要長教學、也不證明所有提示都該省略；案例屬特定舊遊戲與研究條件。
- 將教學分為必須理解的當下行動、玩家可安全試錯的能力、低頻查閱及失誤後支援；首次互動先有清楚的短提示或可探索標示，下一行動相關時再揭露限制，保留可返回／查看說明，不擅改正式時間、消耗或難度。評估新手第一次完成目標是否要查外部資訊，資深重複路線是否仍被阻擋，提示有沒有干擾主畫面及引導錯誤行動。
- [XAG 112及114](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/112)提供玩家在不同畫面預知焦點、同類控制含意及行動結果的檢查。結合實際流程走查：從進入遊戲到任務開始、操作／錯誤、回退、復原、跨功能接續，記完成／失敗、實際操作數、無效操作、誤觸、必要切換、求助、離開及重新定位；區別正常遊戲行進時間、決策時間與UI等待。AI能找出可重現阻礙及對照表，不冒充人類新手的理解或趣味評分；玩家實測才裁決。
- 圖文問答：查[W3C WAI Complex Images](https://www.w3.org/WAI/tutorials/images/complex/)，圖表需可理解的等價資訊並維持資料關係。研究題目資料、圖像資源及必要替代描述分開、回答控制與題幹同屏或有清晰返回、長字換行、圖表可放大且不改答題狀態。聲明題目是考數據關係還是考視覺辨識；描述必要資訊而不直接洩漏推理答案。圖表標註大小、單位、顏色與圖例、正確資料關係、縮放時的可讀性均須檢查；對答案與內容品質另驗，視覺改良不自動擴充題型、給提示或延長既定時間。WAI是通用可及性方法，不是遊戲正式題庫、玩法分布或教學時機的裁決。
