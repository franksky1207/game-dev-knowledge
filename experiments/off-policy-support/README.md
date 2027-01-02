# Off-policy evaluation 的模型錯誤與序列支持

`python check.py`（Python 3.12 標準庫）輸出 `results.json`，重跑逐字比對一致。所有資料為自建有限合成模型。

1. 2個情境，各3種動作、不同歷史機率及成功概率；目標選定情境對應動作。枚舉所有 (情境,動作,結果) 的真實機率以獨立計算 DM、IPS、DR，對照從目標策略直接取得的價值。
2. 枚舉每步均勻二選一的有限路線，目標全選1，成功收益只在全部選1時發生。以 Fraction 計算重要性估計一、二階矩，與解析式比對；另以首步收益說明逐決策權重只需對應前綴，而終點收益無法如此。20步、1萬條歷史路線用二項分布解析式計算無匹配機率（非隨機跑1萬條）。
3. 不是實際學生、玩家或真實推薦策略。未驗證動態環境、未知行為策略、有限樣本漸近區間、非獨立觀察或完整 DR 序列算法。

參考原論文 [Dudík et al 2011](https://icml.cc/2011/papers/554_icmlpaper.pdf)、[Jiang & Li 2016](https://proceedings.mlr.press/v48/jiang16.html)，以及 [OBP 0.5.5 原始碼（Apache-2.0）](https://github.com/st-tech/zr-obp/blob/8cbd5fa4558b7ad2ba4781546d6604e4cc3e07c4/obp/ope/estimators.py)。未安裝執行上游套件。
