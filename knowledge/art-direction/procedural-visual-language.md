# 程序式美術語言：可控的構形文法、穩定變體及可回修改

> 證據：p5.js v1.11.3、Paper.js 0.12.18、LingDong-/shan-shui-inf 固定原始碼；圖形文法／色彩官方資料；本庫原創向量語法與數值實驗。目的為跨遊戲、網站、出版、教育圖示與創作工具的可控美術方法，而非替特定遊戲生成正式資產。

## 一、設計者需要的是語言，不是大量隨機圖

程序化作品能透過規則製造一致性、差異和可持續的修訂。先界定**哪些資訊應一致、哪些必須有所區別、哪些由創作者決定、哪些由程式控制**。最有用的美術創作單位不全是隨機 seed，也可以是：

| 層級 | 主要參數及用途 | 作品應有的掌控 |
|---|---|---|
| 風格共同基線 | 色彩角色（底／主線／次線／強調）、線條語言、曲率、邊角、筆觸範圍、形狀語法、圖層順序 | 整系列看似同一家族；風格權威由作者調整，不為了提高隨機性而破壞 |
| 語意／身份 | 輪廓、拓撲母型、中心意象、版面焦點、主次比例 | 可清楚辨識不同類別或等級；不只換色讓不同類別看似相同 |
| 幾何／構圖限制 | 主體最小可辨識比例、路徑安全邊、包絡、重疊允許、間距、合法裁切 | 可自動排除幾何失效；限制不是全美感公式 |
| 個別變體 | 尺寸分布、旋轉相位、各段節奏、局部噪聲、裝飾可選 | 有差異但不破壞主體，允許手動鎖定與局部再生成 |
| 輸出與版本 | 可重現 seed、grammarVersion、參數覆寫、來源權限、輸出 variant、尺寸、實際色域 | 作者能找回、修訂、比較、保留選中的具體成品；畫面效果不依目前 viewport 之迴圈次數漂移 |

例如一組中性徽飾可共用輪廓、雙重描邊、中心徽章及色彩角色，再由幾何文法分成花瓣、扇形、相交軌道；各種花樣有不同視覺關係，並讓同一母型可以沿軸改變數目、曲率和佔比。當美術目的是清晰小尺寸圖示時，輪廓與負空間可能比大量細節重要；藝術作品則可能刻意接受稠密與交錯。每項語法先限制其真正的審美及用途範圍，避免抽取漂亮圖片後只會選 seed、無法穩定修正。

圖形 L-systems 研究展示「符號規則→結構→圖形解譯」的分離，參數化後可將數值控制加到符號，而非每次直接重寫文法；並非所有程序藝術都必須用 L-system，重要的是建構性、可組合、可解釋的規則與繪製責任。

## 二、成熟工具與完整作品源碼的三種取捨

### p5.js：原型繪製、噪聲與可重現狀態

固定版 v1.11.3 的 random.js：randomSeed 將數值轉為32-bit unsigned 並清 Gaussian previous flag；random 於有 seed 時使用 LCG instance state，否則走 Math.random。這是**序列式**隨機：同 seed 且同調用次序可重現；增加一個前置 random，後方消耗位置就不同，不能以「有 seed」保證局部修改不改其他元件。noise.js 的 noiseSeed 另建 4096 值表，noise 於座標網格查值後 cosine interpolation 多層累加、頻率倍增、振幅 falloff；屬值表型相關噪聲，雖官方稱 Perlin noise，不宜據名稱推論與特定 gradient Perlin 實作、周期或頻譜等價。（官方 issue #7430 有維護者討論其 Processing 由來。）該版 perlin 表與 octaves/falloff 位於 module scope，Gaussian y2 亦 module-level，可見不同實例未必每個變數完全隔離。使用多畫面並行或需要跨元件可重現時，須針對版本驗證，不以 instance mode 或 randomSeed 認定所有亂數來源都隔離。

p5 的 push/pop 隔離繪製 style/transform，適合把部件在自己的局部座標繪製；graphics buffer 方便分層、預製重用和輸出。即時式繪製非常適合試驗手感、參數與動態；但只產出像素、沒有可回查的元件資料／語義與導出流程時，作者日後局部改圖會困難。

### Paper.js：可編輯向量與定義／實例

固定版 0.12.18 SymbolDefinition.setItem 將定義移出原圖樹（已有 symbol 則 clone），建立共享原始項目，改幾何時清引用者 bounds cache；SymbolItem 只連結定義，以自身 transform 將定義重新畫在該處、共用 segment geometry。實例化的價值是「共同部分能集中維護」，但如果要不同實例改幾何／樣式應明確做 variant/clone，不能預設 changing instance style 就覆寫 shared definition（Paper 官方文檔明示不等同 SVG use 的樣式繼承）。

PathItem.Boolean.js 實查交點分割、重疊／winding 判斷與 trace 路徑，視覺上形狀交疊不等於路徑 union、subtract 或 evenodd 孔洞；做形狀部件庫可透過布林操作建立外框與負空間。重合、近乎相切、self intersection、極小線段或有透明描邊時仍需實際路徑與輸出驗證，避免細節在小尺寸消失。向量定義和 export SVG 方便無失真縮放；複雜的數萬 segment 和陰影／透明濾鏡則需另行量測，不能因是 vector 就認定低成本。

### 實際程序美術作品 {Shan, Shui}*：從筆式文法到景物排布

固定 commit 9f754d2 的 index.html，實讀而非依展示推測：

- stroke 函式從點列曲線推得兩側幾何邊界，以單獨寬度函式、noise、opacity / 顏色塑造粗細節奏，再形成 SVG polygon；「筆觸」不是把每個點獨立加隨機值。
- Mount.mountain 先建立層狀輪廓族（高度、寬度、形狀、noise），再按輪廓位置的 growth/proof 規則加植被，另用 texture 沿這些層的曲線區段加筆觸、遮蔽、陰影、足部；不是先畫隨機山再任意疊景物。筆式、主體形態、景物語義、質感分離，統一於視覺語言。
- mountplanner 先依噪聲局部最大值、間距、留白與 occupancy-like 記錄決定山／遠山／平山／船的位置及分類；chunkloader 按需求延伸空間並將生成 SVG 排入深度順序。這種從**規劃→幾何→筆式渲染→局部裝飾**的分工，能把創作者同一種美術語言延展成多個場景。
- 此作品將全域 Math.random 替換成自有 PRNG，場景／chunk 計畫與消耗次序耦合。這是原創作品的做法，不是可重用工具應照抄之 policy：全域 monkey patch 可能影響其它模組，順序、生成方向及重新載入可重現性需特別查驗；針對可修訂的軟體宜將物件／chunk 座標及語義角色鍵入獨立種子。repo MIT 但檔內 noise 部分明示來自 p5.js，第三方程式若真欲重用須確認各原始授權及來源，不可只靠 repository LICENSE 推定所有嵌入程式與素材均同一授權。未執行原作或重現生成效果。

## 三、跨工具可移植的兩種隨機控制

- **序列式隨機**：方便工作坊單次創作（同版本、同演算法、同調用序列、同 seed 保持同一組抽選）。用小獨立序列可控特定子模組，而不是一支全域串。
- **角色鍵／空間鍵式隨機**：將 grammarVersion、masterSeed、穩定部件ID、語義參數名、需要時物件座標組成 key，以明確記錄的雜湊／PRNG取得值。新增「外邊裝飾」的 key，不會消耗「中心圖案」的 random；相鄰世界 chunk 以自己的 stable coordinate 生成時不依賴生成先後。重新命名 key 或修改 grammarVersion 會改變輸出，須按權威保存已選 variant 或版本化 migration。若需要連續的山形、葉脈、筆觸、光影或動態，使用座標域噪聲或低頻／高頻疊加，使鄰域有相關性；不每個點重新抽一個獨立值讓畫面顫動。噪聲的輸入尺度、octave、amplitude 調的是視覺頻率、粗細及相干結構，非只增加亂數次數。

**有用的創作控制不是只給 seed。** 將構圖與技法參數暴露為可命名、受界線的 controls（輪廓、圖層、筆粗、密度、枝節、間距、配色、質感）；讓作者鎖住已接受主體後只重抽額外裝飾。保存 editable manifest、生成器版本、各選中參數與導出 SVG/PNG/hash；時間軸輸出需用可重現 phase/絕對時間取樣而非真實幀數。結構和 render backend 分開，使同一 geometry 可導向 SVG、像素、動畫 preview 或靜態印刷。對 palette 可研究 OKLCH 的 lightness/chroma/hue 語意控制，但需轉換與目標 gamut 確認色差／對比，不把 HSL 相同值當作人眼等明度；本例只用手選的 sRGB tokens 而未實驗 OKLCH gamut。

## 四、原創實證：同文法的局部修改不影響其他部件

[可重現程序向量實驗](../../experiments/procedural-visual-family/README.md)：三種母型（petal/orbit/fan）、固定200×200視域、共用圓環、中心徽章、角色配色與構形限制，64個 seed 比較全域序列和以 role key 獨立取樣。唯一修改是在主圖之前增加7個 rim accessory 抽選：

| 被比較的原有參數 | 全域序列改變 seed 數／64 | 角色鍵式改變 |
|---|---:|---:|
| 母型／數量 | 42／50 | 0／0 |
| 中心半徑／圖形延伸／相位／曲率 | 各64 | 各0 |
| 配色／邊刻風格 | 46／36 | 0／0 |
| 原有其他裝飾參數 | 未列入此欄基準 | 3欄均0 |

64個角色鍵原圖參數組合各異，母型分布23 petal/25 orbit/16 fan。程式斷言共同主體範圍、外圍包絡半徑≤90、中心與圖形半徑關係、primary ink/ground 對比代理≥4.5，非 orbit 的角度控制維持扇區界線；orbit 刻意允許編織式交疊，非「每份物件都不得重疊」的通用驗收。沒有承諾所有小尺寸可辨、裝飾 accent 達文字對比或實際向量沒有自交。圖形可視化：[程序家族與中途編輯比較](../../experiments/procedural-visual-family/procedural-visual-family.preview.svg)，第一列兩對顯示 global 加裝飾意外換了配色/母圖數量，而 keyed 主圖維持相同只加 exterior 點。

同一實驗另比較64個自創獨立樣點、平滑座標噪聲（0.11採樣間距）、三頻疊加權重.62/.28/.10；平均鄰點差依序 .272 / .037 / .043，平均二階差 .477/.012/.022。 [原創噪聲曲線](../../experiments/procedural-visual-family/procedural-noise.preview.svg) 展示相關性連續而非獨立顫動；數字反映該組參數，不是美感或噪聲質量普遍標準。不同需求（顆粒紋理／粗筆／平滑曲線）都可能用到不同頻率。

這份自主設計是基於工具原理而獨立寫成的角色鍵雜湊與向量文法，非抄任一工具、景觀原圖或品牌。SVG已實際 rasterize 檢視，JSON及SVG重跑完全相同；並未測真人辨識、可及性、商用圖示成品品質或手機GPU。**64 組參數不同不代表64個有價值的美術作品**，真正視覺品質還需作者選樣、用途判斷及小尺寸／真實畫面觀察。自動化幾何、色彩檢查只作守門。

## 五、可重用的創作／驗收流程

1. 先定義圖形家族的功能與風格（辨識優先、敘事情緒、圖紙、教育圖解或純裝飾各有目標），明確一組主體固定和可變的語意參數，準備少量參照及反例。
2. 以單個 art direction 規則（配色／線條／曲率／筆式）及少數幾何母型先試做，選生成一組代表性 seed，若不一致或同質，改文法／約束而不是不停抽卡。
3. 直接操作可調參數、鎖定選擇並局部再生成；序列穩定測試與 key 兼容測試；保留作者 manual overrides，不任意將接受的版本重生成成新的樣式。
4. 同用途實際比較 1×/縮圖/高DPI、透明合成、不同背景及配色模式、動態/靜態、局部修改前後。角色差異是否真正可讀、圖形是否維持設計品味，與幾何/contrast proxy 不可混為一談。研究輸出大小和渲染成本可另參考紋理預算、cache 或 GPU route。
5. 程序稿導出為獨立資源時記錄授權和作者，允許向量再編修及固定藝術品保存；烘焙或執行時程序化都要尊重產品的資源及安全界線。

## 來源與版本

2027-01-02 查閱；未執行、安裝或複製第三方程式，原始碼僅研究，未取得真人美感或正式產品實證。

- p5.js v1.11.3，[3c9de136e36912d6ced8b71a81e7413f3eab8b61](https://github.com/processing/p5.js/tree/3c9de136e36912d6ced8b71a81e7413f3eab8b61)，[LGPL v2.1 license](https://github.com/processing/p5.js/blob/3c9de136e36912d6ced8b71a81e7413f3eab8b61/license.txt)，實讀 [random.js](https://github.com/processing/p5.js/blob/3c9de136e36912d6ced8b71a81e7413f3eab8b61/src/math/random.js)、[noise.js](https://github.com/processing/p5.js/blob/3c9de136e36912d6ced8b71a81e7413f3eab8b61/src/math/noise.js)、[structure.js](https://github.com/processing/p5.js/blob/3c9de136e36912d6ced8b71a81e7413f3eab8b61/src/core/structure.js)；官方 [noise](https://p5js.org/reference/p5/noise/) 與維護者 [issue #7430](https://github.com/processing/p5.js/issues/7430)。
- Paper.js 0.12.18，[c1d88390d2c86901db152827fe778c3e39cfb073](https://github.com/paperjs/paper.js/tree/c1d88390d2c86901db152827fe778c3e39cfb073)，[MIT license](https://github.com/paperjs/paper.js/blob/c1d88390d2c86901db152827fe778c3e39cfb073/LICENSE.txt)，實讀 [SymbolDefinition.js](https://github.com/paperjs/paper.js/blob/c1d88390d2c86901db152827fe778c3e39cfb073/src/item/SymbolDefinition.js)、[SymbolItem.js](https://github.com/paperjs/paper.js/blob/c1d88390d2c86901db152827fe778c3e39cfb073/src/item/SymbolItem.js)、[PathItem.Boolean.js](https://github.com/paperjs/paper.js/blob/c1d88390d2c86901db152827fe778c3e39cfb073/src/path/PathItem.Boolean.js)；官方 [symbols](https://paperjs.org/reference/symbolitem/)、[path items](https://paperjs.org/reference/pathitem/)。
- Lingdong Huang, {Shan, Shui}*, [9f754d2b2e73495db7883d4d4055a7b0903b0454](https://github.com/LingDong-/shan-shui-inf/tree/9f754d2b2e73495db7883d4d4055a7b0903b0454)，[repo MIT license](https://github.com/LingDong-/shan-shui-inf/blob/9f754d2b2e73495db7883d4d4055a7b0903b0454/LICENSE)，實讀 [index.html](https://github.com/LingDong-/shan-shui-inf/blob/9f754d2b2e73495db7883d4d4055a7b0903b0454/index.html) 內 stroke、texture、Mount.mountain、mountplanner、chunkloader 及 PRNG/noise，僅以創作架構作技術案例，不模仿作品或直接當素材。
- 原始學術資料與規格：[Graphical applications of L-systems](https://algorithmicbotany.org/papers/graphical.gi86.html)（1986）、[Parametric L-systems](https://algorithmicbotany.org/papers/hanan.dis1992.html)（1992）、[CSS Color Level 4](https://www.w3.org/TR/css-color-4/)（持續演進規格；色彩與 gamut）。只提煉方法，不分發論文全文或圖像。

## 圖示家族：辨認、理解與美感三者各自驗證

[McDougall、Isherwood（2009，原始論文）](https://doi.org/10.3758/BRM.41.2.325) 的人類圖示學習試驗顯示，初始辨認的重要因素是圖像和功能的語意距離，後期則更受功能熟悉程度影響。[Collaud 等（2022，Displays）](https://doi.org/10.1016/j.displa.2022.102290) 以8功能、64新圖示、276人，每人看8個，分別調整具象、視覺複雜度與美感。在功能自由文字解讀評分中具象性與美感效果 partial η²=.30、.06，複雜度無顯著效果；部分早期設計過度刪細節導致本欲表達的動作被誤讀。樣本具特定文化背景、無彩色、標註依原作者評分，且不是小尺寸遊戲裝備圖的辨識實驗。不能據此規定所有圖示越簡單越好。重複搜尋、初見能否猜懂、以及知道名稱後是否能迅速找到是不同任務。

[Apple介面圖示指南](https://developer.apple.com/design/human-interface-guidelines/icons) 區分表現品牌／藝術的多細節 app icon 與應清楚傳達含意的操作 icon，容許依視覺份量作光學對齊，不要求幾何等大。[Google Material Symbols](https://developers.google.com/fonts/docs/material_symbols) 提供20–48dp optical size 軸調整筆畫比例，顯示成熟共用圖示也不必只縮放同一幾何。以上是官方創作契約案例，不需套用其圖形風格。對具有文化／虛構象徵的收藏物、能力與角色，不需為讓所有初見者猜對功能而刪除個性；應保留自然名稱、可見類別和可及文字，讓玩家學會後可重認。相較之下，關閉、回退、刪除等通用操作要優先採可預測的熟悉表達。

原創純幾何算例（不產生美術資產）：64×64二元格、相同2px矩形外框，兩圖唯一差別是同一8×8區塊中，3×3內部記號分別從(24,24)、(29,29)開始。依區塊面積平均縮至64／32／16／8時，成對輸出有差異的像素為18／8／2／0。兩圖在8×8完全一樣不是「看起來可能很像」而是取樣後數學相同；若易混記號改成8×8並分居(16,16)、(40,40)的不同區塊，差異128／32／8／2仍存在。這只證取樣下的區分限制，不是人數、美感、人類識別正確率或其他濾鏡／次像素相位保證。參照[距離場圖形](../rendering-vfx/distance-field-shapes.md)及[像素相位](../rendering-vfx/pixel-phase-stability.md)。

設計時先決定圖示有哪個不可丟的辨識特徵、哪個是系列共有母題，將具有辨別價值的輪廓／負空間／構形關係放在最穩定尺度；高階細節不必全部出現在最小版本。實際比較全尺寸、縮小、相鄰項、相似色、亮暗底圖及名稱是否清楚，必要時才做真正的光學小尺寸變體，而非盲目描邊、削細節或色彩量化。大量圖示可用縮圖兩兩差異等指標找可疑近重複，不能以像素差值唯一地決定功能理解、文化含意或美術採否。2027-01-03 原始文獻、官方指引與自編純格數值核對，未產出或修改任何正式美術。

## 系列美術的辨識恆常、合理變化與生成品驗收

成熟美術系統並不要求所有資產共用同一構形。Valve 的 [TF2 2007 NPAR 原始論文，§3–4](https://cdn.steamstatic.com/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2.pdf) 說明，他們在概念階段以無內部明暗的剪影檢查九個角色類別，並使衣物內部線條與外形互相支持；兩個場景陣營有不同材料、體塊及幾何方向，卻共用整體插畫技法。重覆的場景結構只需建立足夠的視覺節奏，不必逐個加細節。這些是原開發團隊的設計方法及案例，不是具控制組的辨識率試驗。

Valve 的 [Dota 2 Workshop Character Art Guide](https://help.steampowered.com/en/faqs/view/0688-7692-4D5A-1935) 更明確處理變體：容許大幅改動裝備外形，但可透過保留其它較熟悉的形態、姿勢或視覺特徵維持角色識別；在重細節區旁保留較安靜的區域，以遊戲視點、朝向、日夜背景檢查，而非只在近距離展示圖判定。該遊戲的明暗梯度等具體方法是其美術選擇，不是通用規則；[Item Model Requirements](https://help.steampowered.com/en/faqs/view/5FB8-4078-8B2A-C52B) 另提醒視覺外形改動不會自動改變選取區域，動畫及多裝備組合也需驗證。2D作品同樣要分開資產外觀、角色語義、互動區域及真實機制。

數位產品有另一種同家族策略：[Adobe Spectrum 2 Illustration](https://spectrum.adobe.com/foundations/icons-and-illustrations/illustration) 將功能性線稿及具品牌視覺重量的插畫按情境區分；前者可在同頁多次使用，後者適於少量高重點位置，且品牌色不應被誤用為錯誤或成功狀態。48、96、160px 線稿有專門配置的線重和圓角，不直接任意縮放。這也說明統一美術不代表工具、角色收藏、活動演出及閱讀視窗必須共享同樣的視覺強度；Spectrum 的尺寸及圖形限制僅屬自己的系統。

**可重用的批次創作契約（以上案例的自主綜合）：**

- 先區分系列共同視覺語法、每個角色／物件的識別錨點、排列或進階所需的變化、可自由創作的特徵。錨點可由輪廓、比例關係、部件位置、姿勢、材質及代表性局部共同形成，不限於單一物件形狀或固定顏色。為每個變體列明不可丟失、必須改變與可以改變的內容；例外需維持該作品的真正用途，而非以模板相似度阻止創意。
- 第一輪先建立可比較的系列概念。以不同主題／類別相鄰排列、同身份跨狀態排列兩個方向看，避免「各圖都很漂亮卻互相混淆」，也避免為了家族一致產生近乎複製的物件。依實際產品挑合適的驗收尺度：遊戲角色宜檢查無內部細節的識別、姿勢及背景；露臉人物還應檢查面部、服飾和身份特徵；抽象圖像、裝備、封面插畫不一定以剪影獨立識別或同樣構圖為目標。
- 生成或手繪後，分開「身份是否正確」「要求的變化是否出現」「畫面品質／構圖是否適合」及「放入使用情境後是否可讀」。例如要求同一人物換裝，不應把臉變成別人，也不應為保持相似而完全保留舊衣；若要求同類四階物件有所進化，改動本來就是需求，不能把每階對原稿的高像素相似當作成功。最小尺寸、真實場景及實際相鄰素材的整體檢查不可由單一大圖逐張審美取代。
- 每個通過採用的項目記錄穩定ID、實際輸出版本與可重用來源、驗收狀態及已知例外。若只是少數局部違反錨點，先局部修改並回驗身份及鄰近項目，不為了保持格式而整批重抽；技術尺寸、透明背景、檔案完整性等則由明確守門器檢查。來源及衍生物的追溯參照[產物來源管理](../ai-engineering/artifact-provenance.md)。生成模型的內部參數不一定能在不同版本重現相同圖片，應固定採用成品而非只保留提示／seed。

[DreamBench++（ICLR 2025 正式論文，§2、§3、圖6及表1、4）](https://proceedings.iclr.cc/paper_files/paper/2025/file/71ad539a57b1fd49b19e5c80070cb8b9-Paper-Conference.pdf) 研究150張參照、1,350條指令及七種客製化生成方法，以七位評審、每例至少兩人，分別評估身份保留與指令符合；亦比較多模態評審、DINO及CLIP。作者表1的兩個人類評分分數揭示實際取捨：IP-Adapter-Plus 的身份保留 .755／指令 .541，DreamBooth-LoRA 則 .571／.821（0–1 標準化）。表4某模型的 DINO 與人類身份評分相關甚至是 -0.043，不能把高特徵相似當成准用證明。多模態評審也不等於人審：同一模型的 GPT 與人類相關 .407，而人與人 .603。論文另指出並排排序可能造成自動評審的左右位置偏差；實務中大批作品可先依有錨點的逐項評分找疑點，再對難辨項目比對，必要時交換左右順序複核，並依真實玩家視角人工裁決。這份研究是特定參照式圖像生成的評估，不代表可測整體遊戲藝術風格、縮圖辨識、商用素材安全性或任何後續模型的準確率；此處未執行生成模型或取得新的真人評審資料。2027-01-03 查閱上述原始論文及正式指南，未下載或生成外部作品。

## 素材近似不是可刪除的同一性

素材庫整理分三層：位元組相同（安全傳輸與儲存去重）、指定解碼／色彩／朝向／透明處理後的內容相同（檢查畫面，但未必是同用途），以及視覺近似（人工檢查的候選）。保留正式素材ID、版本、使用位置、作者／授權、原圖與衍生關係；即使前兩種相同，不應無條件刪除邏輯ID或不同來源合約。尤其相同內容可有不同引用、解析尺寸或播放狀態。序列素材另須比較影格、順序和時間，不以首格代表整個動畫。見[圖像朝向與色彩契約](../performance-resources/texture-representation-budgets.md)及[資源清冊](../performance-resources/web-release-cache-consistency.md)。

實讀 [ImageHash 固定60556df](https://github.com/JohannesBuchner/imagehash/blob/60556dfd72fb9cfc9bb4c48a22ec31e1f5bb6221/imagehash/__init__.py#L231-L343)（2027-01-03，BSD二條款）：平均亮度、低頻及差分法皆先轉亮度通道及縮小，再把不同特徵二值化；色彩方法另外取HSV，且不同演算法不能直接互換。[OpenCV img_hash 文件4.8](https://docs.opencv.org/4.8.0/d4/d93/group__img__hash.html)亦分多種特徵。感知雜湊的設計是容許不同位元內容接近，而非完整性證明；預處理與版本必須固定。

[原創簡化比較](../../experiments/asset-similarity-boundary/README.md)用 Pillow/NumPy/SciPy 的真實縮放、合成、DCT：
- 同樣128² RGBA幾何，兩種PNG壓縮65,754B與534B、不同檔案SHA但像素SHA相同。與實際素材壓縮率無關。
- 直接對RGB轉亮度的三種64位候選，原彩色與同亮度灰階、只反轉透明度的圖案均全0距離，卻明顯不是相同可視內容。透明度反轉先合成亮底時，三種距離61／46／56；暗底26／25／32。
- 只改完全透明像素的隱藏RGB，直接亮度比較距離56／41／30；先合成兩種底色皆0且可見像素逐一相同。但隱藏像素對某些圖集濾波與編輯流程仍可能有作用，不直接視為可刪除。
- 原圖放大後再縮略於亮底三種距離皆0，尺寸／像素hash不同；位移8px、鏡像、裁切可讓距離增加。亮底JPEG重編的底色適合某用途，放在暗底則顯著不同。這些是刻意正反例，非通用召回率或最佳閾值。
- 距離≤4的鏈式聚類有非傳遞關係（合成位元 A–B=4、B–C=4、A–C=8），單連結整組不能稱全部同物。大量候選需呈現比較基準及距離，不盲目傳遞刪除或合併。

實務以正式引用及用途分批、SHA先查完全相同內容、再用尺寸／亮暗底／色彩及輪廓等候選找可疑素材；顯示接近或相異的代表圖及其他來源，允許保留合理色彩變體、縮圖、方向版本和不同用途。需人工判斷同一角色／裝備或場景，尤其同一輪廓可能是不同色彩訊號與正式狀態。不得將距離閾值、近似聚類或搜尋結果直接當資料清理授權；驗收重命名與遷移後合法引用、原圖、版本與實際交付完整性。此處無正式產品素材或模型測試。
