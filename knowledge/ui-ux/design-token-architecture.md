# 設計代幣、跨情境主題與可維護視覺語言

## 共用的應是設計意圖，而不是把所有畫面做成同一個樣板

設計代幣（design tokens）將可重用的設計決策轉為穩定命名、型別、值及適用情境，可讓遊戲、管理工具、網站、App 共享語意及維護流程，而不必共享元件實作或美術風格。適合要長期維護多種頁面、不同主題、可及性變體及多平台輸出的系統；一次性小介面可先使用 CSS 自訂屬性或少量常數，避免過早引入巨大工具鏈。

建議三層（自行歸納，DTCG 不強制分類）：

| 層級 | 主要責任 | 例 |
|---|---|---|
| 原始值／primitive | 顏色組、間距尺度、字型、動態參數、線寬、圓角；可有主題值。 | neutral.900、space.4 |
| 語意／role | 表達關係、用途及狀態，不被具體色名綁死。 | content.body、surface.sceneOverlay、state.danger、focus.ring、target.primary |
| 元件／component | 確有需要時綁定語意至按鈕、清單列、比較表、導航、對話等狀態。 | inventory.row.selected、dialog.cancel、button.primary.hover |

例如重要警告在不同背景使用不同前景／底色組合；不能只將全站所有紅色替換成新主題紅色。要配對文字、表面、邊界、focus、狀態輪廓與圖示；同一語意應保持辨識，特定活動可有不同構圖。可及性主題應視為完整配對規則，不是把全體顏色轉亮。版型、畫面比例、材質表現、角色畫面主次與文化造型不是 token 所能替代理論；必須保留設計總監及實際使用者裁量。以[場景主導介面](../art-direction/scene-led-interfaces.md)、[多輸入互動](interaction-continuity.md)補足視覺/行為驗收。

## 開放標準與成熟實作的技術差異

2027-01-02查閱固定公開版本。僅確認文件、原始碼，不安裝第三方依賴，也不代表正式採用。

- [Design Tokens Community Group 2025.10 Format](https://www.designtokens.org/tr/2025.10/format/)：W3C Community Group 的 final specification（非 W3C Recommendation），定義以 JSON 表達型別、群組、值、引用等交換格式；型別解析跟隨引用，群組命名不推定語意。群組繼承、內嵌型別及 JSON Pointer 支援有明確規則；環狀引用要回報，不能悄悄產生錯值。[Resolver 2025.10](https://www.designtokens.org/tr/2025.10/resolver/) 以 sets、modifiers、resolutionOrder、具名 context 組合情境，先依確定順序選擇和合併，後解析 alias。只用了其「情境先組合、後解析」原理，不把本庫實驗稱為標準相容實作。
- [GitHub Primer Primitives 固定快照 f6fd1b5](https://github.com/primer/primitives/tree/f6fd1b550cdd56890a000e07797dd2d7d6ffd0ee)，MIT。實際 [base color](https://github.com/primer/primitives/blob/f6fd1b550cdd56890a000e07797dd2d7d6ffd0ee/src/tokens/base/color/light/light.json5#L5-L65) 為具型別的原始值與色盤引用，[functional fgColor](https://github.com/primer/primitives/blob/f6fd1b550cdd56890a000e07797dd2d7d6ffd0ee/src/tokens/functional/color/fgColor.json5#L1-L56) 將前景文字綁定底層色盤並以專案 extension 覆寫 dark、dimmed、高對比與色覺變體；[button](https://github.com/primer/primitives/blob/f6fd1b550cdd56890a000e07797dd2d7d6ffd0ee/src/tokens/component/button.json5#L1-L67) 則將 button rest/disabled/hover 綁到 control 相應語意。[Design Tokens Guide](https://github.com/primer/primitives/blob/f6fd1b550cdd56890a000e07797dd2d7d6ffd0ee/DESIGN_TOKENS_GUIDE.md#L13-L27) 提供語意前景/背景配對規則。借鏡可追溯的角色與變體，不照抄 GitHub 的 palette、品牌數值、組織專屬 extensions 或工程 Agent 文字。
- [Style Dictionary 固定快照 539ed7f](https://github.com/style-dictionary/style-dictionary/tree/539ed7f8f28d01fede11122966646a3d6011f1fe)，Apache-2.0，package.json v5.8.1。不是單純將 JSON 替換成 CSS： [StyleDictionary.js L473–540](https://github.com/style-dictionary/style-dictionary/blob/539ed7f8f28d01fede11122966646a3d6011f1fe/lib/StyleDictionary.js#L473-L540) 反覆進行 transformation 與 reference resolution，延後處理仍有引用的值，直到全部完成或停滯；[outputReferencesFilter.js](https://github.com/style-dictionary/style-dictionary/blob/539ed7f8f28d01fede11122966646a3d6011f1fe/lib/utils/references/outputReferencesFilter.js) 避免輸出引用指向已被過濾掉的 token；[outputReferencesTransformed.js](https://github.com/style-dictionary/style-dictionary/blob/539ed7f8f28d01fede11122966646a3d6011f1fe/lib/utils/references/outputReferencesTransformed.js) 避免保存 alias 反而撤銷轉換所得數值；[resolveReferencesMap.js L93–149](https://github.com/style-dictionary/style-dictionary/blob/539ed7f8f28d01fede11122966646a3d6011f1fe/lib/utils/references/resolveReferencesMap.js#L93-L149) 處理環與缺失引用。對多平台輸出有價值，但要明確決定何時保留 runtime alias、何時編譯具體值；並檢視輸出型別、單位、色彩空間及成本。

### 特別容易被忽略：CSS 代幣作用域

[CSS Custom Properties Level 1](https://www.w3.org/TR/css-variables/) 指出 custom properties 中的 var() 在 computed-value time、由其所在元素解析之後才繼承。因此，若根元素定義 --semantic-color: var(--primitive-color)，子區域只覆寫 --primitive-color，**子區域繼承的 semantic-color 可能已被根元素解析成舊色**。這會破壞局部暗色主題、密度、展場風格、角色編輯器內的小型預覽及高對比元件。一般 CSS 變數的使用不意味著整個跨階 alias 圖都在子元素重新計算。

可選方案：

1. 不需要同頁巢狀主題：在統一根範圍改設計值，讓 alias 在同一元素解析。簡單且可避免局部覆寫問題。
2. 巢狀 theme 需要 runtime 局部切換：該 theme 邊界對依賴鏈重新宣告適當 alias 並維護前後景配對。不是每個普通元件都複製所有 token，而是明確地以 scope 切換；DOM portal / overlay 跨邊界時重新帶主題。
3. 需要靜態 CSS 與不同平台的輸出：先合成每種合法 context 再編譯其具體值；可控且容易靜態驗，但產生多組資料及組合膨脹，runtime 深層覆寫較不靈活。允許混合策略，勿保留某個已被 transform 或 filter 破壞的引用。
4. 注意 density/target 與 theme 不一定是同一維度。不同場景可視刺激、使用者設定、精簡／舒展、觸控／鍵盤等按實際情境選擇；不能把觸控和窄螢幕永遠綁在一起，亦不讓主題切換改變資料值、交易、技能規則。

## 隔離實驗：主題作用域的真實瀏覽器結果

[原型與腳本](../../experiments/token-scope/README.md)自製小型10 token 參照圖，以3種主題（light、dark、contrast）、2種密度（compact、touch）、2個視口（320px、1280px）比較三種輸出策略，共36個實際瀏覽器面板。測量 getComputedStyle 前景、底色、行動顏色、按鈕最小高度與正文對比；並注入 cycle、missing ref、type mismatch 三種不合法資料。

| 策略 | 設計 context 完整吻合 | 正文對比 <4.5 |
|---|---:|---:|
| root alias ＋子區域只覆寫原始值 | 2/12 | 8/12 |
| 子區域完整重宣告 alias | 12/12 | 0/12 |
| 每個 context 預解析具體值 | 12/12 | 0/12 |

環、缺失、型別錯誤均被自製簡化 parser 拒絕。真畫面對照確認暗色、對比及觸控密度不只屬抽象規格：舊 alias 的深色文字在深色底實際很難辨識，觸控高度仍留36px而非48px。其失敗情境只限實驗使用的巢狀 CSS 作用域及將底色直接引用原始變數的故意混合對照；不能宣稱根設定適用於所有情境都會失敗。數值是設計測試素材，不是正式樣式、WCAG 完整驗收或真人操作證明。也未量測大型 token 效能與包體、漸層、色彩管理、真機／輔助技術。

### 系統高對比並非一般深色主題：可見焦點與非色彩線索

2027-01-03 查閱 [CSS Color Adjustment Level 1 2025-12-16 CR](https://www.w3.org/TR/2025/CR-css-color-adjust-1-20251216/) 及 W3C [WCAG 2.2 1.4.11 非文字對比](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast)、[C40 雙色焦點](https://www.w3.org/WAI/WCAG22/Techniques/css/C40.html)、[2.4.13 焦點外觀](https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance)（AAA等級），[文件授權](https://www.w3.org/copyright/document-license/)。Forced-colors 是系統使用者有限色盤偏好，與 dark mode、作者選擇高對比主題、單純隨藝術背景改變色彩不同。

- Forced-colors 下瀏覽器會改用系統色，box-shadow、text-shadow 會被取消；純霓虹發光焦點、陰影邊界、背景色表示已選取可能消失。保留具語意可辨識的邊界、文字／圖形或標記、可見焦點圈，使用 @media (forced-colors:active) 的 CanvasText、ButtonText、Highlight 等系統色及適當線寬；不應在各情境都 outline:none 且只留下 shadow。真正的圖片、美術、視覺化不硬性套上有限色盤，可局部保留並給語意及必要辨識替代；forced-color-adjust:none 不應作為一般全站保護配色美感的捷徑。
- 雙色焦點可適配多種實心背景；圖片、漸層、多色邊界後仍需檢查實際像素及焦點區域。色相差值不能單獨代表完成、危險、罕見、選取、禁止或正負等狀態；狀態文字／圖形／形狀及原生語意都須保留。高對比不表示要把普通美術改成工程用黑白外觀；以使用者偏好與各種遊戲資訊的用途做適當投影。
- 驗收不只是 CSS 宣告存在：真頁面 Tab 焦點、系統強制色、深淺色、不同情境背景、長文字、瀏覽器實際渲染、焦點顏色與鄰近背景、以及非色彩線索能否辨識。

[隔離 Chromium 實證](../../experiments/forced-colors/README.md)：深淺方案 × 普通／強制色，共四種設定，兩種焦點策略8張實圖。強制色下單 shadow 之 focus 已定位但 computed shadow=none、outline=none，目視確實失去焦點；採雙色焦點且強制色改用系統色 outline 的控制保留2px 外圈。只色塊的狀態變成不可辨識的原背景；明確文字與形狀仍可見。未驗真 Windows 系統所有自訂色盤、真人視力、每一像素對比、產品完整合規，僅能作設計代幣及狀態投影的反例證據。

成熟實作對照：2027-01-03 唯讀 GitHub 實取 React Spectrum 固定 [5b5b089 ActionButton.tsx L108–224](https://github.com/adobe/react-spectrum/blob/5b5b089cd856dbf76a2b893fb75a588fb381838c/packages/%40react-spectrum/s2/src/ActionButton.tsx#L108-L224)，blob fb9021dbe7cfa43cebb9c5300e701471f6296751、Apache-2.0。普通設計代幣有 baseColor、深淺及 selected/disabled 等不同分支；此元件使用 forcedColorAdjust:none，但明確自行以 ButtonFace/ButtonText、Highlight/HighlightText、GrayText 對應強制色的各個狀態，icon currentColor，focus outline Highlight，而不是拒絕使用者色盤以保護美感。這是特定元件自負完整強制色映射責任，不是建議整站 opt-out；實查原碼但未執行框架，仍要測語意、所有狀態及實際可見邊界。

## 實務驗收與設計限制

- 先列可辨識的語意用途、配對、狀態，避免無用途的幾千個代幣；給真正有差異的元件擴充角色，不能因「統一設計」消除合理風格。
- 組合驗證：context 的設計值與實際 CSS／Canvas 繪製值一致；無 undefined、環、同名 collisions 或斷鏈；元件被移到 overlay/portal、巢狀 theme、切換資料／視窗後仍正確。
- 逐步使用同一合法資料，桌機、手機、文字放大、輸入、主題、密度與重複操作的實際畫面和可讀性驗收。靜態配對的對比數字不能代替複雜美術背後的像素比較，見[場景主導介面](../art-direction/scene-led-interfaces.md)。
- 同名 token 的含意若要變更，是設計與相容性改動，需遷移與實際驗證；不直接讓系統依每次研究或 AI 建議偷偷改寫既有正式視覺語言。
