# 程序化特效與介面效能

2027-01-01，從[程序化特效原始碼研究](../rendering-vfx/procedural-effects.md#程序化特效00gamedevs-vfx-library)及[Taste Skill 原始碼研究](../ui-ux/taste-design-method.md#taste-skill以需求設計品味實際操作和證據改善介面)擷取通用方法。完整來源、版本及授權見原分類；本節不再複製來源研究。

## 已確認原理

- GPU instancing、固定容量、合併批次及共享底層資源可減少物件與繪製提交；實際效益取決於渲染器、繪製切換、填滿像素面積和主執行緒瓶頸。不能從有 instancing 就斷定高密度流暢。
- 依需求載入、可見範圍裁切、品質分級、已結束效果釋放、共享貼圖引用計數及有限快取，比盲目保有資源更可控制。渲染目標容量應以像素數×每像素字節×個數估算，再加其餘資源及 driver 開銷；估算不可當作 GPU 實測。
- [Taste Skill scripts/perf.mjs L226–258、475–515](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/scripts/perf.mjs#L226) 以 CDP 記錄發出的 request、encoded/decoded bytes、錯誤、禁用快取載入及滾動；[references/perf.md](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/references/perf.md) 明列 CPU Chrome/SwiftShader 與真人裝置不同，使用多次載入的中位數與波動、無 WebGL fallback 代理測試。因此應區分真實字節／計數與受主機負載影響的測時。
- 先保留真實主體、可操作區、畫面回饋及穩定結算，再減少裝飾粒子、發光面積、過長尾跡或效果解析度。降品質不等於降低遊戲難度或改變時間。

## 實驗與採納標準

| 面向 | 建議驗證 |
|---|---|
| 初載與切換 | 同版本資產、同網路/硬體條件，分別記錄冷/暖快取 request、傳輸字節、首畫面及實際可操作時間、HTTP/JS 錯誤、資源載入失敗備援。 |
| 畫面 | 相同合法操作或權威事件序列，基準/原型 frame-time p50/p95、長幀、FPS 分布、峰值 active decorations、draw calls（現有 API 可量測時），同時保存畫面證據。 |
| 快取與釋放 | 重複進出、背景恢復、快速換場景後的 decoded bytes、cache、live context、資源計數及可測記憶體；檢查是否累積、重複建立或 stale callback 回寫。 |
| 降級 | 桌機與不同手機方向、低品質/減少動態、WebGL failure/context loss、隱藏分頁；核對操作、文字、主體及正式結果均不變。 |

本輪僅**原始碼確認**，未實際跑外部 performance script，也未取得裝置的 FPS 或最佳負載閾值。網站的通用圖像、LCP、scroll 長幀或 context 閾值可供建立候選參考，但不直接算遊戲硬性預算。任何收斂數字由本案實驗後定義，勿為符合第三方工具評分修改已驗收遊戲資產。
