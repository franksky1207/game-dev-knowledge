# 程序化特效：00GameDevs-VFX-Library

## 來源及證據分級

- [原始儲存庫](https://github.com/00vchannel/00GameDevs-VFX-Library)，2027-01-01 實際讀取 main 快照 [43f679ec2d98a37c4ede64426d8ac6e55c3757fb](https://github.com/00vchannel/00GameDevs-VFX-Library/tree/43f679ec2d98a37c4ede64426d8ac6e55c3757fb)。package.json：00gamedevs-vfx 1.0.0、Three.js peer dependency >=0.186.0；部分效果明列 0.187.0/WebGL2 測試環境。
- [LICENSE](https://github.com/00vchannel/00GameDevs-VFX-Library/blob/43f679ec2d98a37c4ede64426d8ac6e55c3757fb/LICENSE) 為 MIT；[NOTICE.md](https://github.com/00vchannel/00GameDevs-VFX-Library/blob/43f679ec2d98a37c4ede64426d8ac6e55c3757fb/NOTICE.md) 限定原創 JS VFX、CLI、文件與範例。複製程式實質部分須附原告示；Three.js 及其 addons 亦有各自 MIT 告示。網站 UI、品牌、頭像、宣傳圖及內部工具不在本專案授權範圍。
- **原始碼確認**：唯讀 clone 並檢視 109 個效果入口模組的分類、共用及代表性 runtime 程式。下列行號均指固定 SHA，而非浮動 main。未安裝相依套件、執行外部程式或測量其 FPS；未取得真機效能，也未將外部庫正式導入任何遊戲。

## 技術原理與原始碼索引

| 技術 | 實作證據與原理 | 2D 遊戲如何借鏡 |
|---|---|---|
| 粒子生命週期 | [runtime/legacy.js L7557–8092](https://github.com/00vchannel/00GameDevs-VFX-Library/blob/43f679ec2d98a37c4ede64426d8ac6e55c3757fb/runtime/legacy.js#L7557)：固定 seed、InstancedBufferGeometry、以時間／seed 計算粒子相位；L11215–11455 依 density 控制 instanceCount，起始、活躍、收尾、命中、重設及釋放。 | 使用固定種子、正規化年齡、位置／大小／alpha 曲線及有限裝飾預算。特效可暫停或取消，但不自行決定命中。 |
| 分層、品質及資源重用 | [runtime/iceShard.js L82–106](https://github.com/00vchannel/00GameDevs-VFX-Library/blob/43f679ec2d98a37c4ede64426d8ac6e55c3757fb/runtime/iceShard.js#L82)：高／中／低品質的碎片 48/34/22、塵屑 210/140/88、濺射碎片 64/44/28、霧氣 34/24/16；L2045–2182 合併及共用 geometry；L4102–4165 依 seed、quality 快取並以引用計數釋放；L4435–4523 控制 drawRange 和 instanceCount。 | 可借鏡共享貼圖／geometry、分層繪製及按階段裁切。低品質減少裝飾，不取消主體、命中輪廓及可辨識回饋。並非所有外部模組都有完整物件池，不假定所有為零配置開銷。 |
| 軌跡與殘影 | [runtime/legacy.js L12297–12370](https://github.com/00vchannel/00GameDevs-VFX-Library/blob/43f679ec2d98a37c4ede64426d8ac6e55c3757fb/runtime/legacy.js#L12297)：電箭以固定 typed arrays、DynamicDrawUsage，分離電弧、軌跡、爆發三池；以年齡、成長曲線及 cutoff 控制逐段顯露，fragment 以亮芯及柔邊組合。L6900–6930 掃掠以平滑頭尾和帶狀筆畫變形。 | 短世界座標樣本＋路徑／gradient，尾巴隨既有飛行與位移而非反推碰撞。不任意增加視覺攻擊範圍。 |
| 真實範圍指示 | [runtime/indicator.js L24–90、140–212](https://github.com/00vchannel/00GameDevs-VFX-Library/blob/43f679ec2d98a37c4ede64426d8ac6e55c3757fb/runtime/indicator.js#L24)：單一平面 shader，距離邊界與 fwidth 抗鋸齒，手動或自動 progress，長方形採共用筆畫單位避免拉伸。 | 依真正圓、扇形、矩形命中範圍作 Path2D、遮罩、填充和邊線；沒有蓄力契約的技能不可額外加入前搖。 |
| 蓄力／爆發／餘波 | [runtime/darkAnnihilationBeam.js L1072–1287](https://github.com/00vchannel/00GameDevs-VFX-Library/blob/43f679ec2d98a37c4ede64426d8ac6e55c3757fb/runtime/darkAnnihilationBeam.js#L1072)：核心梁體、螺旋帶、衝擊環及噴口分層；L1289–1758 selective glow 涉及兩張 scene RT、三組雙向 blur RT、能力偵測及清理；L5617–5625 density 控制碎片而保留主梁。 | 2D 局部 gradient/additive 疊加已足以重作核心、外暈、收束層，不需導入全屏多 pass。依真實技能事件時序，避免特效新增攻擊端點或延遲結算。 |
| 主體遮罩與衝擊畫格 | [runtime/impactFrame.js L33–80、1271–1343](https://github.com/00vchannel/00GameDevs-VFX-Library/blob/43f679ec2d98a37c4ede64426d8ac6e55c3757fb/runtime/impactFrame.js#L33)：3D proxy/material pool、subject texture 及 readBuffer 後處理；自定 shader／部分透明材質需外部遮罩；與 active MaskPass 不相容。 | 既有透明角色像素或局部 alpha mask 加短暫輪廓／色調回饋，通常比每次全屏閃光適合高密度戰鬥；減少動態及閃光，保護文字、血條和導覽清楚。 |
| 局部環境動態 | [runtime/legacy.js L6783–6898](https://github.com/00vchannel/00GameDevs-VFX-Library/blob/43f679ec2d98a37c4ede64426d8ac6e55c3757fb/runtime/legacy.js#L6783)：草葉及花兩群 instanced（480/32上限），共享風場、每株相位，根固定、頂端受風偏移與高度平方相關。 | 局部草尖、旗幟、枝葉可用世界錨點與有限擺幅；保持靜態原畫，不把整張地圖變形。先確認地形遮擋排序，環境特效不能解決錯誤圖層。 |
| 互動霧 | [runtime/groundFog.js L38–75、138–202、320–370](https://github.com/00vchannel/00GameDevs-VFX-Library/blob/43f679ec2d98a37c4ede64426d8ac6e55c3757fb/runtime/groundFog.js#L38)：256² flow/height、512² ping-pong A/B 四個 half-float RT；固定1/30模擬，流場、平流、height 三 pass，事件容量受限且過期清理。 | 先試局部柔邊霧片、輕微位移及淡出，不必完整流體模擬；四 RT 以 RGBA16F 估算約5 MiB，尚未包括其餘紋理、driver/GPU 開銷，亦非實測。 |
| 長段演出與資源生命 | [runtime/magicClockSummon.js L2555–2608、2684–2730](https://github.com/00vchannel/00GameDevs-VFX-Library/blob/43f679ec2d98a37c4ede64426d8ac6e55c3757fb/runtime/magicClockSummon.js#L2555)：時鐘、法陣、光軌各層，phase 由時間導出，跨越 hitTime callback 一次，提供 prewarm/dispose。 | 升階、完整收藏、獎勵演出可採圖示主體、底紋、光屑、收束；特效結束 callback 僅提示畫面完成，不能作遊戲權威、發獎、扣資源或保存依據。 |

## 通用設計方法

1. 不把 Three.js 的場景、透視、材質或 composer 當必需依賴。Canvas 2D 已可完成路徑、局部遮罩、gradient、transform 及 source-over/lighter；有既有 WebGL sprite batch 才優先考慮小型 Shader 或共用批次。
2. 最小效果契約包含純視覺的類型、錨點、實際事件幾何、seed、開始／時長、層序、品質、可中斷及清理。由遊戲權威輸出事件，演出觀察而不反向改動碰撞、傷害、資源、時間或進度。
3. 依實際美術與可見問題決定局部增補。先正確分層及角色遮擋，再研究水面反光、蒸氣、微風、真實命中衝擊、尾跡等低成本效果；再做高價值的事件／獎勵演出。全屏多 pass、流體、複雜 3D 依實測與裝置能力另行批准，不為了展示技術重做正式美術。
4. 原型用同一合法事件序列對照基準，確認不增減事件或改結局；實測不同視口、密集事件、快速進出場景、頁面隱藏、中止、回退和釋放。裝飾粒子可降級，不得遮住正式交互或失去命中可讀性。
5. 資源、效能量測方法見[效能與資源](../performance-resources/procedural-vfx-ui.md#程序化特效與介面效能)。本輪只有原始碼可核對證據；各引擎特定適配、幀率、實際素材容量及最佳品質預算仍須獨立實測。

## 動態合成後的閃光風險與效果預算

[W3C WCAG 2.2 SC2.3.1](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold)（Level A）處理整個頁面而非單個素材：以任何一秒期間內的閃光及其亮度／色度變化和同時面積衡量；單一亮度轉換不等於一組完整閃光。對飽和紅另有條件，不能用黑白對比代理。2026-12-02更新的 [Microsoft XAG118](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/118) 也要求無意設計閃爍的遊戲檢查，並處理持續低強度閃動與高對比重覆空間紋理。Xbox 指引的近似畫面面積及舊紅色差值與 W3C 的視角／新版色度定義不同，不應混合成一個自稱認證的簡化計算。官方優先降低內容自身風險，而非僅在開始前警示；提供減少動態、靜態替代仍有價值，見[中斷與減少動態](../animation-game-feel/interruptible-motion.md)。

合成式遊戲的難點：同一技能逐個播放可能沒有超出時間門檻，但多技能、環境閃光、HUD提示、畫面染色、快速切場或同時疊特效不能各自宣告安全。原創純統計反例（未渲染閃光、未建立動畫檔）：兩組抽象事件各有3筆，恰在連續整秒區間的不同側；分組最大計數都是3，以固定秒桶分組也各3，但合併後滑動1秒窗口最大計數6。同時面積若以100格代表觀察區，兩個各10格集合完全分離時聯集20格，部分相交時只有15格；不能只取單一最大值或直接累加重疊範圍。這只是排程與集合計數的反例，記錄事件與覆蓋格不等於實際亮度、飽和紅、視角、對比或醫療安全。

工程上可對可能造成整體大幅亮度變化的裝飾設共用風險預算，依合法事件的實際合成與當前視角，優先減少重複全屏／大範圍瞬變、改用更平順局部提示，保留玩家必要的攻擊範圍、警告、成功及失敗資訊；減階只動演出而非權威時間與命中。輸出後還須對真正的整體場景錄製進行合適的閃光／圖案工具分析（W3C 舉 [G15](https://www.w3.org/WAI/WCAG22/Techniques/general/G15)），將最密合法組合、縮放、不同背景、快轉、顏色模式、HDR等實際條件列入檢查。測試可離線以數據分析，不向測試者播放疑似有害片段來取代工具驗證；本庫不提供閃光播放器、不執行或認證專業醫療／無障礙工具。2027-01-03官方指引閱讀及非顯示的原創計數反例，非所有人的安全保證。

### 長時間環境動畫：小範圍相位、世界錨點及重入連續性

風、流水、窗光或樹葉的純裝飾動畫，除了幀率穩定，還需測長時間執行、場景卸載重入、轉畫質、鏡頭平移與相位繞回。[Godot 4.5 CanvasItem shader](https://docs.godotengine.org/en/4.5/tutorials/shaders/shader_reference/canvas_item_shader.html) 的 TIME 受 time_scale 影響但不受暫停影響，預設每3600秒回繞；實讀固定 [876b290 RD compositor](https://github.com/godotengine/godot/blob/876b290332ec6f2e6d173d08162a02aa7e6ca46d/servers/rendering/renderer_rd/renderer_compositor_rd.cpp#L110-L116) 和 [GLES3 L101–107](https://github.com/godotengine/godot/blob/876b290332ec6f2e6d173d08162a02aa7e6ca46d/drivers/gles3/rasterizer_gles3.cpp#L101-L107) 都確實將累計時間以設定週期取餘數；[Unreal 5.9 Time material expression](https://dev.epicgames.com/documentation/en-us/unreal-engine/constant-material-expressions-in-unreal-engine) 有 Ignore Pause 和 Period，並提醒行動裝置 CPU/GPU 的半精度週期成本差異。此為固定實碼閱讀/官方文件，未執行引擎或真機。不假定各版本暫停政策一致。

自行推導的隔離數值例（不是shader實測）：JS Math.fround 以IEEE單精度轉換 2^20 秒與其後1/60秒，兩值相同；在雙精度側先做11秒週期取餘數再轉單精度，差0.01666665，保留此時間步。另一方面，將全域時間每3600秒回繞再算 sin(2πt/11) 也不安全：3600前後1/60秒兩端差0.98161，未回繞的正確連續值差僅0.00271。10秒週期因正好整除3600，前後值差0.02094與正確一致。**有限時鐘與每個效果的循環週期不是同一概念。** 只有真正相位週期對應或有確切換時過渡，回繞才不會造成瞬間動作跳動。

簡潔契約：以明確暫停政策定義呈現時間與世界錨點、穩定 ID→相位/種子，優先用可直接 seek 的週期函式與正規化小數值（各獨立週期先在較高精度時計算相位，再送入shader）。跨物件需要同步時共用同一份世界相位，在各局部加穩定種子，而不是依目前載入順序消耗全域亂數。動態品質切換只改裝飾密度、解析度或次要層，不因重建而讓保留物件的相位或世界位置亂跳。有歷史/交互累積的狀態模擬（流場、碰撞等）另需快照、固定步或明確丟棄裝飾舊狀態，不適合把單一全域 sin 當真實演化。背景恢復可直接取正確相位，不補畫所有漏影格；若玩家暫停的策略是凍結，則應扣除暫停區間而非無條件以牆鐘取樣。鏡頭動態與世界效果的錨點保持不同：風、水波等看來應留在固定場景，UI裝飾可在螢幕空間。實際驗收包括 T−ε/T+ε 手動時間跳轉、合法重入、不同裝置精度、背景恢復、地圖移動、季節/天氣切換與同類物件是否過度整齊；數值連續不等於美感與可及性。

### 多效果同屏的辨識度：以語意重要性預算，不以每個效果都更華麗為目標

Riot [Clarity in League](https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/)（官方設計者，2021）以可辨識、重要性層次及整體視聽噪音作為多人遊戲美術共同約束，包含幾個實際負面例：Arcane Comet 過大的地面圈使玩家以為更容易閃避；某款Jhin大招開場原會淡出邊界，故改始終可見；長時間角色光效亦曾與真正可行動的能力狀態混淆。其角色造型會保留主要辨識特徵，次要變化才容許更大創作差異，並對現行不同地圖及能力重要性做檢查。2024 [Modernizing the Monk](https://www.leagueoflegends.com/en-gb/news/dev/dev-modernizing-the-monk/) 記錄 Storm Dragon Lee Sin 的普通攻擊太亮而被玩家誤認為更重要技能；設計者減少普通攻擊亮度與煙霧、保留獨特龍形效果，同時強化實際被動狀態的辨識。這些是製作者公開迭代紀錄，未公布改版量化效益或代表所有類型遊戲。Riot [VFX藝術教育](https://www.riotgames.com/en/artedu/visual-effects) 也將美感、真實動作或狀態的溝通、風格一致性列為共同設計問題。

可借鑑的作者契約：為每類效果先記玩家應理解的真實事實或狀態、何時應知道、是否能回應或選擇、核心邊界/方向/身份的必要視覺與非視覺通道；再安排強弱、裝飾與優先級。大的傷害、控制、可操作時機、新狀態或改變玩法的事件，何者應吸引最多注意必須依正式遊戲需求考量：不可閃避、自動戰鬥或純敘事的效果不必仿照競技警示，裝飾光圈不該被誤讀成尚不存在的互動機會。遊戲美術可保留不同風格、材質與技能特色，形狀語意相同處才使用共同語彙。降階時優先削減覆蓋大、重複及長時間裝飾，而非讓必要邊界或主要辨識特徵消失。

驗收用相同合法事件、不同地圖/背景與造型、低品質及高密度並行效果，記玩家實際判斷何事發生、屬於誰、範圍與時機是否合理、是否誤認普通事件為更重要狀態。也要測必要效果是否持續被遮住、方向暫停單幀能否辨認、搭配音訊/靜音後的決策等。每一效果單獨在空白工作室都漂亮不代表合成後清楚。造型變化與美術品質不應一概刪除，優先修正造成誤判的信號；此原則須與[場景主體及閱讀](../art-direction/scene-led-interfaces.md)、[閃光風險](#動態合成後的閃光風險與效果預算)及正式權威分離共用。
