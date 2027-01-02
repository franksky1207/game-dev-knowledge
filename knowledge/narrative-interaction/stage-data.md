# 敘事演出資料與呈現責任分離

**來源／原理確認，2027-01-02：** Ren'Py 8.6.3 官方文件 [Layered Images](https://www.renpy.org/doc/html/layeredimage.html)、[Transforms / ATL](https://www.renpy.org/doc/html/transforms.html)、[Transitions](https://www.renpy.org/doc/html/transitions.html)、[Audio](https://www.renpy.org/doc/html/audio.html)、[Special Screen Names](https://www.renpy.org/doc/html/screen_special.html)。未安裝、執行或移植引擎；文件例程僅供研究。正式資料與程式授權仍依該專案授權及素材來源個別檢核，本文不搬入原始程式或美術。

| 已查閱的成熟機制 | 可推導的通用作者契約 |
|---|---|
| 角色分層圖像依互斥／可共存属性及條件選圖；以獨立的圖像tag參照顯示與表情，不需要為每個角色組合建一張合成圖；ATL負責位置、透明度、平行／序列及show/hide時機。 | 舞台狀態＝sceneId、人物ID及位置、姿勢／表情資源ID、層序、視覺氛圍。可先用既有立繪實現人物進出與構圖，只有確有表情需求才考慮表情層或新圖；原素材沒有相容分層不能憑空假設可拆。 |
| `with` 可將一組舞台更新配上轉場；亦有依圖層指定不同效果、可先換場再與下一段對話生效等機制。 | 不在每段台詞硬寫整個轉場程式。將有限的宣告型命令（進出場、移動、換景、表情、特寫、音訊、短特效）綁在段落或戲劇節拍，明示是否等待及如何略過。背景及人物與對話窗可各自控制。 |
| 音訊分channel及mixer，可設定淡入淡出、佇列、同步，同一曲目可依選項持續；對話及選擇的畫面由不同screen處理。 | 場景與角色表演、音效、背景音樂及對話交互各掌不同責任；保持原合法owner、曲目與播放位置，表演命令不得在重載時建立第二播放來源。選擇、Q/C/B等真實活動有各自結果及玩家狀態權威。 |
| 多重Compose/高解析遮罩可昂貴；觸發hide可能等到變換結束才卸載；原文所述限制顯示合成與生命週期須獨立管理。 | 進場／離場／回憶／夢境／音樂重設需有取消、快速推進、重載重建、缺圖備援、資源釋放及事件去重；可縮減裝飾動態，不能縮短正式活動時鐘或省略法定互動。 |

**待驗證的最小作者模型（概念，不是遊戲規格）：** 一段內容以「初始舞台＋逐節拍明確狀態差異＋玩家互動／活動引用」表示；可從同一資料推導出當前舞台，讓快轉、回溯閱讀、暫停恢復或跨場景回返有確切行為。資產指向已註冊ID、列舉命令及安全參數，不讓一般故事資料執行任意腳本或直接改任務存檔。進出場效果的影格事件與正式推進交易分開；權威不由動畫完成回呼決定。標題、演出種類、資產及具體作者工具均待遊戲設計授權。

驗收先選少量互相有差異但完全虛構的樣本：同景雙人喜劇／緊張交換視覺重心、回憶換景和色調、舞台留白及文字層次、背景樂變化、接一個外部玩法後返回；比較陳述是否需要冗長文字取代演出，人物遮擋、對白、玩家下一步、縮短／略過後能否維持合法舞台狀態。以資料手工配置時間、錯誤訊息及明確作者彈性，驗證內容量產前能力，而非交付正式故事。知識圖文互動的可讀性另見[UI與UX](../ui-ux/first-time-experience.md#首次體驗操作可發現性及內容閱讀)。

## 分層作者資料、播放時間與合成順序

2027-01-03 深化。舞台演出適用遊戲、教育互動模組、簡報、數位展覽及長篇內容編輯器。關鍵不是讓所有畫面改用專門動畫引擎，而是讓作者可以組合、預覽、重複使用及安全重建時間點，不因實作細節而改變作品。延伸[可中斷動態](../animation-game-feel/interruptible-motion.md)（處理即時互動的 C0/C1、retarget）；這裡處理作者固定時間軸、分層合成、預覽及交付責任，不重複 spring 模型。

### 成熟格式及原碼共同原理

- [glTF 2.0 specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) 的動畫 channel 指向 node/property，sampler 定義嚴格遞增時間、值與插值；同 clip 不允許重複 target，防止多重 sampler 語意不明。明確 keyframe 時刻使用原有值，區間外 clamp；STEP、LINEAR、CUBICSPLINE 意義不同，旋轉需合法單位四元數，cubic 結果需正規化。這種格式的最小互斥規則有利於跨 runtime，但若產品需同層混合，須另定 composite/weight/order 和中斷語意，而非消除所有並行效果。
- Lottie-web [v5.12.2](https://github.com/airbnb/lottie-web/releases/tag/v5.12.2) 官方 release 對應 [846dbf2a5c40df245db4307490cecae02b9dcca4](https://github.com/airbnb/lottie-web/commit/846dbf2a5c40df245db4307490cecae02b9dcca4)，固定版本原碼實讀：[AnimationItem.js](https://github.com/airbnb/lottie-web/blob/846dbf2a5c40df245db4307490cecae02b9dcca4/player/js/animation/AnimationItem.js) 將時間/影格/marker seek、播放期間累加、segment 及 renderer 影格更新分開；gotoFrame 即使是 seek 也發出影格相關事件，不能讓影格事件直接扣資源或觸發重要業務。[PropertyFactory.js](https://github.com/airbnb/lottie-web/blob/846dbf2a5c40df245db4307490cecae02b9dcca4/player/js/utils/PropertyFactory.js) 以當前 renderedFrame 取屬性值，往回跳時重設上一 keyframe／索引 cache；效果 sequential chaining 與 frame id 檢查獨立，cache 是最佳化，不是重建權威。[HierarchyElement.js](https://github.com/airbnb/lottie-web/blob/846dbf2a5c40df245db4307490cecae02b9dcca4/player/js/elements/helpers/HierarchyElement.js) 與 [TransformElement.js](https://github.com/airbnb/lottie-web/blob/846dbf2a5c40df245db4307490cecae02b9dcca4/player/js/elements/helpers/TransformElement.js) 保存父層鏈，父 transform 變更亦觸發後代矩陣更新，再按順序合成 local transforms 和 opacity。這是固定版原理確認，未安裝或執行；不是聲稱所有表達式可任意 seek 或可接受不可信動畫。該引擎有 expressions plugin，產品匯入外部內容時不應盲允許腳本／任意能力；資料型作者命令以合法欄位、資產 ID 與安全參數限制，另參考[受限匯入](../security-privacy/bounded-import-and-data-minimization.md)。
- [W3C Web Animations](https://www.w3.org/TR/web-animations-1/) 同一屬性有 effect stack、composite 不只有 replace，且依動畫類別與動畫順序組合。CSS transform matrix 的乘法不可交換；兩個效果均為 additive 不代表其先後無差。 [CSS Transforms 1](https://www.w3.org/TR/css-transforms-1/) 另指出矩陣不可逆時可能不渲染，若作品不允許不可見／翻轉，不應讓 tween 任意透過零縮放。
- [SVG 2 rendering model](https://www.w3.org/TR/SVG/render.html) 之群組 opacity、filters、mask 是作用在已合成群組結果，不必然等同於對所有子物件各乘逐一透明度。Compositing 與 stacking context 影響重疊、blend、遮罩及 render-target 開銷；不得為少一張離屏圖或純 CSS selector 便利改變語意。

### 實際瀏覽器時間軸證據

[重現](../../experiments/animation-layer-contract/README.md)、[程式](../../experiments/animation-layer-contract/probe.cjs)、[機器數據](../../experiments/animation-layer-contract/results.json)。Chromium，真 Web Animations API，80×48px 方塊、transform-origin 0 0、各1秒線性 translateX 0→100px、scale 1→2，兩效果皆 composite add，暫停後指定500ms：

| 建立順序／策略 | 最終 x 平移 | scale | 實際 rect.x／width |
|---|---:|---:|---:|
| translate 然後 scale | 50 | 1.5 | 150／120 |
| scale 然後 translate | 75 | 1.5 | 175／120 |

結果真 DOMMatrix 與 getBoundingClientRect，非單純 JS 自行模擬。對每種順序按 900→100→500→0→1000→500ms 重覆 scrub，兩次500ms 的矩陣相同；相同時間但不同 composite order 仍不同。CSS underlying translateX(10px) 再疊 translate 動畫500ms，replace 輸出50；add/accumulate 在本單一同型 transform 輸出60。這不證明一般 add/accumulate 相等；屬性、轉換 primitive 及 animation type 會決定組合方式。不可使用建立動畫的非同步回呼碰巧順序作為作者資料的隱含層級。

另驗證固定1000ms 終態的取消與 commitStyles：底層10px+100px、頂層 scale2，原畫面 matrix x110/scale2。單純取消兩段回到 x10/scale1，證明 forwards fill 不是持久資料。只 commit 底層效果但尚未取消時，底層樣式和仍活躍效果重疊，computed matrix 暫為 x210/scale2；取消底層後回到 x110/scale2，再取消頂層變 x110/scale1。若 commit 上層時，computed 暫為 x310/scale4；取消上層仍含底層暫為 x310/scale2，最後取消底層才達 x110/scale2。這些是同步 DOM 讀回的中間狀態，**不代表若在同一 task 內完成一定有肉眼閃一下**；但若中途 yield、錯誤、重複 callback、待 load 或取消，只 commit 局部效果不能保證終態。較安全的通用做法是先從合法作者狀態及確定時間計算完整基底，再同步替換受控呈現層並清除自身效果；不可順手 commit 外部擁有的動畫、不把所有歷史 forwards-fill 無限留在 effect stack。需測中斷、取消、回轉、跳段、快速重入、owner 更換及終點後的實際效果。再以真 WAAPI 將外部擁有的 move track 放在父容器，自己擁有的 scale track 放在子容器；兩者在500ms，子 rect=(150,100,120,72)。以已知作者狀態 scale(1.5)替換子基底、取消僅自己的動畫，子 rect 完全相同，自己的動畫 1→0，父動畫仍1。將父 seek至800ms，子 rect=(180,100,120,72)，證明可保持外部進程。不是要求每個 track 一個 DOM node；可用 logical layer、分開 transform channel、或具同等 owner 隔離的 renderer。此正例是固定矩陣、可預測資料，並非實際多層框架的通用 correctness 證明。

### 群組淡化實證與最小作者契約

同實驗真 SVG screenshot [group-opacity.png](../../experiments/animation-layer-contract/group-opacity.png)：白底、紅藍兩個相交不透明方塊，A 是群組 opacity .5，B 是各 child opacity .5。純紅/純藍獨佔區基本相同；重疊區 A RGB=(126,126,255)（上層藍自身合成後再整組淡化）；B=(127,63,191)（底下紅透過淡藍）。一兩碼差是此 renderer 的量化，重要的是重疊差異。劇情雙人、角色拼裝、UI 多層裝飾整體淡出若需要保持內部遮擋，不可把 group opacity 改成各 sprite opacity；如要刻意透過上層顯露底層，才選逐件淡化。顯示群組的 GPU 成本與實際引擎 compositing 路徑、遮罩、畫面解析度有關，這是像素證據非效能結論。見[透明合成](../rendering-vfx/alpha-atlas-sampling.md)、[場景主導介面](../art-direction/scene-led-interfaces.md)。

可重用的最小 author data schema：穩定 layer ID、父層（acyclic）、座標空間/anchor、獨立 z-order、群組與個別 alpha 的責任、clip duration/timing unit、合法 keyframe 值、插值、segment/marker、每個可動畫欄位的單一 target 或明確 composite order/owner。缺失或矛盾 reference、重複 keyframe 時間、非有限值、非法資產、父層循環，需在資料接入前拒絕或清楚提示。整體效果可以用 author-defined clip 組合成有特色的呈現，但不能讓 ill-defined order、任意腳本、frame/finish event 改正式資料。正常播放、seek、從新建實例直接定位 t、前後往返同一 t 在固定資料及 context 下應重現同一呈現；版本、viewport、locale、裝置資源、使用者低動態偏好若不同則明確列為 context。若時間軸涉及合法業務或進度事件，逐事件 ledger 與視覺 seek 的純預覽分流，跳過動畫不等於跳過業務。若要減少資源成本，先於相容構圖及身份保持條件下實測重用策略、dirty cache（回退／父變更時失效）與真實畫面，不需為每個角色每組表情預先輸出所有合成圖。

### 有限作者資料的自編驗證原型

在前述真瀏覽器證據外，以 [author-model.cjs](../../experiments/animation-layer-contract/author-model.cjs) 實驗一個自編 1秒舞台資料子集，三個父子 node、按時間查詢的 scale/translation/STEP opacity，合法 presentation cue marker；只支援簡單均勻正比例、平移和有限列舉，不是 glTF/Lottie parser 或正式作者工具。實際輸出 [model-results.json](../../experiments/animation-layer-contract/model-results.json) 含完整自有資料、九個時間點姿勢、錯誤分類及 marker ledger。父/子投影依共享資料、局部透明度保留至 renderer（不為省畫面直接相乘）。9次任意向前／向後求值，重訪500ms 結果完全相同、STEP 在400ms切至1、900ms切至0；反轉 layer 和 track 儲存陣列，550ms 結果亦相同，因 parent chain、z/ID排序與各 target 單一 owner 不依資料儲存偶然順序。十種反例全部拒絕：重覆 target、相同 key 時間、失效父層、cycle、未知素材、零 scale、非法 target、非法業務 marker、重覆 layer ID、超範圍 opacity。預覽直接跳到900ms 發送0次 presentation cue，合法向前播放發1次，回退不發、同 session 再跨越不重複，建立新 session 才可重播 cue。這僅證明「呈現取樣與播放 cue 分離」及明確尋址的最小可重現資料模式；實際音樂／敘事重播權利、交易收據、跨分頁、外部資料安全及獨立驗收另有權威，這個 in-memory ledger 不作業務儲存。

來源版本及授權：W3C Web Animations／CSS Transform／SVG／Khronos glTF 2.0 官方規範（授權依原頁），Lottie-web v5.12.2 [MIT license](https://github.com/airbnb/lottie-web/blob/846dbf2a5c40df245db4307490cecae02b9dcca4/LICENSE.md)；未複製第三方程式或正式美術。上述是成熟實作方式與本庫自編最小實驗，未將其當正式產品引擎驗收。

### 循環演出素材：明確模式、邊界速度與逐格取樣

作者的循環可能是原地重複（待機、水花）、累計位移重複（持續行走或旋轉相位）、往返鏡像（擺動或伸縮）、單次播放保持末端。它們不同於將任意片段直接對 duration 取餘：[Blender 4.5 固定8cb6b388](https://github.com/blender/blender/blob/8cb6b388974a817afedf1317ce26f0c75aa5f181/source/blender/blenkernel/intern/fmodifier.cc#L618-L775) 的 F-curve Cycles modifier 依首末時間與值，分別計算重複、每次加偏移及奇數週期反向；特別處理整週期邊界、反向負餘數和零時長，使用double計算週期次數防止與float餘數跨界不一致。其 [端點 handle 計算L1218–1253](https://github.com/blender/blender/blob/8cb6b388974a817afedf1317ce26f0c75aa5f181/source/blender/blenkernel/intern/fcurve.cc#L1218-L1253) 對循環端點 auto-clamp及平滑有特殊處理；[官方F-Curve Modifiers 4.4](https://docs.blender.org/manual/en/4.4/editors/graph_editor/fcurves/modifiers.html) 也說明 repeat with offset、mirror 與環形自動控制柄。這是原始碼及作者工具行為，未執行Blender，不移植其GPL程式。

自家作者QA宜依模式檢查：原地重複需首末值相同（C0），速度也需符合作者意圖（若要求C1，兩端速度同向同值）；偏移重複需首末位置差符合每循環偏移、速度連續；mirror雖在位置上可連續，但折返處速度反向，若要求平滑折返速度必須為0。原創反例 f(t)=t(1−t)，t∈[0,1]：首末值皆0但斜率由−1跳為+1；另一例 f(t)=t² 輸入鏡像循環，t=1前後斜率由+2跳為−2。若片段本來蓄意停頓、衝擊或突變，不該自動強制平滑；有根運動/正式座標時，僅保存作者相位及姿態，不因畫面重播增加世界位移。旋轉應按等價方向和遊戲需要區分圈數、最短角路徑，不能直接當一般純量裁切。

離散影格循環也有首末取樣契約。若 1 秒循環的24fps素材按0/24..24/24匯出25格，且首末本為同一姿勢，直接25fps全播或24fps每格播放都會造成原循環時長或接縫停留錯誤；以[0,T)取24格可表現該定義的1秒週期，若最後格是姿勢不同的必要終點或作者刻意hold，則不應刪。驗收同時檢查解析度、父子層/錨點、持續時間、首尾相鄰位移/速度、低幀速、背景恢復、前後向seek、多循環和指定播放次數；以真實畫面感受判斷是否抖動、停頓或突變，數學連續只證一部份品質。長時間時計回繞另見[程序化特效](../rendering-vfx/procedural-effects.md)。
