# 可中斷動態：從固定時間軸到連續 retarget、回饋與低動態

> React Spring v9.7.5 原始碼確認、Motion 官方文件及 W3C 可及性規範；本庫獨立解析式數值／視覺曲線實驗。非真人手感測試、正式遊戲驗收或跨裝置動畫效能結論。

## 一、先定義功能及結束語意

動畫不是越流暢越多越好。區分需要節奏／精準時間的作者敘事、狀態轉換提示、有明確角色互動的動態，以及持續追隨手勢或變動目標的控制。前者常適合固定 keyframe 時間軸，與對話、聲音或使用者預期配合；後者重視當前位置、速度、反應、快速反向、裝置尺寸改變及中斷。裝飾動畫不應阻塞實際操作、延後已獲得的真實資訊。

| 方法 | 何時適用 | 主要風險 |
|---|---|---|
| 固定 duration + easing | 短 UI 狀態、特定演出、known-duration 掛點 | 中途 retarget 若從原始起點重播會瞬移；從目前值重播雖位置連續，速度可能突變 |
| 物理 spring：stiffness、damping、mass | 拖曳放手、tab/selector 轉移、攝影機與跟隨位置、快速連續目標 | 天生可能 overshoot；保留反向前速度會短暫往原方向；到達時間依邊界、速度、目標距離而變 |
| decay／慣性 | 放手後速度衰減的 scroll/drag 等 | 限制邊界、減速、重入；不能把預測位置當操作已成立 |
| 不做移動／縮放動畫 | 減低不適、明確狀態切換、上限或安全控制的立即反映 | 保留內容、焦點、狀態文字或其他必要回饋，不能失去操作意義 |

「連續」有至少兩層：位置連續（C0）與速度連續（C1），還可能有加速度跳變（C2 不連續）。固定 tween 由當下位置重新開始通常只能保證 C0；spring 由當下位置及速度重新設定 target，可保證 C1、但外力變更時加速度未必連續。**不能以 C1 或數學平滑推論真人覺得反應快或好看**。不希望移出範圍的進度、opacity 計數、邊界重要的控制，不該因「自然物理」任意超過合法界線。需調阻尼、限制連續速度或直接改用 monotone duration；clamp 位置／速度可能付出連續性代價。

## 二、spring 原理與成熟函式庫的實作

一維 spring 目標 g，位移 x，質量 m>0、彈性係數 k>0、阻尼 c>=0。m·x'' = -k(x-g) - c·x'。自然角頻率 ω=√(k/m)，阻尼比 ζ=c/(2√(km))；ζ<1 欠阻尼可振盪、ζ=1 臨界阻尼、ζ>1 過阻尼。此分類是假定常數、固定 target 的二階系統；若帶入既有反向／高速度，臨界阻尼不是「所有中斷都必然在起點與新終點之間」。常用停止條件同時要求位置誤差及速度低於產品適合的容許量，不能只看距離極小就宣布動畫完成。近零差、未完全停止、邊界衰減與新的快速操作需另驗。

React Spring v9.7.5 的 SpringValue.advance 有 duration、decay 和 spring 分支；spring 分支在 node.lastVelocity 已存在時沿用，1ms substeps 計算 spring/damping force 加至速度，再積分位置；精度及 restVelocity 同時控制停止；clamp/bounce 另行處理越過目標。AnimatedValue.reset 只有原節點已 done 時才清除 lastVelocity；SpringValue._start 取當前值為 from。由此觀察，成熟 UI 動畫函式庫會跟蹤連續狀態、保留進行中速度，不只是反覆套 easing。其 duration config 變動另保持 progress 百分比，避免直接從頭跳回。FrameLoop 以 priority 管理活動動畫，當元素 idle 從活動清單退出，重用陣列，並處理 update 過程新增不同優先級的 race；不是所有曾使用動畫的元素永遠各跑一支計時器。

Motion 官方文件也把 physics-based 或 visualDuration spring 的 velocity carry，和指定 duration 的動畫（較可預測時間）分開說明。API 不同、停止與精度參數因實際庫與版本而不同，需核對不要只抄預設值。React Spring 所查原始碼為特定數值積分實作；本庫下面採解析式實驗，並非執行該函式庫。

## 三、數值／視覺比較：快速 retarget

[隔離實驗](../../experiments/retarget-motion/README.md) 同一位置目標序列 0秒→100，.12秒→0，.205秒→140，.37秒→60，.55秒→100；採 smoothstep duration 280ms、ω=20 且 ζ=.65/1 的兩種解析 spring、立即切換的簡化低動態。1ms 取樣，比較目標改變瞬間的位置/速度跳變、新區段範圍外移動及末次命令後達到 |位置誤差|≤1px 且 |速度|≤1px/s 並維持的時間。

| 策略 | 最大位置跳變 px | 最大速度跳變 px/s | 最大區段外移動 px | 最後命令後穩定 ms |
|---|---:|---:|---:|---:|
| 重啟 tween（從當前位置） | 0 | 566.971 | 0 | 280 |
| 欠阻尼 spring | 0 | 0 | 6.421 | 545 |
| 臨界阻尼 spring | 0 | 0 | 2.410 | 440 |
| 立即完成（低動態簡化） | 140 | 0（無物理速度連續語意） | 0 | 0 |

[實際曲線圖](../../experiments/retarget-motion/retarget-motion.preview.svg) 可見，重啟 tween 每次先將速度歸零，沒有超越新端點；spring 平順地反向，但速度延續使一部分指令反向延後約7～17ms，仍有越出起點與終點區間，甚至臨界阻尼也有。欠阻尼的尖峰及末尾時間在此條件更大。**spring 解決的是目標更改時的連續性問題，不等於較快速或較安全；受限 UI 的立即反應與呈現連續性可能需分層。** 立即切換沒有連續移動動畫，因此位置跳變本身與物理速度欄不能用同一分數判優劣；可及性低動態不是 animation 曲線競賽。

證據界線：原創解析數學及曲線比較，不是對 React Spring/Motion 的效能、輸入延遲、人類感知或實際款式選擇。取樣及容差固定，其他參數或 retarget 序列可能不同；不能從數值直接裁定 280/440/545ms 是合理玩家介面時間。

## 四、動畫不得擔任業務結算權威

新 target 更新時，舊 animation 可能觸發 cancelled/onRest 或 promise resolve；React Spring 所查 _update/_start 原始碼中，會將前一段 pending calls 依是否真正完成的結果 flush，且可呼叫中斷段 onRest。故不能把「回呼有呼叫」等同成功結束。以 generation/owner/結果欄位驗證及冪等的領域事件來承接；當視窗離開、角色死亡、路線取消、跳章或轉場中斷，舊 callback 不應改新資料、發獎勵、重開對話、扣除資源。數字及交易結果維持 [領域事件權威](../game-systems/authoritative-events.md)；固定或暫停的活動時計亦和 animation timeline 分離。

操作先由權威允許、立即有反應、視覺再追隨；若演出不可跳過或一定需完成，這是產品明確規則，不應只是動畫庫沒有實作 cancel。手勢跟隨、快速反向、重點標示、traversal 及裝置方向改變要能 safely retarget，而不是只測一段未被中斷的完美動畫。



## 五、減少非必要動態及驗收

WCAG 2.2 2.3.3（AAA）處理使用者互動所觸發的非必要 motion animation 可被停用；W3C 技術 C39/SCR40 用 prefers-reduced-motion 支援 CSS/JS 方案。這不表示所有產品需要同級標準或必須刪除所有動畫；需區分必要功能與可移除之動態。保留操作焦點、位置/選擇/錯誤/成功意義、必要遊戲資訊及合法活動流程，減少非必要 camera shake、平行視差、反覆彈跳等，靜態標記／簡潔文字／適當淡化等可作替代；不只在 CSS 關動畫但 JS 計時器、遊戲相機、VFX 仍強制運行。

同一代表情境比較：常速與快速切換、反向、觸控拖曳／放手、鍵盤、低/高刷新率、中斷返回、尺寸重排、遮擋邊界、低動態設定時的資訊可見與操作可行；並核對實際視覺、真人主觀回饋、輸入到回饋時間、事件順序、幀間隔 p50/p95 與重覆回呼／timer cleanup。必要資訊及動態偏好都要有明確責任。不要為了顯得活潑而把每個按鈕、數字與重要狀態都使用長 spring。

### 低動態偏好執行期切換及 CSS/WAAPI 結束反例（2027-01-03）

閱讀 W3C [Media Queries Level 5 2026-02-19 WD](https://www.w3.org/TR/2026/WD-mediaqueries-5-20260219/)、[CSS Transitions Level 1 2026-01-08 WD](https://www.w3.org/TR/2026/WD-css-transitions-1-20260108/) 及 [Web Animations Level 1 2023-06-05 WD](https://www.w3.org/TR/2023/WD-web-animations-1-20230605/)；各為對應草案，並非所有瀏覽器功能一致，W3C[文件授權](https://www.w3.org/copyright/document-license/)。實際 Chromium 驗證結果另列。

- 低動態偏好可在執行中變更：CSS 藉媒體查詢回應，JS 相機／程序特效應以 matchMedia 初值與 change 更新當下效果，離場解除監聽。不把 OS 偏好當效能低階，也不在開啟時刪除核心玩法與必要訊息。
- 已開始的 CSS Transition 不保證因只改 duration 或 easing 而停下。需要中途終止時用無相應 transition-property、取消相應動畫物件等明確途徑。零時長可能根本沒有 transitionend；途中節省動態或移除元素則可能只有 transitioncancel。若使用 WAAPI，cancel 會拒絕當前 finished promise，取消與正常完成不同；要正確處理 AbortError 及世代，不能因此發出成功領域事件。
- 視窗已關閉時立即更新互動權限、inert 及焦點，再依需要保留純離場視覺。正式資料、交易結果及回復的真實來源不由動畫事件決定；純視覺清理可配合當前世代的動畫完成、取消或合理 fallback。子元素的冒泡事件、多屬性轉場、異常移除及連續反向均要驗收，不把任何 end 事件都當整體完成。

[隔離瀏覽器實證](../../experiments/motion-lifecycle/README.md)：正常、初始低動態、中途低動態、途中移除四例，單靠 transitionend 結束通過 1/4，立即分離互動狀態 4/4（inert 及焦點）。另 WAAPI cancel 僅得到 AbortError 拒絕。當 CSS 明確 transition-property:none 時，中途改 prefers-reduced-motion 實際觸發 change 並轉為 transitioncancel；不宣稱任意 CSS 設定都相同。合成 Chromium，不是跨瀏覽器、真人不適或正式產品驗收。

## 來源與可追溯性

2027-01-02 查閱；原始碼確認，未安裝、執行或複製第三方套件。

- React Spring v9.7.5 固定 [8b09751fbde6c20e542312db75c48df61714e3b1](https://github.com/pmndrs/react-spring/tree/8b09751fbde6c20e542312db75c48df61714e3b1)，[MIT license](https://github.com/pmndrs/react-spring/blob/8b09751fbde6c20e542312db75c48df61714e3b1/LICENSE)，實讀 [SpringValue.ts](https://github.com/pmndrs/react-spring/blob/8b09751fbde6c20e542312db75c48df61714e3b1/packages/core/src/SpringValue.ts)、[AnimationConfig.ts](https://github.com/pmndrs/react-spring/blob/8b09751fbde6c20e542312db75c48df61714e3b1/packages/core/src/AnimationConfig.ts)、[AnimatedValue.ts](https://github.com/pmndrs/react-spring/blob/8b09751fbde6c20e542312db75c48df61714e3b1/packages/animated/src/AnimatedValue.ts)、[FrameLoop.ts](https://github.com/pmndrs/react-spring/blob/8b09751fbde6c20e542312db75c48df61714e3b1/packages/shared/src/FrameLoop.ts)，官方 [spring configs](https://www.react-spring.dev/docs/advanced/config)。
- Motion 動態文件（版本頁會改變，非此實驗程式來源）：[spring](https://motion.dev/docs/spring)、[tween](https://motion.dev/docs/tween)、[motionValue](https://motion.dev/docs/motion-value)。
- W3C [WCAG 2.2](https://www.w3.org/TR/WCAG22/)、[Understanding Animation from Interactions](https://www.w3.org/WAI/WCAG21/Understanding/animation-from-interactions)、[C39 CSS prefers-reduced-motion](https://www.w3.org/WAI/WCAG22/Techniques/css/C39)、[SCR40 JavaScript reduced motion](https://www.w3.org/WAI/WCAG21/Techniques/client-side-script/SCR40)；可及性清楚參照條款適用對象、等級與實際需求，非直接將規範升格為所有產品的唯一風格。
