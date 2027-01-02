# 外部來源與證據索引

按來源家族及可用研究問題導航，不另外複製知識正文、外部完整文章或第三方程式。下列來源採實際既有研究版本與查閱日；各主題文件保留詳細原始碼路徑、行號、授權、原始研究限制與使用條件，來源索引不能代替它們。固定SHA連結保留，引用沒有固定版本的官方文件時以日期及原始頁追溯。這不是已定期巡檢或全部重新實證的宣稱。

## 開源專案、技術與工具

| 來源 | 既有查閱版／內容 | 主要知識 |
|---|---|---|
| [Taste Skill](https://github.com/Leonxlnx/taste-skill/tree/033b4aa63209158a6a8dd90c8a20bc2e782efbca) | v2.6.0／2027-01-01；MIT，原碼確認、未安裝執行 | [設計與驗收](../knowledge/ui-ux/taste-design-method.md)、[工具採納](../knowledge/ai-engineering/third-party-tools.md)、[效能](../knowledge/performance-resources/procedural-vfx-ui.md) |
| [00GameDevs-VFX-Library](https://github.com/00vchannel/00GameDevs-VFX-Library/tree/43f679ec2d98a37c4ede64426d8ac6e55c3757fb) | 1.0.0／2027-01-01；MIT限原創程式等，另核對NOTICE；原碼確認 | [程序化特效](../knowledge/rendering-vfx/procedural-effects.md) |
| [D3 d3-force](https://github.com/d3/d3-force/tree/156712c8c3285d77cb487e1685c5adafcd0394a4) | v3.0.0／2027-01-02；ISC，碰撞分離原理 | [穩定槽位](../knowledge/rendering-vfx/stable-visual-slots.md) |
| [MapLibre GL JS](https://github.com/maplibre/maplibre-gl-js/tree/370565ba1eef0f270347585f9d8f964e002de73f) | v5.12.0／2027-01-02；BSD-3-Clause及第三方告示，穩定錨點／空間索引原碼 | [穩定槽位](../knowledge/rendering-vfx/stable-visual-slots.md) |
| [萬道學園公開程式固定快照](https://github.com/franksky1207/wandao-stories/tree/e507a5de505fdc5c3194847805c6f0f64dbdf2f9) | 2027-01-02唯讀，未取得LICENSE文件，不推定開源；實際權威事件與繪製路徑 | [權威事件案例](../knowledge/game-systems/authoritative-events.md) |
| [Ren'Py官方文件](https://www.renpy.org/doc/html/layeredimage.html) | 8.6.3／2027-01-02；層圖、ATL、轉場、音訊、screen原理，未安裝或移植；授權及第三方素材需另核 | [敘事演出資料](../knowledge/narrative-interaction/stage-data.md) |
| [Pagefind](https://github.com/pagefind/pagefind/tree/189c45f2c8544937d685aad71b0a5f3020f34f97)、[SQLite FTS5](https://sqlite.org/fts5.html) | 2027-01-02；MIT／SQLite公有領域；倒排、分塊、混合分詞及排名，原碼或文件確認 | [資訊檢索](../knowledge/information-retrieval/lexical-retrieval.md) |

## 成熟產品、開發者與官方工程方法

| 原始來源 | 查閱項目（2027-01-02） | 主要知識 |
|---|---|---|
| [Riot Games Spirit Blossom](https://www.riotgames.com/en/news/complementary-visual-design-in-spirit-blossom)、[PlatinumGames Anarchy Reigns UI](https://www.platinumgames.com/official-blog/article/9922) | 跨遊戲藝術母題、視覺配置稿與HUD收斂；官方示意並非實際遊玩，素材授權不能推定 | [視覺語言與場景主導介面](../knowledge/art-direction/scene-led-interfaces.md) |
| [Xbox Accessibility Guidelines 102](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102)、[112](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/112)、[114](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/114) | 文字對比、焦點、控制含意及行動結果的可用性候選 | [視覺介面](../knowledge/art-direction/scene-led-interfaces.md)、[首次體驗](../knowledge/ui-ux/first-time-experience.md) |
| [W3C WAI Complex Images](https://www.w3.org/WAI/tutorials/images/complex/) | 圖文、圖表等價資訊、閱讀及答題避免洩漏推理 | [圖文內容閱讀](../knowledge/ui-ux/first-time-experience.md) |
| [Chrome/web.dev Rendering performance](https://web.dev/articles/rendering-performance)、[CSS動畫](https://web.dev/articles/animations-guide)、[Compositor layer](https://web.dev/articles/stick-to-compositor-only-properties-and-manage-layer-count) | layout／paint／composite、圖層成本與品質取捨原理；本庫未以其宣稱已測GPU或真機 | [高品質畫面與效能](../knowledge/performance-resources/visual-quality-cost.md) |

## 學術研究與原始論文

| 來源 | 研究證據及限制 | 主要知識 |
|---|---|---|
| [Andersen等，CHI 2012遊戲教學研究](https://grail.cs.washington.edu/projects/game-abtesting/chi2012/) | 45,000多人、3種遊戲、8種教學法，複雜程度影響結果，未證普遍教學配方 | [首次體驗](../knowledge/ui-ux/first-time-experience.md) |
| [Ryan、Rigby、Przybylski，2006 SDT](https://selfdeterminationtheory.org/SDT/documents/2006_RyanRigbyPrzybylski_MandE.pdf) | 自主、勝任、關係與遊戲享受的研究，非操弄長期留存工具 | [玩家長期體驗](../knowledge/player-experience/long-term-experience.md) |
| [Pichlmair、Johansen，Designing Game Feel: A Survey](https://arxiv.org/abs/2011.09201) | 2020預印本／2021 IEEE TG，綜述分類而非受試者試驗 | [Game Feel](../knowledge/animation-game-feel/feedback-intensity.md) |
| [The effects of juiciness in an action RPG](https://doi.org/10.1016/j.entcom.2020.100359) | 2020開放取用原研究、N=3018，效果量及遊戲差異不可外推普適參數 | [Game Feel及回饋強度](../knowledge/animation-game-feel/feedback-intensity.md) |
| [BEIR](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/65b9eea6e1cc6bb9f0cd2a47751a186f-Abstract-round2.html)、[MIRACL](https://aclanthology.org/2023.tacl-1.63/) | 2021／2023；跨領域零樣本、多語搜尋評估；研究結果不等於台灣技術文件 | [資訊檢索](../knowledge/information-retrieval/lexical-retrieval.md) |

本庫[隔離實驗](../experiments/README.md)是獨立自編證據，不等同外部實證、正式遊戲或真機結果。

[知識索引](../knowledge/README.md)｜[管理規則](../management/研修規則.md#正式知識證據與來源索引)｜[研修紀錄](../logs/README.md)
