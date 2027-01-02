# 繁體中文介面排版、語意原子與混合文字換行

## 問題與責任

中文 UI 的美感和可信度不只有字型與尺寸。手機窄欄、遊戲狀態、裝備比較、數學說明、資料工具常混有漢字、英文、數字、小數、百分比、時鐘、單位、標點及識別碼；任意斷字即使消除橫向溢出，也可能破壞數值辨識。反過來，把所有中文字當成不可拆單字，容易強迫版面變形或縮字。

- [W3C 中文排版需求 CLReq](https://www.w3.org/TR/clreq/) 描述標點在行首／行尾的禁則、不同嚴格程度、標點寬度與混排關係；這些規則依排版風格及語言區域而異。頁面／文件應設定正確語言，如繁體中文台灣 zh-Hant-TW，選用適當字型／地區字形；不能因「中文字同一字庫」省略地域差異。
- [Unicode UAX #14](https://www.unicode.org/reports/tr14/tr14-56.html) 提供字元 line break classes 及語言可調整的斷行演算法，包含 combining sequence、ZWJ、數字及標點關係。**字元數、UTF-16 code unit、grapheme、實際字寬、行高皆不同**。削短字串避免半個 emoji 或組合字；可用 Intl.Segmenter 取得 grapheme，量測仍需實際目標字型及渲染器。
- [CSS Text Level 3](https://www.w3.org/TR/2026/CRD-css-text-3-20260608/) 的 line-break 控制與標點相關的斷行嚴格度，word-break 處理哪類字可拆，overflow-wrap 針對本來沒有正常斷點而會溢出的字串；line-break:anywhere 可在大量字元邊界斷行而忽略通常禁則。不要把三者當成同一件事。該來源是 Candidate Recommendation Draft，實際瀏覽器版本仍須驗證。
- [MDN text-wrap-style](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/text-wrap-style) 說明 balance 適合短標題／字幕等；pretty 可增加呈現品質但可能更昂貴，實際支援也會改變。不是每個長篇即時更新區塊都應啟用；對 CJK 的實際效果另以場景證據決定。本次未實測 balance/pretty 效能。

## 實用設計：正常中文換行＋選擇性語意組合

1. 一般敘述、閱讀、對話維持自然斷行（line-break strict/normal 與 word-break normal 依設計調整），不要全站 break-all / anywhere / keep-all。先給合理 min-width、可讀寬及版型；若真的不足則調整欄位、面板或提供內部閱讀，不犧牲字級。
2. 必須整體理解的短片段可以明確標記為語意原子，例如進度「24／120 項」、時間「1:08:09」、百分比與對應符號、小數與單位「2.50 秒」、確實必須整體辨識的專有名。這是 DOM 結構和樣式的適用對象，不需把資料原文修改成一串特殊字元；使用局部 nowrap 前先檢查群組最大寬。如果片段本身大於可用寬，應更改該欄呈現，不能讓 nowrap 擴大 viewport。
3. 不可自然斷行的技術識別碼、網址等使用專用位置或 targeted overflow-wrap:anywhere，保留完整字串與複製能力。它們不像正文，分行可能可接受；不要將技術例外擴及中文正文。過長識別碼優先考慮獨立欄位、短展示與完整查詢，不讓它拖垮整個版面。若必須鑲嵌於文章，可保留短尾段與後接標點，避免標點獨自跑到下一行，需檢查 grapheme 與實際字寬；不普遍硬編「最後四字」規則。
4. 數據快速更新時，用固定語意欄、合理幅寬和 tabular-nums（必須驗字型實際支援）令比較穩定；必要時將詳細資訊置於原位查詢，不將正確數值隱藏或修改精度。對等數字與單位可有共同排布但不因此強迫所有內容都對齊到同樣格數。
5. 不用「零橫向溢出」替代排版驗收。要同時檢查語意切割、行首/尾標點、內容被截短、長標題、輸入框可編輯性、實際文字對比、裝置放大與母語閱讀感受；自然留白比強制均排更適合許多互動界面。精確文字排版不應犧牲清楚的即時資料與操作意圖。

## 實際 Chromium 混排隔離試驗

[五策略可重現測試](../../experiments/cjk-wrap/README.md) 自製5個繁體中文／混排案例，3種窄欄120/180/240px、2字級16/20px，固定 Noto Sans CJK TC 及 Chrome headless 151.0.7922.34。利用 Intl.Segmenter 和 DOM Range 取得每個 grapheme 實際行座標，偵測水平溢出、指定原子分行、有限常見禁則標點與實際行字串。共150面板，五種策略各30：

| 策略 | 水平溢出樣本 | 語意原子分行次數 | 檢出的禁則標點：行首／行尾 |
|---|---:|---:|---:|
| strict 正常換行 | 6 | 4 | 0／0 |
| aggressive anywhere＋break-all | 0 | 10 | 6／3 |
| keep-all | 12 | 4 | 0／0 |
| 正常＋短語意原子＋技術字串 targeted anywhere | 0 | 0 | 2／0 |
| 上一策略再以短尾段保護技術字串後接標點 | 0 | 0 | 0／0 |

負例值得保留：即使一般正文保留 strict、只允許長識別碼內切割，120／180px、16px 字級的樣本也會讓長識別碼恰好占滿最後一行，下一行以「，」開始。原型維持原文字串，把技術碼最後四個 ASCII 字元與逗號放入同一短原子，該兩案例改善；真正產品可優先用獨立標籤／資料欄，無須對所有內容自動套此例外。也確知全域 aggressive 雖零溢出，仍切開「24／120 項」「1:08:09」「Game Feel」等重要原子並出現標點違反；僅用 DOM 溢出檢查會錯過這些問題。

有限測試不是 Unicode／CLReq 規格完整 validator；字型、瀏覽器、系統內建 CJK 渲染、特殊文字、注音、圈註、多行截短、數學排版與真人閱讀偏好另驗。樣本不是任何正式產品，也不表示150個真實手機測試。與[自適應多面板](adaptive-pane-architecture.md)交叉使用可避免為了維持整體原子而被迫縮字或拓寬整個頁面。

## 跨文字方向的資料字串、在地數字與完整句意

繁中產品也會同時顯示外語專名、玩家自訂名稱、檔案、數字、版本及不同文字方向；字串值與視覺排序、語言與文字方向、數值真值與格式化都不是同一件事。2027-01-03 查閱 W3C [Inline bidi markup](https://www.w3.org/International/articles/inline-bidi-markup/)、固定 [Internationalization Best Practices 2026-07-16 NOTE](https://www.w3.org/TR/2026/NOTE-international-specs-20260716/) 與 [ECMA-402 2026](https://tc39.es/ecma402/2026/)；前兩者與數字API用法為標準／官方說明，非現行產品實證，W3C[文件授權](https://www.w3.org/copyright/document-license/)。

- 內容方向與外層段落分開：對方向未知的名稱或外來文字使用 bdi 或 dir=auto 使其不意外重排後續數字或標點。單一名稱的 first-strong 可能不可靠，如先以 Latin 品牌開頭的 RTL 描述，已知內容方向時用明確 dir。HTML語意另附正確 lang；語言不等於方向，不把整個繁中外文姓名硬做反向。純文字場景不能標記HTML時才依標準使用 FSI/LRI/RLI 到 PDI 的配對，保留原資料字串、隔離符僅為呈現；絕不從複製後顯示字串或使用者名稱推斷真正 ID。無障礙名稱應保留文字順序及意義，不只是符合美術排版，仍要用實際 AT 驗各語音。
- 完整句子交由本地化規格（含參數、選擇、必要複數或語序），不要把固定片段串接為所有語言的同一順序；不要把詞彙名稱本身當唯一 ID。拼接的富文字部位應有類型與安全標記，不能無條件 innerHTML 注入翻譯或使用者內容（[受限匯入](../security-privacy/bounded-import-and-data-minimization.md)）。
- 權威數字及單位保持 machine data；Intl.NumberFormat 負責顯示，formatToParts 可幫助安全分離次序不同的符號、分群、數字及單位。顯示格式不可直接反向 parseFloat、移除逗號，否則在不同地區有錯值或 NaN。輸入如果允許多地區格式，明確 locale、符號／分群文法及完整檢查，若有歧義要求確認或保存原始輸入與合法機器值，不能猜。
- 某些語言的複數選擇與顯示精度相關；在以顯示值描述的訊息，複數類別及數值格式應一致；若正式規則需依原始數值（例如未達100%門檻），不能依顯示取整宣告100%完成。近門檻的小差異在資料計算與顯示精度上另明確契約；標籤與單位不得被語序切換抹除。

成熟實作：[Project Fluent fluent.js 9a925d2a38b893be735ff4429be8ad62132a204d](https://github.com/projectfluent/fluent.js/tree/9a925d2a38b893be735ff4429be8ad62132a204d) 固定來源，2027-01-03透過GitHub實讀，[Apache-2.0授權](https://github.com/projectfluent/fluent.js/blob/9a925d2a38b893be735ff4429be8ad62132a204d/LICENSE)。[bundle.ts L48–79](https://github.com/projectfluent/fluent.js/blob/9a925d2a38b893be735ff4429be8ad62132a204d/fluent-bundle/src/bundle.ts#L48-L79) configurable useIsolating 預設 true、同bundle依地區使用Intl；[resolver.ts L52–79](https://github.com/projectfluent/fluent.js/blob/9a925d2a38b893be735ff4429be8ad62132a204d/fluent-bundle/src/resolver.ts#L52-L79) 先數字精確相等匹配，若用選擇類別則 Intl.PluralRules 取 selector.opts，故格式設定會進語法選擇。[L307–350](https://github.com/projectfluent/fluent.js/blob/9a925d2a38b893be735ff4429be8ad62132a204d/fluent-bundle/src/resolver.ts#L307-L350) 複合pattern才在 interpolation 外加入 FSI/PDI，並限制 placeable 展開、檢測循環；[bundle.ts L165–211](https://github.com/projectfluent/fluent.js/blob/9a925d2a38b893be735ff4429be8ad62132a204d/fluent-bundle/src/bundle.ts#L165-L211) formatPattern錯誤依呼叫方式可以收集、或拋出，不可把顯示補救結果當翻譯有效性。未安裝／執行該框架，選擇成熟工具仍需依專案規模、語系、授權、追溯資料及安全需求。

[原創隔離實證](../../experiments/localized-data-strings/README.md)：同一邏輯繁中與阿拉伯／希伯來名字字串，單 span 讓數字在畫面出現在名字之前，bdi 使名稱在前、數字在後，目視與文字 range位置一致。五地區格式12345.6，de-DE 為12.345,6、ar-EG 為١٢٬٣٤٥٫٦；直接刪逗號再 Number 分別得到12.3456及NaN，非原值。0.99顯示到整數1時，en-US/de-DE/ar-EG用未取整的plural other，採相同精度的PluralRules 成 one。均為 Chromium 本版 Intl 與文字排版，未實測真人語音、完整多語翻譯、各地區所有數字用法、實際RTL全版或製品合規。

### 字數、UTF-8容量、文字簇與實際排版寬度

2027-01-03 查閱 Unicode [UAX #29 rev49](https://www.unicode.org/reports/tr29/tr29-49.html)（[Unicode Terms](https://www.unicode.org/copyright.html)），[ECMA-402 2026 Segmenter](https://tc39.es/ecma402/2026/) 以及 WHATWG [表單長度](https://html.spec.whatwg.org/multipage/form-control-infrastructure.html)；[MDN maxlength](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/maxlength) 明確記載 UTF-16 code unit。Unicode extended grapheme cluster 是人所感知字元的有用近似，不是每種語言、字型、編輯情境的完美單位。

- 區分資料容量（UTF-8 bytes）、JavaScript UTF-16 code units、Unicode code points、文字簇（grapheme clusters）、實際文字寬度。byte與計算量上限屬安全及儲存約束，不能拿固定字元數替代；對使用者顯示名稱、角色、長篇內容的字數提示宜依產品的可感知文字單位及語系，而非 s.length。若同時有兩種限制應清楚呈現並合法驗證，不能沉默截斷修改名稱或密碼。
- JS slice(0,n) 可能切開 surrogate pair；Array.from、for...of 依 code point 仍可能切掉音標、音節組合、emoji膚色、ZWJ、地區旗幟等文字簇。適當時以 Intl.Segmenter(granularity:grapheme) 做候選裁切或換行／計數；功能依瀏覽器實作及 locale 支援，無支援時不盲目以 code unit 截去使用者資料。文字簇數目也不能預測像素寬度，UI截斷應測量實際字型、內容方向、可讀性及必要時完整名稱入口。
- 優先不破壞原生編輯、IME、選擇及復原；原生 maxlength 以 code units 限制，並非直接適用「最多幾個可感知字元」的產品文案。需要不同單位時在合理的完整輸入節點（例如組字完成／提交）計數並清楚呈現限制；不可每個 provisional composition 事件搶先截值或破壞剪貼簿。實際伺服器／資料入口仍須驗證 UTF-8 長度、合法性與資源上限，不能只靠前端顯示。

[隔離 Chromium 實測](../../experiments/grapheme-editing/README.md) 七組繁中／組合音標／emoji／旗幟／韓文／天城文混排。𠮷田 length=3、code points=2、UTF8=7 bytes，slice首位孤立 surrogate；👩🏽‍🚀光 8 units、5 points、18 bytes但2簇，🇹🇼海 3 points／2簇；原生 maxlength=4 在本次 insertText 輸入👩🏽‍🚀光實際保留👩🏽，形成不同意義的顯示。未限制的正常 input Backspace 依序去掉光及整個emoji。20px system-ui 的 i/W/學/e加音標皆1簇，Canvas實測寬5.16/18.60/20/11.28px。真瀏覽器截圖及程式，但不是 OS 真輸入法／真手機／真人可用性或所有 Unicode 版本行為驗收；輸入、顯示、資料安全需各自驗證。
### 多地區數值輸入需要明確文法，解析成功不等於輸入合法

延伸本節的Intl.NumberFormat顯示原則，[ECMA-402](https://402.ecma-international.org/13.0/)可用有效locale／numbering system/formatToParts辨別群組、符號、小數、單位；它不是通用反向解析協定。不同locale相同字串可有不同數值，選擇語系不知道應使用哪個數字/貨幣慣例時應要求合適確認或明確指定；不能以瀏覽器語言無條件猜測由別份資料貼入的輸入。國際化支援亦需考慮Unicode數碼、窄不換行空格、正負號、百分比的數量語意及可及性，不是單純移除逗點/空白。保留合法輸入的原始文字和機器值欄位，正式數量精確運算用精確型別而非顯示取整結果。

[Java 21 DecimalFormat官方](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/text/DecimalFormat.html)明示parsePosition可能不消耗全部文字，亦支援BigDecimal精確數值和不同locale符號。實際解析器便利性不代表符合特定業務群組或小數位數；完整消耗也不代表群組正確。必要時先按明確可接受語意與locale設定的文法做檢查、完整解析、判定有限值/精度、資料範圍及單位，供使用者校對轉入的值。不要用錯誤輸入自動轉0或以猜測補齊；顯示重排、點按與輸入法編輯不應在使用者尚輸入時擅自提交。對目標locale及剪貼簿來源作實際驗收，不宜要求所有玩家或作者改用ASCII。

[隔離實驗](../../experiments/localized-number-parse/README.md)系統OpenJDK21.0.13.1真DecimalFormat/BigDecimal，en-US/de-DE/fr-FR三locale×10個合成字串：1,234在en-US讀1234，在de-DE讀1.234；en-US的12,34分群不正卻完整讀成1234，12,34oops只讀5/9字元仍返回1234；fr-FR的U+202F窄不換行空格及逗號正確讀1234.56，BigDecimal能保留9007199254740993.01。另依此原創有限非負ASCII/三位群組/最多2位小數profile拒絕不符條件及NaN/∞，不是現成多語輸入器或全部地區文法。兩次輸出位元一致；未測量真實使用者、手機鍵盤、瀏覽器本地化或實際金額。與[數量語意](../mathematical-methods/quantity-semantics.md)、[表格交換](../document-publishing/structured-document-conversion.md)及[文字身分](../security-privacy/text-identity-normalization.md)配合。
