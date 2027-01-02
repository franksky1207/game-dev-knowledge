# 模擬時間、呈現時間、牆鐘與中斷：流暢度不應改變結果

> 證據：Godot 4.4.1-stable 與瀏覽器規範／官方文件、Gaffer 開發者實作文章；自創合成數值實驗。未以實際 Godot 專案、真人操作、真機或正式產品進行驗證。

## 一、先決定時間責任，再選技術

持續互動或時間敏感產品通常存在不同時間：

| 時間 | 誰使用 | 不能混成同一份 delta 的理由 |
|---|---|---|
| 權威模擬／事件時計 | 碰撞、計時、命中、腳本或統計模型 | 顯示器刷新率不應改變同一合法輸入的結果；必要時固定 tick 或離散事件時間 |
| 呈現／補間時計 | 角色位置、效果、走路／UI 過渡、攝影機，讀取已提交的狀態 | 高刷新時每幀移動幾個 pixel 應一致，不擅自預告尚未發生的權威收益；視覺可延遲、修正或淡出 |
| 單調量測時計 | 幀間隔、運算及輸入反應量測 | 系統行政時鐘被調整時不應產生負 dt；瀏覽器可用 performance.now 或 rAF timestamp |
| 牆鐘／日曆時計 | 每日重置、合法離線期間、現實日期 | 與畫面是否顯示無關；須有時區、時鐘異常、保存與重放政策；不可拿 animation callback 次數當牆鐘 |
| 使用者意圖的生命週期 | 暫停、關閉、快速切畫面、取消舊任務 | 中斷是否繼續、是否追趕取決於產品契約；不應由掉幀、瀏覽器背景節流或畫面刷新自行決定 |

這是跨領域設計，不要求所有數學都固定 tick。例如閉式公式可直接按可信 elapsed 計算；排程/事件式模擬可在事件時間處理。不依賴逐幀積分者無需為了形式統一引入 tick。

## 二、固定步進與插值

固定步進的概念演算法：

- 將真正允許模擬前進的時間累加，累積 >= h 才執行一次權威 step(h)，提交 previous/current snapshots。輸入也要以明確時間或命令序列送進對應 tick，不能每一 render 都重複觸發。
- 剩餘時間 r∈[0,h) 時，呈現 alpha=r/h，以 (1-alpha)×previous + alpha×current 估計平滑位置。這是在已知兩個狀態之間移動，約比即時時間晚一 tick；並非當前權威座標。
- 瞬間傳送、場景重建、重播跳到新時間、物件首次建立等不連續事件，須將 previous=current=有效新狀態，清掉舊畫面及世代 token；否則補間會造出未經過的幽靈路徑。
- 布局、遮擋、接地錨與視覺碰撞代理以同一份呈現 snapshot 計算；真正 hit test／傷害／交易仍取權威。若指標跟隨物件，要同步呈現座標但在執行時重新驗證合法狀態。
- 不內插 ID、次數、刪除／出生／拾取事件等離散狀態。旋轉需處理最短路徑及合適的 transform／quaternion 補間，不能一律逐欄位線性內插。

插值降低位移階梯，不保證改善所有畫面延遲。輸入到呈現反應很敏感（如游標、競速相機）可考慮以高頻輸入做獨立視覺代理、提高 tick 或針對性關掉插值；不得以預測命中替代權威。固定 tick 也不是位元級跨裝置決定性的充分條件，還需隨機種子、運算順序、浮點及平台差異、輸入序列與狀態一致性。

## 三、掉幀與背景不是同一件事

若每個固定 step 比 h 還久，硬補所有欠下時間將形成更多欠債；Gaffer 開發者稱為 spiral of death。應定義 max steps、保留或放棄 debt 的合法策略，但不得無聲丟棄已承諾的收益或跳過玩家應得事件。

| 情境 | 合理策略與風險 |
|---|---|
| 可中斷模擬，例如暫停型遊戲／動畫 | 背景或明確暫停可凍結時計，恢復時重設 timestamp；無須補畫全部漏掉影格 |
| 短暫卡頓且要維持模擬一致性 | 限定每幀最多 N ticks，保留 debt 直到追平；追不回時明示慢速/同步策略，不用無上限 while loop |
| 只呈現當前已正確計算的狀態 | 可以直接跳到正確時間點、捨棄多餘裝飾動畫，不能跳過領域事件 |
| 仍會累積真實時間的活動 / 離線資料 | 按權威牆鐘／事件時間獨立結算，需測時間異常、原子保存、重入、取消及重播；不由渲染 clock 推測收益 |

Godot 4.4.1 的 MainTimerSync 由 elapsed 及 accumulator 計算 physics_steps 與 interpolation_fraction，其 main loop 再限制 max_physics_steps_per_frame。這證明成熟引擎也需要實際政策，而非理想無限追趕；不能直接把 Godot 的具體時間丟棄規則當為任一產品可承諾之政策。Godot 文件建議插值下把 physics transform 的更動放在固定 tick，測試時故意暫改成 10 ticks/s 找問題；所查 SceneTree 初始化 physics interpolation 時會關閉干擾插值的 jitter fix。RendererCanvasCull 對上一/current transform 插值、對 discontinuity 將上一 transform 設成 current，並先做插值座標再 Y-sort，避免深度排序與位置跨時間。

瀏覽器 requestAnimationFrame callback 的時間戳不是固定 60Hz；同 frame 多 callback 時間戳可相同，背景頁面多數情境被停止或節流。應按 timestamp 再設明確 visibility/pause 策略，不能以 1/60 固定時間乘上實際被執行的 render 次數，否則高刷新會跑快、低刷新會跑慢。DOM 中容易只改 compositor 的 transform/opacity，仍需量測 paint/composite 及真正呈現；UI 過場與權威狀態應分離。

## 四、自創合成實驗

可重現程式、資料與重現方式見 [presentation-time 隔離實驗](../../experiments/presentation-time/README.md)。固定種子 1729，四種顯示時序（30/60/120Hz 及隨機 5～33ms 加週期 95ms 掉幀），各 10 秒，同一簡化振盪器（自然角頻率 4 rad/s；symplectic Euler）與獨立的恆速 120 px/s：

| 時序 | variable dt 振盪器終點誤差 | fixed 10ms 誤差 | hold 位置階梯誤差 p95(px) | hold 速度誤差 p95(px/s) |
|---|---:|---:|---:|---:|
| 30 Hz | .070265 | .016855 | .80004 | 24.00144 |
| 60 Hz | .030189 | .016855 | .80004 | 48.00144 |
| 120 Hz | .013779 | .016855 | .99996 | 120 |
| 抖動／漏幀 | .127504 | .016855 | 1.14792 | 120 |

四時序 fixed-step 的終點、能量漂移及零點穿越事件時間完全一致，但 120Hz variable dt 在此例的終點誤差甚至較小；所以「fixed 一定更準」是錯的，它提供本例中可重現的積分步序與相同事件時序。插值恆速在對應延後 10ms 的時間點誤差為零，**不是與即時位置零延遲**（固定120 px/s 時仍晚約1.2px；真實掉幀也不會憑空出現漏掉的畫面）。傳送 10→1000px，alpha=.8 時舊狀態插值會顯示 802px，重設後正確 1000px。2 秒卡頓，10ms tick 之 200 次追趕、8 步限額留 1920ms debt 或明確捨棄、蓄意暫停 0 步的結果可分辨。

限制：只是一維合成數學，非真實碰撞、完整 Godot 模擬、遊戲引擎基準、畫面 perceptual jitter、輸入延遲或硬體耗電；沒有實測程式運算耗時。固定步長 10ms、步數上限 8、速度或停頓長度都是實驗條件，不是產品推薦值。

## 五、驗收原則

固定合法輸入序列，比較 30/60/120Hz 與抖動、CPU 限速、背景暫停重入、時鐘調整、裝置旋轉、快速進出、物件傳送／刪除重生。記權威 hash／事件順序與領域狀態差異、補間延遲與實際輸入到畫面反應、越界／幽靈路徑、實機幀間 p50/p95 及 long frames。不要只看平均 FPS 若單次 300ms hitch 會破壞感受；不把數學一致性冒充真人體驗通過。

## 來源與版本

查閱日期 2027-01-02，原始碼僅閱讀，未執行第三方。

- Glenn Fiedler，[Fix Your Timestep!](https://gafferongames.com/post/fix_your_timestep/)（2004 年開發者文章，固定步進、accumulator、插值及追趕限制；網頁非本庫程式授權來源）。本庫實驗獨立撰寫，未複製範例。
- Godot 4.4.1-stable 固定 [49a5bc7b616bd04689a2c89e89bda41f50241464](https://github.com/godotengine/godot/tree/49a5bc7b616bd04689a2c89e89bda41f50241464)，[MIT license](https://github.com/godotengine/godot/blob/49a5bc7b616bd04689a2c89e89bda41f50241464/LICENSE.txt)；實讀 [main_timer_sync.cpp](https://github.com/godotengine/godot/blob/49a5bc7b616bd04689a2c89e89bda41f50241464/main/main_timer_sync.cpp)、[Main::iteration](https://github.com/godotengine/godot/blob/49a5bc7b616bd04689a2c89e89bda41f50241464/main/main.cpp)、[scene_tree.cpp](https://github.com/godotengine/godot/blob/49a5bc7b616bd04689a2c89e89bda41f50241464/scene/main/scene_tree.cpp)、[renderer_canvas_cull.cpp](https://github.com/godotengine/godot/blob/49a5bc7b616bd04689a2c89e89bda41f50241464/servers/rendering/renderer_canvas_cull.cpp)；官方 [物理插值介紹](https://docs.godotengine.org/en/4.4/tutorials/physics/interpolation/physics_interpolation_introduction.html)、[Using physics interpolation](https://docs.godotengine.org/en/4.4/tutorials/physics/interpolation/using_physics_interpolation.html)。
- [WHATWG HTML animation frames](https://html.spec.whatwg.org/multipage/imagebitmap-and-animations.html#animation-frames)、[MDN requestAnimationFrame](https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame)，持續演進之 Web 平台規範與參考文件。

正式離線成長的事件切點及時間守恆另見[真實時間與數學推進](../game-systems/deterministic-time.md)。

### 鏡頭追隨是獨立的呈現狀態：測試讀取次數、構圖及投影一致性

2D 跟隨鏡頭不必每一刻把角色置中。可將死區（主體小位移不駛鏡）、適當預看（前方空間）、追隨阻尼、場景邊界及瞬移/換場分開設計。[Unity Cinemachine Position Composer 3.1](https://docs.unity.cn/Packages/com.unity.cinemachine%403.1/api/Unity.Cinemachine.CinemachinePositionComposer.html) 支援畫面構圖、依水平/垂直方向阻尼與位置預測；[官方 Position Composer 3.0 說明](https://docs.unity.cn/Packages/com.unity.cinemachine%403.0/manual/CinemachinePositionComposer.html) 特別警告預測容易放大追蹤目標的動態雜訊。這些不是所有作品需要的強制效果；在狹小手機畫面、短橫向、頻繁反向或精密拖曳時可能造成較差體驗。以穩定語意/腳點做追蹤目標、相機外觀與碰撞/正式位置分離；若要看清前方危險/互動點，先保證構圖空間及即時控制，不單靠更高lookahead。

[Godot 4.5-stable固定876b290的Camera2D實碼 L124–210](https://github.com/godotengine/godot/blob/876b290332ec6f2e6d173d08162a02aa7e6ca46d/scene/2d/camera_2d.cpp#L124-L210) 中，拖曳死區依 zoom 與畫面大小限制目標相機位置，邊界可先限制欲追隨位置，再對平滑位置進行線性步進。其L191–195註解明確承認目前在取得 transform 時平滑更新，某些影格可能多次被呼叫而使結果不一致；L665–692另設 reset smoothing 及 align。這是該固定版本的實碼及作者註明的問題，不代表已在所有引擎場景重現或新版本必然仍有該問題。[授權 MIT](https://github.com/godotengine/godot/blob/876b290332ec6f2e6d173d08162a02aa7e6ca46d/LICENSE.txt)。

簡單原創數值反例（非Godot測試）：鏡頭由0追目標100固定不動，速率k=8，每步加上剩餘差×kΔt。0.2秒後30/60/120Hz各得到約84.45/82.04/80.91；若每格取兩次并都變更平滑，60Hz得到約96.78。固定目標時 x ← goal+(x−goal)×exp(−kΔt) 三種步長皆約79.81，然而**即使用精確公式，重覆為同一影格套用兩個完整Δt仍不對**。變動目標、碰撞、不同時點採樣及硬邊界仍使結果改變；別宣稱公式能完全消除掉幀差或追蹤延遲。

自家實作建議把 update camera(dt, snapshot) 放唯一呈現更新階段，讀取投影只使用已算好的畫面快照（逆投影點擊、標記、剔除、疊圖共同使用同一個實際鏡頭，更新何時發生另有清楚契約）。場景切換或瞬移有明確切換/重置策略，不沿用舊世界的積累位置。量測相同合法移動於30/60/120Hz、跳幀、零/多讀取、反向、停止、zoom/旋轉與極限畫面，核對主體真正在畫面上的位置、遮擋、輸入誤差、鏡頭位移及玩家感受。像素相位問題見[投影後取整](../rendering-vfx/pixel-phase-stability.md)；此處優先解決時間與讀取副作用，不以重新取整掩蓋相機狀態錯誤。
