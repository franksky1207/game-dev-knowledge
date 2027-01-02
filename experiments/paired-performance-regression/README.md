# 實運算成對回歸比較

通用主題：[性能回歸比較](../../knowledge/performance-resources/paired-performance-regression.md)。Python標準庫，固定12,000筆合成JSON；每次測試核對解析篩選的相同總和。每 B 情境與 A 在16對平衡AB/BA順序測量，每次3個工作，另有暖機。單程序中計時、每個 B 與 A 的 wall和CPU原始值、配對ratio中位數及2000次固定seed的描述性bootstrap，另每個模式以獨立子程序做 tracemalloc 和 Linux ru_maxrss（KiB）。記憶體測量不和時間測量混用。無新依賴、真裝置、正式產品或背景負載注入。

```sh
python run.py > results.json
python run.py > results-recheck.json
```

兩次真實執行，[首輪](results.json)、[再次](results-recheck.json)保持完整原始資料及環境版本。時間及 RSS 自然不要求逐 byte 可重現；資料雜湊及應答結果才需相同。A/A 負對照兩次有表面9–12%差異，描述性區間均跨1；重複 decode 正對照兩輪CPU及wall明顯變慢，allocation peak約翻倍；加4ms等待之wall增加而CPU區間跨1。當時同一雲端另有正常研究，多工負載可造成變動；不是實際產品精確效能承諾或正式統計檢定。bootstrapping同一程序配對不能替代多裝置、多程序、多階層獨立重複。

真 Node 記憶體生命週期：node lifecycle-retained.cjs > lifecycle-results.json；node lifecycle-retained.cjs --measure-in-frame > lifecycle-frame-residual.json。每模式自建 fresh process、160 session ×64KiB buffer、有界4個、診斷GC與真正 handler/count/ping。第一版 frame 仍活著乾淨版暫留64KiB，改退出同步 block 後才量即0；保留兩版重現，避免測量器自身保留被誤當漏失。EventEmitter fixture suppress MaxListeners warning 僅為刻意漏失對照，此行不是正式產品修正建議。
