# Game Feel：回饋強度與可辨識的節奏

- [Pichlmair、Johansen，Designing Game Feel: A Survey](https://arxiv.org/abs/2011.09201)，2020預印本／IEEE TG 2021，DOI 10.1109/TG.2021.3072241，整理200多個學術與業界來源。區分物理感調校（可預測的物件及運動）、事件放大（玩家看得懂且感到重要）及支持意圖（系統協助執行玩家原本想做的事）；不能把Game Feel縮成畫面抖動。文獻分類不是受試者試驗或特效強度配方。
- [The effects of juiciness in an action RPG](https://doi.org/10.1016/j.entcom.2020.100359)，2020，開放取用原論文（[實際讀取研究方法及結果](https://www.sciencedirect.com/science/article/pii/S1875952118300879)）。N=3,018美國AMT參與者隨機分派四種相同遊戲的視聽回饋強度；另119人先看影片核對感受量級。中等／較高優於無及極端回饋，遊玩感、內在動機與實際行為均有差異；玩家體驗多變量效果量partial η²=0.004，部分項目雖顯著但效果小。受試、遊戲、螢幕、實驗長度與回饋混合條件限制外推，未比較所有遊戲類型或長期留存、學習與手機；不據此定義全體玩家喜好、hit stop毫秒或音量最適值。

實務上將事件回饋分為原因與確認、大小與重要性、失敗／代價、結果與下一步，先保留可辨識的核心回饋，再依重要性增加短暫的局部表演。建議用同一合法事件播低、中、較強三候選，玩家輸入與權威結果不變；少量代表的連段、密集敵群、首領、升階與特殊成就，核對是否遮敵、傷害來源、重要資訊、聲音疊加或過度震動。普通日常回饋短且可預期，重大里程碑可有差異，長期疲勞以人真實反覆體驗而非假設或在線時數評估。Hit stop若會變動權威時鐘、稱重、碰撞、輸入或攻擊時序，已非純演出，必須經正式設計驗證及裁決；本庫未實測這些候選。既有視覺代理的防重疊、來源及事件驗收條件不變。

## 聲畫回饋的兩種時間意義：收到動作、發生結果

Duan、Macklin、van Buren 的 [Immediate Auditory Feedback Speeds Visuomotor Delay Adaptation in Video Games（CHI EA 2026，CC BY 4.0）](https://doi.org/10.1145/3772363.3798405) 是兩個預註冊瀏覽器時機任務，N=400與300，分別加120ms與200±33ms視覺／動作延遲。相對在延遲畫面結果時才播放回饋，於輸入登記時立即給聲音使適應所需試次由6.48→4.99、6.30→4.86，效果量d=.26／.31；第二任務的分數下降沒有顯著差別。此為短時間、特定鍵盤操作、通過音訊檢查後的受試者，非通用多人網路遊戲、真機聲光同步或長期滿意度驗證；不應假設聲音可代替所有視覺及觸覺回饋。

有兩個不同事件要辨識：收到按鍵、動畫開始或命令待處理的**即時操作回饋**，以及真正命中、取得、成功、付款或錯誤的**權威結果回饋**。前者有助建立控制感並讓使用者知道按鍵被辨識，但不能讓玩家誤以為交易、獎勵或命中已發生；有效預測、提交與拒絕各有合理演出。物體撞擊聲可與畫面接觸同步，操作本身的節奏提示則不必等到畫面結果。若為保持動畫聲畫同步而延遲所有操作回應，兩種責任容易被混合。靜音或無聽覺時，必要訊息須有可見或其他適當替代，詳[音訊生命週期](../audio-design/audio-lifecycle.md)及[模擬呈現時間](simulation-presentation-time.md)。

W3C [Web Audio 1.0 getOutputTimestamp 契約](https://www.w3.org/TR/2021/REC-webaudio-20210617/#dom-audiocontext-getoutputtimestamp) 以音訊輸出附近的估計時點對應單調 performance clock，不等於 currentTime 運算時間，也非喇叭／耳朵的物理量測。其時間映射只宜用最近輸出點的近似，規格明確要求不能將 currentTime−contextTime 當可靠 output latency；outputLatency 是估計值，不代表完整輸入至聽見。不得拿尚未初始化、暫停時保留的舊 timestamp 直接排畫面或重播過期效果。

2027-01-03真Chromium headless隔離靜音 context 探查（無素材、無音訊播放內容）：普通使用者點擊後建立48kHz AudioContext，未處理音訊前兩個 timestamp 欄皆0；兩次100ms觀察時 currentTime=.112/.210667s，輸出 contextTime=.070222/.170393s，兩者差41.78/40.27ms；回報的 outputLatency 卻均32ms、baseLatency約10.02ms。suspend() 後等150ms，performance clock前進151.6ms，而兩個 audio 時間及輸出 timestamp 沒有變化；resume() 再等100ms才有新的對應樣本。可用空音訊圖、上述順序與 getOutputTimestamp()、performance.now() 重現；每次數值可能不同。這只支持瀏覽器時鐘與暫停的實作差異，不代表實際音響延遲或所有瀏覽器表現。

對正式同步，應保存事件ID、owner／世代、真正相依的時計域、期限與重播規則。需要對齊已排定的聲音及動畫時，使用新鮮的對應 timestamp、核對支援狀態；恢復、輸出裝置改變或長時間不可用時重建對應。過去結果若已失去當下語意，依設計捨棄或合併其裝飾，不在解鎖音訊後連續播放所有過期擊中特效。不能用過期回饋調整權威命中或時間。真機驗收另用實際聲光／輸入捕捉（或自願真人實玩）區別設備延遲、估計偏差、可辨識性及操作表現，勿由本機 API 數值推論聲畫同步已通過。

## 音訊資訊的等值替代，不是把所有音效名稱排成跑馬燈

2027-01-03 查閱 [XAG103 多通道提示](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/103)、[XAG104 字幕與聽障字幕](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/104) 與成熟遊戲文件。XAG104 的 Minecraft 範例展示環境聲文字及左右來源箭頭，Gears 例呈現遠端通訊特徵以補充看不到說話者的資訊；這些是官方案例證據，未執行實際遊戲。字幕是對話文字，聽障字幕還包括有價值的非語音事件（例如門打開、腳步來源）。聲音替代須保留玩家獲得資訊的條件及不確定性，而非單純播放較高密度訊息。

以「事件意義」決定投影，而非有無音檔：

| 事件性質 | 可能的等值投影 | 應避免 |
|---|---|---|
| 重要聲音帶有方向、機會或危險 | 來源方向、可辨識類型、短標籤；依相同可感知條件投影 | 直接顯示被遮住的具名角色／真實座標，超過聽聲玩家原本可知資訊。經聲學通道傳來的聲音不等於直接發聲實體位置。 |
| 人物對話、劇情背景訊息 | 說話者、對話內容、必要的聲音特徵／來源方向、可調閱讀對比 | 單靠顏色辨認角色；聲音破音或遠距仍把全部劇情細節直接揭露。 |
| 操作、得到物品、狀態確認 | 原本的狀態／成果介面、動作回饋；靜音仍可清楚知道效果 | 每次按鍵都再加字幕，重複已清楚可見的資訊。 |
| 裝飾、氣氛、重複背景 | 可選敘事／環境字幕，事件分組及淡出 | 每一動畫影格、混音層、重複音效都生獨立訊息，淹沒重要提示。 |

實讀兩種成熟工程取捨：

- [The Dark Mod字幕文件](https://wiki.thedarkmod.com/index.php?title=Subtitles) 以音檔對應字串或時間分段可涵蓋各類音效，並依 story、speech、effect 分級選擇顯示。文件記錄2.11的核心音效字幕尚缺、2.12加入短字幕最低停留時間及延長；不將歷史說明當最新完整支援。官方文件也說明純音檔對照無法理解世界實體、腳本與玩法；這是適合可重用媒體字幕的低耦合方法，對有視野、來源方向、權限與遊戲條件的提示則仍需事件語意。
- 實際讀取 Valve Source SDK固定 [93cc9fd08e7fcf31c91429bedf205f4d369eadea](https://github.com/ValveSoftware/source-sdk-2013/tree/93cc9fd08e7fcf31c91429bedf205f4d369eadea) 的 [hud_closecaption.cpp L34–39](https://github.com/ValveSoftware/source-sdk-2013/blob/93cc9fd08e7fcf31c91429bedf205f4d369eadea/src/game/client/hud_closecaption.cpp#L34-L39)（可切對話及音效字幕、有前置及停留時間），[L2464–2505](https://github.com/ValveSoftware/source-sdk-2013/blob/93cc9fd08e7fcf31c91429bedf205f4d369eadea/src/game/client/hud_closecaption.cpp#L2464-L2505)（同token同tick去重，部分字幕可定義最短重複間隔，後續才傳入字幕處理）。[Source 1 SDK授權](https://github.com/ValveSoftware/source-sdk-2013/blob/93cc9fd08e7fcf31c91429bedf205f4d369eadea/LICENSE) 非一般MIT開源授權，有限於Source修改遊戲等限制；僅閱讀技術取捨，不使用、不複製、不移植原碼，未執行引擎。token去重可降低字幕噪音，但若同時兩個不同方向的聲音共用token，未必適合一律合併；現代使用者意圖應按實際事件、來源扇區與語意決定。

跨專案實作可採「正式事件 → 可感知性投影 → 文字、圖像、聲音、觸覺／狀態各通道」，各通道使用同一語意及作用域；使用者關閉聲音不應關掉必要的文字／視覺提示，預載／重播音檔也不能重複觸發正式事件。持續性危險用狀態圖示、離散事件字幕去重、對話依閱讀需要保留；替代形式維持[音訊生命週期](../audio-design/audio-lifecycle.md) 的時間與owner契約，亦遵守[動態狀態](../ui-ux/status-feedback.md) 不任意搶焦、不把每一個重複提示放入 live region。字幕顯示選項不能使玩家無意間關掉唯一能做決策的訊息。

驗收應以相同可感知事件序列，比較正常音訊、完全靜音、多來源同時發生、左右來源同token、幾何或遮蔽條件改變、角色切換、音樂重播、暫停／快速切換及字幕高字級：玩家是否仍能作出同樣合法決策、是否出現新透露資訊、重要提示是否被重複通知淹沒、字幕有無遮住必要操作。不是要求所有系統都採字幕，也不預設所有聽覺差異能機械轉成精確方向。以上為外部來源及原碼推導，尚無正式產品／真人聽障使用者實證。
