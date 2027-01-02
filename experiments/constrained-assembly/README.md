# 有約束組合的可延伸性與動態完整計畫

獨立合成測試，標準函式庫即足夠。參見[有約束自適應組合](../../knowledge/education-learning/constrained-assembly.md)。

以 Python 3.12.16 重現：執行 python3 constrained-assembly.py --output /tmp/constrained-assembly.results.json，再以 cmp 比較本庫 JSON。每組seed 12項，3類×4，組合要求6項（每類2）、時間預算及互斥。先構造一個合法見證，完整枚舉 12 choose 6 各池924種候選，核實各池均有解。

128池，各1～108可行組合。局部最高效益貪婪44池走死路；做可延伸性前瞻則128全有解，但32個仍比完整最優解低。動態每輪改變效益並將已執行項固定的全長重組128池皆能完成；刻意取走所有剩餘候選後，128池均正確查得目前無完整方案。合成效益不是正式試題資訊或遊戲樂趣的測量。

[結果JSON](constrained-assembly.results.json)保留全部統計及seed=2的完整死路反例與可行見證。完整池可用seed重建。不是MIP solver效能、IRT模型、正式題庫效果或任意順序限制的驗收。
