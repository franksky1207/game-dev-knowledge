# 音訊生命週期、混音與聲部預算

## 音訊是情境中的資訊及情緒，不是每事件必播放一聲

聲部與音效數量不是品質。先將背景音樂、環境音、敘事／語音、操作確認、重要警示與高頻裝飾效果分成可控制的混音群組。玩家可個別調整有價值的控制；一個明確情境控制BGM的意圖，子畫面只更新實際需要的內容，避免在快速開關視窗、連續研習或過場中頻繁重新播曲。聲音狀態、遊戲正式狀態及畫面生命週期分離；音訊失敗不應回滾合法遊戲結果或阻止非音訊必要操作。聲音是其中一條回饋管道，重要狀態須有視覺／文字等可理解的補充。

- 分開播放意圖、取得播放權限、實際資源就緒、現行播放及音量自動化。瀏覽器未允許自動播放、解碼失敗、載入過慢、靜音或 owner 失去權限不是同一件事，UI不該只以「已發出 play」判定正在播放。
- 每次情境取得新的生命週期代號，載入、解碼與淡化回呼在實際發聲或修改狀態前核對 owner及代號；過期結果只能釋放自身資源。背景音樂切換以目標為單一意圖，若同曲、同情境及合法音量不變，保留當前播放位置。不較高優先的臨時浮層任意奪取音樂。
- Web Audio context 可共用；AudioBuffer可重用，但已播放過的AudioBufferSourceNode不能再次start，需另建source而非重新下載解碼。長音訊可能採串流而非全放記憶體。估算解碼 PCM（聲道×取樣率×秒數×每樣本bytes）不同於壓縮檔案容量。暫停、停止、卸載、暫時靜音和資源釋放要分清，並測背景、返回、音訊route改變、重載及慢網路。

## 成熟技術與可追溯原理

2027-01-02 查閱，未安裝第三方、不使用外部音樂或音源。

- [Howler.js v2.2.4 固定原碼](https://github.com/goldfire/howler.js/tree/003b917c40cb41cf382ba47ae0ed7a35ca2abe76)，[MIT LICENSE](https://github.com/goldfire/howler.js/blob/003b917c40cb41cf382ba47ae0ed7a35ca2abe76/LICENSE.md)。在 [howler.core.js](https://github.com/goldfire/howler.js/blob/003b917c40cb41cf382ba47ae0ed7a35ca2abe76/src/howler.core.js)：
  - `_unlockAudio`（301起）將使用者操作、空白buffer及HTML5音訊pool啟用分開，`_autoSuspend/_autoResume`（461/514起）處理閒置suspend及非同步suspend期間新播放意圖。
  - `fade/_stopFade`（1295/1413起）Web Audio模式使用native ramp，HTML5需另路徑；停止舊fade時v2.2.4會設定到舊目標值再發fade事件。是否產生可聞跳變要依實際連續呼叫和音源測，不能直接宣稱該版庫有普遍bug。若應用需要平順打斷，另驗保持當前有效增益及舊回呼隔離。
  - `_inactiveSound/_drain`（2055/2074起）重用結束聲部，移除多餘閒置聲部；這個pool大小不是同時聲部硬上限，滿載仍可建立新聲部。善用重用與真正的 admission/eviction 控制兩種責任。
- [W3C Web Audio 1.0 Recommendation](https://www.w3.org/TR/2021/REC-webaudio-20210617/)及[Chrome 自動播放政策](https://developer.chrome.com/blog/autoplay/)說明使用者操作、context狀態、音訊時鐘與AudioParam automation。Chrome的規則及版本不能視同iOS；先 feature detect 實際API及state，尊重autoplay政策與使用者靜音。1.1工作草案仍非所有正式瀏覽器已實作的契約。
- [Unreal Engine 5.9 Sound Concurrency](https://dev.epicgames.com/documentation/unreal-engine/sound-concurrency-reference-guide?application_version=5.9)的正式文件分別處理每組聲部上限、所有者範圍、重觸發間隔、優先規則、音量縮放、被淘汰聲音淡出時間。這是設計參考，非已測原始碼或移植第三方函式庫。
- [ITU-R BS.1770-6](https://www.itu.int/rec/R-REC-BS.1770-6-202612-I/en)（2026-12版，官方索引查閱）：節目響度/true peak為標準化量測，與單樣本peak或RMS差別很大。此輪不實作LUFS或true peak算法，也不讀取其他作品音訊；規格文本授權不得視同開源程式。

## 漸變、相位與打斷

兩路訊號的混音平方期望是 (g_A^2 E[A^2]+g_B^2 E[B^2]+2g_Ag_B E[AB]\)。因此「等功率」僅在近似不相關、能量相近時保持整體功率；高度相關訊號可能提高峰值，反相可能抵消。線性crossfade即便兩增益相加為1，獨立訊號的中點功率仍低約3dB；同訊號線性才保持幅度不變。不可把相同曲目與不同曲目的任意切換都套同曲線，留峰值headroom、監控混音中間狀態；以音訊時鐘進行增益automation，避免以主畫面每幀callback當音訊時鐘。

轉場可被打斷時，應從正在使用的包絡值續接到新目標，而不是跳到舊曲線的終點或重置成0。按API支援程度採 `cancelAndHoldAtTime` 或明確管理並重建可證正確的包絡；`cancelScheduledValues` 單獨使用可能移除正在形成斜率的未來事件，造成預期曲線變化。若需要跨平台 fallback，先用小情境驗證每種曲線的中斷時點與音量狀態，不能從單一linear模型推廣到任意曲線。

## 高密度事件與聲部管理

固定聲部數量的先到先得策略可能將高價值提示全阻塞。先保護重要操作回饋，其次限制同類高頻裝飾聲音：重觸發間隔、批次聚合或代表性音效、按來源／群組／全域預算分層限制，必要時低優先聲部退場並短淡出。優先度代表玩家可辨識資訊而非聲音本身音量或稀有度。淘汰過程中額外fade尾端仍會消耗物理聲部，邏輯count與實際同時render source不可混同；密集交疊的真正音量峰值、心理疲勞及裝置成本須另測。當重要聲音也超容量，必須有可辨識其他通道或合理聚合，不能假稱priority必保全部。

## 本庫隔離證據

[音訊包絡與聲部實驗](../../experiments/audio-envelope/README.md)：Chromium OfflineAudioContext 實際渲染48000樣本（無播放、無音檔），不相關合成噪聲的線性中段相對單路−2.919dB、等功率＋0.077dB；同訊號為0及＋3.001dB，反相中間大幅互抵。先cancel再set未來linear ramp的幅度在切點跳0.4，hold或預先重建精確斜率約0.000021。此為離線預排及數值取樣，不等於即時播放過程取消或真人聽感的驗收。合成事件401筆，先到先得上限6錯過全部13警示；優先淘汰／重觸發皆保13，重觸發降低無用發聲；刻意添加10個同時警示仍丟5個。證明預算及訊息重要性要一起評估，而不是這組數值應用到任何產品。

後續實際採用需要同合法情境比較重複播放／音量狀態、被打斷的曲線、聲部峰值及尾端、真正混音聽感、資源記憶體與p95、先解鎖再異步載入／換場、視窗返回與音量偏好。以短代表情境加極端事件測試，不因背景音樂聽見就宣稱所有音訊正常，不以離線數值冒充手機真機或音樂品質。

## 重要提示的跨通道語意、單聲道與環境降階

2027-01-03 研究。遊戲、教育工具、App、互動網站及資料視覺化都可能使用提示音。玩家可能只有單邊耳機、mono 設定、聽力差異、靜音、嘈雜公共場所或其他音訊掩蔽。[Xbox Accessibility Guideline 103](https://learn.microsoft.com/en-gb/gaming/accessibility/xbox-accessibility-guidelines/103)、[Xbox Accessibility Feature Tags](https://learn.microsoft.com/gaming/accessibility/accessibility-feature-tags)、[WCAG 2.2 1.3.3 Understanding](https://www.w3.org/WAI/WCAG22/Understanding/sensory-characteristics.html) 與 [Apple HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility?changes=_6) 建議關鍵資訊不要只依賴單一感官特徵，另依產品提供自然文字、視覺／語音標示或合適 haptic。WCAG 1.3.3 是操作指示，非要求所有裝飾性音樂逐聲描述；本處不是宣稱任何遊戲已合規。

### 先分類語意，再決定路由

- 可失去的環境裝飾與氛圍，不必重覆顯示所有風聲、聲響。
- 可選擇的定位線索；空間音可增添沉浸感，若攸關操作，需有適合的替代方向資訊。
- 涉及時間、交易、安全或必要回饋等關鍵事件，需由同一合法事件權威提供各通道，辨識類別、對象、所需動作；避免只顯示無語意閃爍或只播聲音。靜音不應影響合法結果，也不能因給予多通道回饋重複結算。與[領域事件](../game-systems/authoritative-events.md)、[操作連續性](../ui-ux/interaction-continuity.md)共用 owner 和生命週期。
- 重要事件可採中央或雙通道皆可辨識的核心短音，方向及裝飾另加；不要只靠左右 pan 或反相立體擴張承載唯一識別訊號。不同語意不應只改音量。語音導航、學習口語回饋另須可停、重播及文字內容。

雙聲道 L/R 常以 M=(L+R)/2 合為單聲道；反相會完全抵消，若只有一側有訊號，合併約半幅（−6.02dB 相對原單路）；同訊號維持幅度。對相同頻率正弦但時間差 τ，合併振幅比 |cos(π f τ)|，多頻率內容形成依頻率的衰減。Web Audio [1.0 REC 2021 channel mix](https://www.w3.org/TR/2021/REC-webaudio-20210617/#ChannelMixing) 區分 speakers 與 discrete，後者 2→1 只保留第一聲道，不是可及 mono mix。裝置、OS、耳機可能另有 downmix 或處理，需逐路徑驗證。增加音量不能復原已抵消訊號；保持原有藝術資源、規劃 mono-safe 核心 cue，只有實證必要才提供獨立 mono mix 或重要音效控制。

### 實際 Web Audio 隔離驗證

[程式](../../experiments/mono-feedback/probe.cjs)、[數據](../../experiments/mono-feedback/results.json)、[重現](../../experiments/mono-feedback/README.md)：自編非音樂500Hz 校驗波形，48kHz/100ms，左右幅度0.2；OfflineAudioContext 1ch，GainNode channelCount=1、explicit，對照 speakers/discrete，分析中央80ms排除 delay 起點。

| 左右來源 | speakers mono RMS | discrete mono RMS |
|---|---:|---:|
| 完全相同 | .14142 | .14142 |
| 左有／右無 | .07071 | .14142 |
| 左無／右有 | .07071 | 0 |
| 精確反相 | 0 | .14142 |
| 相差1 sample | .14135 | .14142 |
| 相差48 samples =500Hz 半週 | 約1.9e-16 | .14142 |
| 反相500Hz 裝飾，兩側均加入1100Hz 核心校驗訊號幅度.08 | .05657 | .15232 |

另用實際 StereoPannerNode 對同一 mono 校驗訊號設 pan −1/−.5/0/.5/1，經 stereo renderer 再 speakers fold-down。中心兩路 RMS 各.10000，fold-down .10000；全左／全右單路.14142、另一側近0，fold-down .07071；半左／半右大路.13066、小路.05412，fold-down .09239。符合 [Web Audio StereoPanner](https://www.w3.org/TR/2021/REC-webaudio-20210617/#stereopannernode) equal-power 的路由特性，證明 stereo 總功率穩定不等於再混 mono 的幅度穩定。對重要操作資訊衰減，首選可辨識核心而不是所有空間位置同時提音量，避免 stereo mix 過載。

最後一例核心訊號在 mono 仍有原始 RMS (.08/√2)，裝飾抵消。這不代表1100Hz是最佳真人提示頻率。全程未播放、未產製音樂或音檔。只證明路由及 phase 反例，非 masking／真人聽力、真機、手機喇叭、haptic 或產品 UX 驗收。正式應用需以實際有權資源及代表性長場景比較 stereo、mono、左右各自、靜音、背景音峰值及真人辨識；不以 RMS 門檻冒充可及性。

## 音訊重複、合法播放位置與壓縮資料邊界

Web Audio 1.0 [REC looping](https://www.w3.org/TR/2021/REC-webaudio-20210617/)：AudioBufferSourceNode loopStart/loopEnd 以來源 buffer 時間（秒）指定，與 playbackRate 不同責任；fractional sample frame／變速涉及插值。循環至少有三個問題：引擎是否準確重覆區段、編解碼與容器是否正確重建原始時間線、波形／聲場／敘事節奏是否自然銜接。準確重覆有瑕疵的邊界不等於無縫。來源 offset、長度及 resampled buffer 的 sampling rate 均應驗證，音訊 owner 應保留實際播放位置，不能只用 elapsed wall-time。

### 接點幅度與斜率

前後樣本差異或斜率突變可能造成短暫 transient；同一零交越也可能有方向不同，不能單用首尾值認定無縫。多聲道都要看，真實尾韻、節奏及空間仍需聽感。依來源挑合法接點，必要時評估 overlap-fade 或 intro/loop 分段，不能以簡單 overlap 任意改變要求精確同步的時序。

[Chromium loop 探針](../../experiments/audio-loop-integrity/loop-probe.cjs)以非音樂500Hz/48kHz 0.2幅度正弦（每週96樣本），OfflineAudioContext 渲染15000樣本；loopStart=0，以4800、4824、4848 sample 的 loopEnd 比較。遠離接點最大相鄰差 .01308、最大二階差 .0008564。[數據](../../experiments/audio-loop-integrity/loop-results.json)：

| loop 長度 | 接點絕對跳步 | 接點最大二階差 |
|---|---:|---:|
| 4800（整週期） | .01308 | .000056 |
| 4824（多四分一週） | .19957 | .21265 |
| 4848（多半週） | .01308 | .02616 |

三次重覆接點值相同。4848 的相鄰跳步與正常週期一樣但斜率方向翻轉，故「選兩個零交越」或只限制跳步會漏部分異常。單頻校驗二階差不是人耳 click 感知或通用音效品質閾值。參見上面的漸變／相位及[模擬時間、呈現時間](../animation-game-feel/simulation-presentation-time.md)。

### AAC / 容器時間線不是裸 PCM

[Apple AAC encoding background](https://developer.apple.com/documentation/quicktime-file-format/background_aac_encoding) 和 [Audio Queue compressed looping](https://developer.apple.com/library/archive/qa/qa1636/_index.html) 說明 encoder priming 與 remainder；可由容器／時間線資訊表示，依 codec、encoder、packaging、decoder 行為而變，勿以歷史固定樣本數當一律契約。若瀏覽器解碼已去除 priming，再人工跳過會截斷聲音。

[ffmpeg 校驗](../../experiments/audio-loop-integrity/probe.py)用1秒48kHz（48000樣本）的非音樂正弦＋固定 seed 噪聲標記，自產暫存 PCM，以 FFmpeg 7.1.6 native AAC 128k 編成 m4a（MP4 container）與裸 ADTS，分別解碼 raw float32，差分歸一化相關找最佳 delay。暫存音檔全部自動刪除，只有[metadata 與結果](../../experiments/audio-loop-integrity/codec-results.json)：

| 容器 | 解碼樣本數 | 相關對齊 delay | 預期真訊號後多出的樣本 |
|---|---:|---:|---:|
| M4A | 48128 | 0 | 128 |
| ADTS | 49152 | 1024 | 128 |

最佳相關 .717544（有損不要求逐樣本一致）。M4A 首包有負 PTS -1024 與 Skip Samples 1024，ADTS 無等效首包 side-data；此 FFmpeg 解碼路徑處理開頭但仍有額外尾樣本。為驗證是否可外推瀏覽器，另將同次生成素材直接交 Chromium 的 OfflineAudioContext.decodeAudioData（[實測程式](../../experiments/audio-loop-integrity/browser-decode.cjs)、[browser-results.json](../../experiments/audio-loop-integrity/browser-results.json)），使用 48kHz 與 44.1kHz context，WAV 原始參考亦由同路徑解碼並對齊：

| Context sample rate | WAV 參考 samples | M4A samples／delay／extra | ADTS samples／delay／extra |
|---|---:|---|---|
| 48000 | 48000 | 48000／0／0 | 49152／1024／128 |
| 44100 | 44099 | 44099／0／0 | 45158／941／118 |

48kHz M4A 在同一來源、不同 FFmpeg CLI 與 Chromium decoder 路徑，尾樣本處理結果不同；44.1kHz 又有重採樣的數量及 delay 改變，甚至原48kHz一秒 WAV 參考在此 Chromium 返回44099 frames（不能因理論44100就強制補一個sample）。**此 Chromium offline decode 測得 M4A 可直接還原相對 WAV 時長和對齊，若再硬裁1024開頭或128尾部就是破壞合法資料；ADTS 保留 padding/priming。** 不代表所有 M4A、AAC encoder 或 Safari/iPhone 同行為。正式應用須核對原始 PCM 長度、容器/實際解碼、真實 loop seam、不同裝置、前景背景與使用者操作；瀏覽器流媒體和 AudioBuffer 解碼路徑分開驗證。無須重製已合格原有音樂。
