# 檔案相依與回歸選擇小型實證

通用主題：[變更影響](../../knowledge/ai-engineering/changed-impact-testing.md)。Python 標準函式庫、自編臨時資料及六個確實讀取檔案的函式，沒有操作正式產品或外部工具。

```sh
python run.py > results.json
```

原始資料及十二個變更由程式建立於 TemporaryDirectory，完成自動清除。每種情況都真實執行六個函式以取得結果，檔案 API 分開記已讀、曾查缺檔、已列舉目錄。尋找 baseline 與變更版實際輸出不同項，以此建立本實驗的選擇真值；改變結果可能是合法的功能變更，不當成正式缺陷。三種手工選擇策略加全量基準各自計算實際觀測改變而未選、過度選擇、總數。不借用全量變更結果選測試，選擇依據只有舊執行 evidence 及原先宣告。未知 build 配置明確採全量，目錄前綴較保守。

[資料](results.json)保存全部十二種情境、每個選擇器名稱與實際選中／漏掉／過度選擇測試及舊資料相依。這是可解釋、人工設計的小型真實檔案模型，不是 Bazel、Jest 或產品實測；籠罩不到網路、不同 process、symlink、未列出的配置、跨時鐘及 API 等依賴，使用前需完整依賴契約。次數不等於實際測試耗時。

追加 context-only 隔離 fixture：兩種版型檔案、四種變更、全量讀取作真值，舊成功讀取 trace 對三個實變更漏兩個（context-only 與 context+新活動檔）；加入 context 差異後漏0。不是改真實 OS 環境，輸入 context 由 fixture 控制。
