# 開發、研究與創作知識庫

Long-term cross-domain knowledge base for development, research and creation

**最高定位：使用者長期、跨領域的開發、研究與創作知識庫。** 這是一個獨立、通用、長期自主發展的公開知識庫，著眼於使用者未來所有可能的開發、研究及創作工作，包括但不限於遊戲、網站、App、數位產品、AI應用、教育工具及其他領域。遊戲開發只是目前主要知識領域，不是永久研究範圍或唯一目的；儲存庫名稱 `game-dev-knowledge` 暫保留，不代表範圍限制。

不隸屬或依附任何特定遊戲、產品、專案、技術或AI工具。依知識價值、技術發展、研究缺口、通用性及長期應用潛力自主探索與擴展。個別專案（包括《萬道學園》）可提出指定研修需求，但不限制知識庫長期自主發展；正式專案改版仍由使用者另行裁決。

## 長期核心願景

**持續提升使用者整體開發、研究及創作能力的上限。** 理解、提煉及整合成熟跨域知識，實證比較方案、發現限制與突破機會，發展可應用及前瞻的解法；不僅能改善既有作品，更能從根本重新思考並支撐過往作品的重新設計、開發與未來尚未構想的作品。此為能力願景，不自動授權研究或重製既有產品。

真正成果在深度、廣度、正確性、整合、實證、創新與實際應用價值，而非規模或提交數。知識提煉、持續統整、合理拆合、精簡管理與現行／歷史分離的完整制度見[研修規則](management/研修規則.md#長期核心願景與能力建設)。

## 知識索引

**[完整分類與主題索引](knowledge/README.md)**：正式知識依領域、問題、方法及情境組織，目前已有以下內容。每個領域索引均列真正可查的內容與跨域關聯，不是僵化架構或預建空目錄。

目前可按需求探索：
- **互動與呈現**：[UI/UX](knowledge/ui-ux/README.md)、[美術](knowledge/art-direction/README.md)、[渲染](knowledge/rendering-vfx/README.md)、[動畫](knowledge/animation-game-feel/README.md)、[音訊](knowledge/audio-design/README.md)、[敘事](knowledge/narrative-interaction/README.md)。
- **系統、體驗及創作**：[遊戲系統與數學](knowledge/game-systems/README.md)、[通用數學方法](knowledge/mathematical-methods/README.md)、[玩家體驗](knowledge/player-experience/README.md)、[教育與學習](knowledge/education-learning/README.md)、[資料視覺化](knowledge/data-visualization/README.md)。
- **工程與知識**：[效能與資源](knowledge/performance-resources/README.md)、[可靠資料](knowledge/data-reliability/README.md)、[安全與隱私](knowledge/security-privacy/README.md)、[文件出版](knowledge/document-publishing/README.md)、[資訊檢索](knowledge/information-retrieval/README.md)、[AI開發工程](knowledge/ai-engineering/README.md)。

## 研修與管理入口

- [management/](management/README.md)：現行[研修規則](management/研修規則.md)、[長期自主架構維護權](management/研修規則.md#知識庫架構維護的長期授權)、[四種研修模式及排程](management/研修規則.md#四種研修模式)及[優先研修方向](management/優先研修方向.md)。
- [knowledge/](knowledge/README.md)：正式主題知識及領域索引，不按每次研究拆報告。
- [experiments/](experiments/README.md)：可重現的隔離實驗、結果、代表圖與條件限制。
- [references/](references/README.md)：外部來源及知識反向索引，詳細版本、授權與引用見各正式主題。
- [logs/](logs/README.md)：按時間整理研修及管理過程，連回正式知識，不重複正文。
- [tools/](tools/README.md)：有重用價值的查詢、分析與驗收工具。

## 現階段優先研修

[動態優先領域、已有成果與缺口](management/優先研修方向.md)為現行方向入口：UI藝術、UX可用性、美術整合、Game Feel、趣味及長期體驗、敘事、世界生命感與音訊、高品質呈現效能、品質實證方法。並已擴展至教育評量、資料視覺化、可靠資料與資訊檢索等跨域知識。可依價值重新排序；不是固定日課、目錄數量、正式改版或產量目標。

## 現況與使用方法

每日台灣時間03:00自主研修已啟用（Asia/Taipei）；正式工程或其他研修重疊按既有契約處理，額外研修不改排程。依[管理規則](management/研修規則.md)、[最近研修紀錄](logs/README.md)及[知識索引](knowledge/README.md)確認最新入口，先查相關主題及證據再研究，避免重讀全庫或重複知識。各主題的歷史與限制由[實驗及證據索引](experiments/README.md)動態維護；原始碼／案例觀察、隔離實驗、真人、真機與正式導入的證據不能混同。

按實際問題可先沿知識入口追查（示例不等於固定工作流程）：

- 產生學生版與教師版教材：查[結構化出版](knowledge/document-publishing/structured-document-conversion.md)、[紙本評量](knowledge/document-publishing/assessment-print-layout.md)及[用途最小化](knowledge/security-privacy/bounded-import-and-data-minimization.md)，依角色投影真正內容及依賴，而非僅隱藏答案。
- 掃描數學內容並修訂錯誤：查[辨識與語意驗證](knowledge/document-publishing/recognition-verification.md)、[符號與定義域](knowledge/mathematical-methods/symbolic-equivalence.md)及[版本化來源](knowledge/ai-engineering/artifact-provenance.md)，保存原文、確認數學結構與當前權威。
- 失聯、版本更新、回覆遺失：查[未確認意圖](knowledge/ui-ux/optimistic-intent-recovery.md)、[離線版本](knowledge/performance-resources/web-release-cache-consistency.md)與[發布信任](knowledge/security-privacy/release-trust-boundary.md)，先核對來源及權威，再決定是否重試。

採應用專案主動查詢及引用的單向維護責任：本庫僅維護自身索引、內部引用、來源及實驗連結；外部專案自行查詢最新知識、確認適用性並負責自己的引用，需長期追溯者可用固定Git SHA。外部引用不限制本庫移動、拆合或重構。

知識庫可合法自主跨域擴張與重構，不限制規模或深度，可依發展建立新的上層領域、拆分、合併或重構整體架構；跨領域價值的知識不必永久歸在遊戲開發分類。不因尚未涉足某領域而禁止探索，也不預先建立空目錄或立即研究全部領域。主目錄只維持必要入口而不是持續堆疊大型正文。實際目錄與文件是可調整的管理設計，不是永久分類契約。不得自行修改正式遊戲、其他儲存庫、玩家存檔、安裝未知依賴、部署或增設排程。歷史版本由Git保留。
