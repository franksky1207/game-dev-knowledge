# 有限故事狀態圖的可達性與安全性

2027-01-02 自編純Python 3.10+標準函式庫。不是正式作品、原始碼移植或真玩家。抽象故事設定：玩家有2資源，買鑰匙需2資源，非必要紀念物可花1，另需閱讀線索才可穿過門取得一次獎勵。狀態為地點、鑰匙、資源、線索、門、完成和獎勵次數。有限空間內按每個可用行動真實更新狀態，保存每個初次出現狀態的最短序列，再以完成集合逆向遍歷。

```sh
python3 experiments/story-state-graphs/verify-story.py > /tmp/story-results.json
cmp /tmp/story-results.json experiments/story-state-graphs/story.results.json
```

| 情境 | 可達狀態 | 無法完成 | 可重複獎勵 |
|---|---:|---:|---|
| 可任意耗盡資源 | 43 | 16 | 否 |
| 買紀念物須保留必要資源 | 27 | 0 | 否 |
| 透過線索提供替代取得 | 73 | 0 | 否 |
| 替代取得＋錯誤允許重複獎勵 | 91 | 0 | 是 |

全部靜態地點圖皆能連到終局；無「沒有任何行動」的未完成死路，但首例可以走路仍永遠無法完成。四種皆有探索循環，故可達性不等同必然終止。完整反例、狀態及條件見[程式](verify-story.py)、[數據](story.results.json)，兩次重跑位元相同。只證明該合成有限狀態模型，實際無界資源、其他人物、玩家自行退出、時間及多世界狀態需要另測。[通用敘事知識](../../knowledge/narrative-interaction/stateful-story-graphs.md)。
