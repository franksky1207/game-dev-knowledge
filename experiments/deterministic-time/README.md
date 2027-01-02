# 分段推進與門檻事件的離線精確度

2027-01-02自創合成模型，用於驗證積分／門檻事件的數值風險，而非原遊戲測速；無第三方依賴、無外部程式。方法及應用見[真實時間與數學推進](../../knowledge/game-systems/deterministic-time.md)。

## 重現

Python 3標準函式庫；已在3.12.16執行並重跑，JSON逐位元相同：

```sh
python3 run.py > /tmp/deterministic-time-results.json
cmp results.json /tmp/deterministic-time-results.json
```

[run.py](run.py)的所有狀態及時間運算均為Fraction，輸出轉為小數方便比較。模型一：Y初值1、X初值0，X的速率為2Y、Y的速率為3，共120秒，前／後取樣及解析積分比較。模型二：每秒產率1+2×等級，購買成本10+3×等級，最多升10次、立即可購買，對照精確事件時間與在步長結尾採購。兩者同用60、20、10、1、0.1秒粒度；模型二以六個不同時間切點檢查事件與餘額分段等價。

[results.json](results.json)記錄全部結果及每次購買時點。合成假設沒有隨機、上限重置、負時間、事件失敗、真實產品持久化及網頁排程成本；不應將結果誤差率套到其他遊戲或產品，也不能證明真機效能。
