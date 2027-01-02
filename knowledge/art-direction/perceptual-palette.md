# 感知色彩、色域映射與語意配色

## 先區分三種不同問題

- **色彩外觀**：同一色盤在明／暗、不同色相、不同彩度時，人眼辨認的明暗與強度是否一致。色彩空間的 lightness 不一定等於灰階亮度，也不是可讀性對比。
- **色域（gamut）**：設計色彩是否能在 sRGB、Display P3 等指定色域輸出；直接裁切通道可能使色相和明度偏移。已在大色域的色不必都強行壓成 sRGB，若需跨裝置一致則要清楚選擇 fallback。
- **資訊關係**：正文、表面、按鈕、選中、錯誤、警告、圖例與焦點的配對，以及色弱／不同觀看條件下辨識。不因色盤在感知空間等距就自動滿足文字對比、色覺差異或美術整體一致。

### 感知空間與成熟色盤的實作

[Oklab 原作者 Björn Ottosson 技術文章](https://bottosson.github.io/posts/oklab/) 以近似感知一致的明度與色彩軸為目標，討論 CIELAB、IPT 等空間的取捨、設計資料與公開轉換。Oklab 用 L,a,b，OKLCH 為其極座標版本 L,C,h，方便保持明度和色相、調整彩度；並非所有明暗、照明、觀看環境和顏色都完美符合人眼。HSL 對快速手動 RGB 配色容易理解，但同一數值 L 或 S 不保證不同色相有同樣感知明度或文字對比。

[CSS Color Level 4 2026-11-18 CRD](https://www.w3.org/TR/2026/CRD-css-color-4-20261118/) 區分色彩轉換、色域與映射。直接把 RGB 通道 clamp 至0–1會改變相對比例；感知式 gamut mapping 嘗試維持 hue/lightness、適度降低 chroma，其中有 local MINDE 或其他候選算法。規格仍在演進，瀏覽器實際映射、硬體色域與色彩管理須另驗。逐個 UI 色的映射法也不適合直接照搬至相片／場景貼圖：相片鄰近像素、明暗與細節關係需要不同處置。

2027-01-02 實際原始碼查閱，未安裝外部程式：

- [Color.js f708921](https://github.com/color-js/color.js/tree/f70892151238c0c3f34113b363ed088711ee6900)（MIT），[toGamut.js L244–328](https://github.com/color-js/color.js/blob/f70892151238c0c3f34113b363ed088711ee6900/src/toGamut.js#L244-L328) 的 toGamutCSS 先判斷是否已在目標色域、極端 L 回白／黑，之後在 OKLCH 彩度做 binary search，以 ΔEOK=0.02、epsilon=0.0001判斷局部 clipping 與 chroma reduction。這是該版本實作，不等於原生瀏覽器所有版本，也不同於只做硬截切或本庫試驗的定 L/h 簡化降彩度。[官方 gamut mapping 導引](https://colorjs.io/docs/gamut-mapping) 同樣將色域映射視為可能有損的獨立步驟，不應偷偷藏在色彩轉換中。
- [Material Color Utilities 8423f34](https://github.com/material-foundation/material-color-utilities/tree/8423f34a2301508615a2e010e9f05c20bcc8d769)（Apache-2.0）使用 HCT（CAM16 hue/chroma + L* tone，不是 OKLCH）。[tonal_palette.ts L25–79](https://github.com/material-foundation/material-color-utilities/blob/8423f34a2301508615a2e010e9f05c20bcc8d769/typescript/palettes/tonal_palette.ts#L25-L79) cache 不同 tone 並用 Hct.from求取對應色，某些黃色 tone 的99有特殊處理；[hct_solver.ts](https://github.com/material-foundation/material-color-utilities/blob/8423f34a2301508615a2e010e9f05c20bcc8d769/typescript/hct/hct_solver.ts) 根據 hue/tone 在 linear RGB 的邊界求解。[dynamic_color.ts L519–565](https://github.com/material-foundation/material-color-utilities/blob/8423f34a2301508615a2e010e9f05c20bcc8d769/typescript/dynamiccolor/dynamic_color.ts#L519-L565) 的 contrastCurve 與 foregroundTone 先判斷是否已達背景對比，再在必要時求新 tone；亦處理同一前景需通過雙背景的情形。借鏡裝置主題先有 tone palette，再由語意角色及背景配對求值；不照搬 Material 的品牌、固定級距、低/高彩度風格。
- [Radix Colors 色盤用途](https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale) 依背景、互動表面、邊框、solid、文字安排不同步階，與[Primer 語意角色代幣](../ui-ux/design-token-architecture.md)可交叉參考。Radix 部分對比保證使用 APCA Lc，不能直接等同 WCAG 的 4.5:1；彩色 solid 背景亦不全適合白字。產品需依實際背景及目標標準檢查，而非只使用指定步階就宣告可及。

## 自製隔離實驗：同一明度數值不等於同一對比

[完整色盤、比較畫面及程式](../../experiments/perceptual-color/README.md) 使用24個色相角度（每15度一色），比較 HSL S=.90、L=.45（各 HSL 色相），OKLCH L=.65、C=.20 的直接 sRGB 裁切、固定 L/h 降 C、以及限制白字對比≥4.5時再降低 L。兩個色相空間的角度不保證對應同一實際顏色，因此只比較**各策略內參數控制的一致性／實際顯示結果**，不宣稱同一色樣誰較美。對比以8bit 量化後 sRGB 相對亮度計算；實際 Chromium 畫面以 hex 上色，96/96個 DOM 背景色與 Canvas 1px 讀回 RGB 一致。

| 策略 | 實際 Oklab L 範圍 | 白字對比範圍 | 24色不達4.5 | 最大 OKLCH 色相偏差 |
|---|---:|---:|---:|---:|
| HSL 固定 L/S | .408–.860 | 1.50–10.12 | 14 | 不跨空間比較 |
| OKLCH 直接裁切 RGB | .644–.690 | 2.64–3.60 | 24 | 14.93° |
| OKLCH 固定 L/h、降 C | .649–.651 | 2.99–3.60 | 24 | 0.40° |
| 固定白字對比條件後再降 L | .551–.594 | 4.50–4.56 | 0 | 0.72° |

24色中17色的原始 OKLCH 在 sRGB 範圍外。單純 clip 改變色相與明度，定 L/h 的 chroma bisection 在此樣本保住 hue/L，但可能令彩度明顯變淡（實際 C .111–.201）。即使 OK L 幾乎一致，**白字全部未達4.5**，顯示感知明度與對比是兩個不同條件。若設計要求固定白字，這個原型搜尋在 sRGB 量化後通過對比的最大 L（0.001步；不用假設所有 gamut／量化情況嚴格單調），依 hue 實際調整至不同 L。真實設計可改用黑字、其他文字大小、分開背景、雙色標記或更大對比餘度，不能因 4.5007 過門檻就視為高品質或真人易讀。本試驗不是 CSS local MINDE、Color.js、HCT Solver 的驗證。完整人眼感知、色覺模擬、HDR/P3、硬體及相片測量未取得。

## 應用流程

1. 先定義情緒身份、世界觀及重要程度（主體、工具、可互動、選中、錯誤、文字），而不是先選一個高彩度品牌色套全部元件。
2. 以適當感知空間設計 tone／chroma，保留製作意圖與色域，再生成指定裝置的可顯示值；不要偷偷把數據或稀有度語意改成顏色深淺。控制欄位與畫面主體的視覺優先次序。
3. 對每個語意角色真正可能相遇的前／背景組驗證量化與 alpha 疊合後的最終對比；同角色應有不只顏色的辨識（文字、形狀、輪廓、位置）。動畫及場景中的動態底色須另外量測或設計局部襯底，參考[場景主導介面](scene-led-interfaces.md)，單一 CSS hex 對比不適用整個遊戲。
4. 在實際畫面比較色彩品質、字型、尺寸、不同裝置及暗／高對比主題，把審美與可用性各自驗收；研究公式只提供可解釋的起點，不取代配色創作與使用者評價。
