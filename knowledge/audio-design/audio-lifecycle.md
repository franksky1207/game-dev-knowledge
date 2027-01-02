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
