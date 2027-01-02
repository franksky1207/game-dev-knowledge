# 量與單位：換算正確之外的語意、差值及精度

跨科學教育、遊戲資源、統計報表、財務計算及資料互通中，相同數字、相同單位或相同量綱不直接等同相同意義。資料權威適合分成：原始數值及表示精度、單位ID及版本化換算定義、量綱、語意種類、適用情境／參照點、權威的合法操作。輸出文字可依語系或視口調整，不為畫面格式反向改寫數值。

## 四個易混淆的邊界

| 邊界 | 例子 | 處理方式 |
|---|---|---|
| 量綱不同 | 公尺 vs 秒 | 除非有明確適用模型（如速度×時間），不能直接比較或換算。 |
| 同量綱但語意種類不同 | 能量J與力矩N·m；機率與進度皆無量綱 | 同量綱是必要檢查的一部分，不替代量的業務種類及操作規格。 |
| 同語意但絕對點／差值不同 | 20°C與Δ20°C | 絕對溫度與參照點有關；差使用尺度而不附加原點位移。溫度差不等同溫度點。 |
| 同量且同單位但顯示精度不同 | 真值24.999、面板顯示25.0、門檻25 | 以未取整的權威判定（除非規格已明示依精度判定）；若真實量測有不確定度，另行表達，非直接儲存更多小數位就變準。 |

依[BIPM/JCGM VIM 1.2](https://jcgm.bipm.org/vim/en/1.2.html)，同種類量有同量綱，但同量綱不保證同種類；[SI Brochure第9版3.02](https://www.bipm.org/documents/20126/41483022/SI-Brochure-9-EN.pdf/2d2b50bf-f2b4-9661-f402-5f9d66e4b507?download=true&t=1755505263740&version=6.0#page=26)舉力矩/能量例，建議保留量的語意。這不是物理量才有的問題：受到特定條件的概率、某次活動進度、材料成本減耗及成功率，即使單位皆為百分比亦不能任意相加或互換。比較「增加10%」和「增加10個百分點」前要指定基礎及原始比率；詳[同步比較](../data-visualization/simultaneous-comparison.md)。

## 乘法、仿射及其他換算模型

線性單位以 y=sx 轉至共同參照；帶位移的單位以 y=sx+b，回轉 x=(y−b)/s；若是兩點差值，Δy=sΔx 而非再加b。應根據用途定義操作，例如兩點相減得到區間、點+區間得到點、區間+區間仍是區間。一些模型可以取絕對溫度平均或加權、換到Kelvin作有效熱物理方程，不能粗暴禁止所有溫度加法；此處指出帶任意零點的點直接相加沒有通用參照不變意義。類似日期時間戳／經過時間、座標與位移向量也常用此區別。對數單位、日曆、貨幣或需參照介質的轉換則可能需要函數或當時資料，不可以一組固定比例代替。

[UCUM規格](https://ucum.org/ucum)提供機器可交換的單位語彙，特殊單位可由非乘法/反函數定義對應至基礎單位；單位語法或可交換編碼本身不會證明某個業務量的轉換合法。正式使用應限定版本、語彙、參照與領域契約，遇未知或歧義單位可拒絕／要求作者修正，不執行不可信輸入的任意算式。

## Pint 固定實碼：一般量綱引擎提供能力，但不是產品種類權威

2027-01-03實讀 [hgrecco/pint bbbb245…](https://github.com/hgrecco/pint/tree/bbbb2451b8ffc5d65f6a1ae90f5e2b7ca7aa2703)（[BSD授權](https://github.com/hgrecco/pint/blob/bbbb2451b8ffc5d65f6a1ae90f5e2b7ca7aa2703/LICENSE)，當日開發快照，不當正式0.26.2發行版）。[非乘法溫度官方文件0.26](https://pint.readthedocs.io/en/0.26/user/nonmult.html)描述offset及delta運算。原始碼例：

- [default_en.txt L207–210](https://github.com/hgrecco/pint/blob/bbbb2451b8ffc5d65f6a1ae90f5e2b7ca7aa2703/pint/default_en.txt#L207-L210)攝氏的offset與華氏的5/9尺度加位移具體分開。
- [nonmultiplicative/definitions.py L20–49](https://github.com/hgrecco/pint/blob/bbbb2451b8ffc5d65f6a1ae90f5e2b7ca7aa2703/pint/facets/nonmultiplicative/definitions.py#L20-L49)先乘尺度再加位移，逆轉先減再除，Decimal運算的常數需配合數值型別；不能只因有Decimal輸入就宣稱所有常數精確。
- [registry.py L75–109](https://github.com/hgrecco/pint/blob/bbbb2451b8ffc5d65f6a1ae90f5e2b7ca7aa2703/pint/facets/nonmultiplicative/registry.py#L75-L109)可為offset unit生成delta unit，以相同scale但無offset；[L245–299](https://github.com/hgrecco/pint/blob/bbbb2451b8ffc5d65f6a1ae90f5e2b7ca7aa2703/pint/facets/nonmultiplicative/registry.py#L245-L299)處理來源、目標offset與量綱，拒絕特定delta/offset不合法轉換，轉進參照量後交給一般轉換核心。產品若要求力矩不與能量互換，需另維護語意kind；本庫原型刻意比一般量綱引擎更嚴，不宣稱Pint會拒絕相同測試。
- 對總和、斜率、變化量、溫度點等，先定義輸入／輸出語意，再獨立測試執行的運算，而不是假定函式庫支援一個單位字串就能正確處理所有聚合、數值型別及領域用語。

只讀源碼，Pint未安裝或運行。不引入新依賴。

## 隔離驗證及精度管理

[數值語意實驗](../../experiments/quantity-semantics/README.md)自編Python標準庫Fraction模型，僅支援明確的少數單位／語意（無外部單位解析）。2883組獨立溫度公式核對、1922反轉換、8個已知值及6個非法條件皆通過。例如0°C=32°F、Δ18°F=Δ10K、30°C−68°F=10K差、68°F+Δ10°C=86°F；拒絕力矩轉能量、機率轉進度及點轉區間。拒絕的業務契約是本原型明定，非宣稱這些單位不可在任何數學或物理模型共同使用。顯示取整案例24.999用一位小數顯示25.0，但實際低於25。結果見[數據](../../experiments/quantity-semantics/results.json)。

精確常數與量值須分開：cm→m及°C↔°F可用精確有理係數，但實際量測值的分辨率、校正誤差及近似定義不會因Fraction或Decimal自動消失。量測可靠性、區間推理及報告有效位數應按實際資料來源另查；符號數學題的合理答案可能要求精確分數或允許近似值，不可僅比較顯示字串，參照[符號等價](symbolic-equivalence.md)。若計算成本過高，可用合理的明確精度及容差，但要保留何時取整（輸入、運算還是顯示）與測試邊界、負數、零值、極端尺度、互逆轉換、單位及類別錯誤。

原型不提供通用單位系統、量綱代數完整型別檢查、任意使用者輸入安全、真實儀器／教材資料、經濟或日期時間模型，也不保證所有公用文件版本一致。來源2027-01-03查閱；實驗為本庫原創。
### 真實SymPy單位引擎的交叉驗證

本機既有SymPy1.14.0；讀同版本原碼 [physics/units/util.py L52起](https://github.com/sympy/sympy/blob/sympy-1.14.0/sympy/physics/units/util.py#L52) 的 convert_to 明確按量綱相容換成指定單位；[check_dimensions L209起](https://github.com/sympy/sympy/blob/sympy-1.14.0/sympy/physics/units/util.py#L209) 檢查各加項的基本維度，含未指定單位的自由符號可跳過。因此「函數未拋錯」不是所有符號都有定義的型別證據。[實際SymPy驗證](../../experiments/quantity-semantics/sympy-results.json)：250公分精確成5/2公尺；公尺+秒拒絕；公尺+x（未知符號）並未拒絕；J與N·m的量綱及轉換相同，轉換結果是joule，語意種類仍應由應用保護；倍數2不改量綱，因此錯誤係數不能由量綱檢查揭露；rad的量綱為1。與本庫依明確種類拒絕錯配的原型形成可操作的分工：套件可提供單位代數，作者／應用仍需聲明每個符號及量的種類、實際公式和適用條件、獨立核對正確數值。這是實際既有SymPy行為，不表示Pint有相同結果，亦非完整方程量綱證明器。
