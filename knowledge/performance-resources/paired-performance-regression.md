# 回歸性能的比較方法：對照、順序、量測層次與不確定性

性能改良要回答的是「同一合法工作、同等品質與正確性下，使用者等待或資源是否改善」，而不是一場 A 較 B 分數好就發布。與[長尾及關聯診斷](observability-and-tail-latency.md)互補：本主題著眼於比較實驗與回歸決策，不是增加不必要的監測。

## 一、先設計可比較範圍

- **等效輸入和輸出**：固定資料／資源版本、同一完整合法流程及品質；量效能的每次運行同樣核對必要結果。不可藉省略驗證、提早回傳、降低美術、跳過活動、延後未完成工作或排除失敗來獲得虛假改善。先定使用者可感的重要差異與容許範圍，不以百分比微小波動強制改功能。
- **明確冷／熱啟動狀態**：首次建立解碼、JIT、索引、資料快取、網路／服務、局部操作重新進入與瀏覽器重整是不同工作。若為 cold，先維持相等合法初態；若為 warm，明確預熱與摘要分開。不以熱狀態比較另一方冷狀態。
- **配對順序與分層重複**：同一裝置時將 A/B 在接近時間的 block 內比對，打散並平衡 AB／BA 順序；若共用資料會被 A 污染 B，先隔離預備狀態。迴圈內重複減少計時器粒度，卻不能當多個獨立開機／worker／瀏覽器結果。可先從少數代表配置看到變異，必要再擴大到不同獨立程序、瀏覽器及裝置、受控背景負載，不任意大量重跑。保持裝置電源、節流／熱、網路、其他程序可解釋，不需要研究者修改使用者的系統電源設定。
- **A/A 負對照、人工已知正對照**：同樣的 A 跑兩次，若足以出現預計要判斷的微小差異，先說環境/方法不足。少量已知有額外計算或等待的版本應反映正確方向；若連這種差異都看不出，檢查計時範圍和等待。負對照不證明 A/B 結果沒有無法觀察的偏差。

## 二、量什麼，以及如何解讀

| 指標 | 真實含意 | 常見混淆 |
|---|---|---|
| wall-clock／單調時間 | 從指定起點至完成的經過時間，含等待及被搶占 | 只測同步 JS / Python 函式但宣稱整個 UI 下載完成 |
| process CPU time | CPU 實際執行此程序的時間 | 不含多數 I/O／sleep／其他程序／GPU，不能取代玩家等待 |
| 可追蹤分配峰值（tracemalloc、heap profiler） | 工具覆蓋的 runtime allocation | 排除工具沒追到的原生／GPU、啟動前分配；不等同整個裝置記憶體 |
| 峰值 RSS | 該程序一生觀察到的 resident memory（依 OS 指標單位） | 可能包括共用頁、程式本身、啟動及 profiler，不能當即時堆大小；多程序 RSS 加總可能重計 |
| 結束時仍 retained 的物件 | 可能的累積或有界快取 | 不是記憶體洩漏證明；一輪回收後正常也不代表長時間穩定 |

各層量測分開，尤其 profiler／trace 開啟會改動時間成本。保存每輪原始 wall／CPU／資源及結果、版本、輸入、暖機和順序；同一實際流程可用多階段診斷定位瓶頸，不把 CPU 減少直接宣稱畫面就更快。比較成對差異或 ratio 時須聲明估計對象（平均比、paired median ratio、p95 等不同）；先檢查分布及順序、極端值，不挑最有利的測量。可信區間的假設若不具備，要如實標示描述性或不確定。統計不顯著不是等效證明；效應明顯但不影響實際產品可忽略，真正不可接受的性能退步要按正式契約驗收。

**主要研究來源（2027-01-03）：** Kalibera、Jones [Rigorous Benchmarking in Reasonable Time](https://doi.org/10.1145/2464157.2464160)（ISMM 2013，作者單位[論文資料](https://kar.kent.ac.uk/33611/)）主張重複應配置到實際主要變異來源（build、execution、iteration），以較少成本估計效應和不確定性，而非機械式固定每層同數量；[Quantifying Performance Changes with Effect Size Confidence Intervals](https://www.cs.kent.ac.uk/pubs/2012/3233/)（2012 作者單位技術報告）關注 ratio of mean 的多層不確定性，本文實驗用的是描述性 paired median，並非重新實作其推論方法。[pyperf 2.11.0 文件](https://pyperf.readthedocs.io/en/stable/run_benchmark.html)明確區分 worker process、warmups、values、loops、校準；任意多跑暖機不保證更可靠。pyperf 官方[總覽](https://pyperf.readthedocs.io/en/latest/)另有 check、compare_to、track-memory 等工具。未安裝 pyperf 或宣稱使用其統計引擎。

### 固定實碼補查：pyperf 的比較值並非所有都是可靠統計推論

唯讀精選 pyperf 2.11.0 main [1bedd09](https://github.com/psf/pyperf/tree/1bedd093306efb31ff5b1eb0456dbce77e3fcf7e)（[MIT COPYING](https://github.com/psf/pyperf/blob/1bedd093306efb31ff5b1eb0456dbce77e3fcf7e/COPYING)實查）。[worker.py](https://github.com/psf/pyperf/blob/1bedd093306efb31ff5b1eb0456dbce77e3fcf7e/pyperf/_worker.py#L74-L116)以 raw value 除 loops × inner loops，暖機值分開，若 calibration 太短增加 loops 並有上限；[L124-L170](https://github.com/psf/pyperf/blob/1bedd093306efb31ff5b1eb0456dbce77e3fcf7e/pyperf/_worker.py#L124-L170)比較暖機兩半的均值、四分位及MAD，亦檢首筆離群。[utils.py](https://github.com/psf/pyperf/blob/1bedd093306efb31ff5b1eb0456dbce77e3fcf7e/pyperf/_utils.py#L87-L120)的雙樣本 t 值要求兩份樣本等長，以 pooled variance 計算。

值得注意，[compare.py L5-L19](https://github.com/psf/pyperf/blob/1bedd093306efb31ff5b1eb0456dbce77e3fcf7e/pyperf/_compare.py#L5-L19)單值互比或 is_significant 例外時回傳 (True,None)，原碼有 FIXME；[後續](https://github.com/psf/pyperf/blob/1bedd093306efb31ff5b1eb0456dbce77e3fcf7e/pyperf/_compare.py#L70-L81)另有最小速度差門檻。此為固定原碼實查，未執行該工具、未推論整個 CLI 所有輸出與版本相同。實際應用的自動 gate 不能只讀 significant bool；還須確認有有效推論所需樣本、方法正常完成、比較指標及效果大小、資料/版本條件，否則明確「比較不足／無法確定」而非聲稱顯著。這是通用工具採納與自我驗收原則，不因工具有某一保守或寬鬆 fallback 就否定其整體價值。

## 三、本庫真運算實驗：即使 A/A 也有假差異

[原創成對測量](../../experiments/paired-performance-regression/README.md)使用實際 Python 3.12.16 JSON 解碼／篩選、固定12,000筆合成資料（666,202 bytes，sum=6,982,254），每模式16個成對 block，AB／BA 平衡固定 seed，每次3個實際工作，三次預熱；每次都驗算答案。分兩次獨立程序執行，不額外製造背景負載，當時雲端有其他正常平行研究，非隔離效能平台。B=同 A（負對照）、B=刻意重複 decode 並保留兩份直到回傳、B=同工作另加4ms sleep（等待正對照）。wall／CPU 使用標準計時器，不開 profiler。比值中位數及對 block 的重抽樣區間是描述性觀測，並非多層獨立統計置信聲明。

| B vs A | 第一次 wall ratio（B/A） | 第二次 wall ratio | 第一次 CPU ratio | 第二次 CPU ratio |
|---|---:|---:|---:|---:|
| 同工作 A/A | 1.094 | 1.124 | 1.105 | 1.121 |
| 多一次 decode | 2.381 | 2.773 | 2.355 | 2.765 |
| 加4ms sleep | 1.091 | 1.431 | 0.929 | 1.033 |

A/A 的描述性95%重抽樣 wall 區間第一次0.922–1.517、第二次0.826–1.265，都跨1；若依任意單輪 5% 門檻，可能錯稱完全相同程式發生退化。多一次 decode 在兩輪均大幅增加 wall 及 CPU，且首輪 wall／CPU 均16/16較慢、次輪均15/16較慢（兩輪資料可查）；加等待的 wall 效應有量測方向但幅度不穩，CPU 接近／跨1，符合等待和計算應分開。具體百分比不是效能最佳化承諾。

另在各模式獨立新子程序執行 tracemalloc 及進程峰值 RSS，不影響上述計時。兩輪一致的 Python 可追蹤 allocation 峰值：原版3,915,471 B、重複 parse 7,844,236 B（約兩倍）、加等待3,915,471 B；回傳後均14,536 B，說明暫時 peak 和回傳後 retained 不同，不證明不存在長期 leak。進程峰值 RSS 約25,000 KiB／37,500 KiB，含 profiler 與啟動。未測真實多次活動、大型產品、手機溫度／耗電、GC 長期行為或使用者 UI。

### 長生命週期：驗收所有權，分辨暫時殘留、有界快取與真正漏失

另以真 Node v24.24.0 V8 13.6.233.17 隔離子程序每輪20次「開啟→關閉」合成活動，共8輪／160次，每次64 KiB Buffer。乾淨版移除事件 handler、有界版清 handler 但保留最近4個資源、刻意漏失版閉畫面仍保留所有 callback（callback closure 引用 Buffer）。本實驗只用內建 EventEmitter 和真 V8 memoryUsage，診斷性兩次 forced GC、相同測量邊界，不是產品正常執行要求。[結果](../../experiments/paired-performance-regression/lifecycle-results.json)顯示：

| 結尾 | 舊 handler / 截止時收到舊 ping | Cache entries | ArrayBuffers 增量 | JS heapUsed 增量 |
|---|---:|---:|---:|---:|
| 清理 | 0／0 | 0 | 0 B | 38,776 B |
| 有界快取 | 0／0 | 4 | 262,144 B | 39,792 B |
| 漏失版 | 160／160 | 0 | 10,485,760 B | 91,264 B |

若只檢 JS heapUsed，約91KB變化會漏掉10 MiB外部 Buffer；若只看記憶體較高，有界快取可能被誤判成漏失。所有權與真回呼、快取容量是關鍵可確定的證據。另[測量框架仍活著的反例](../../experiments/paired-performance-regression/lifecycle-frame-residual.json)：原先在放置 Buffer 的 async frame內 await snapshot，乾淨版 handler=0、cache=0 但 arrayBuffers 留65,536 B；將建立／結束活動的同步 block 返回後再測，同樣資料 cleanup ArrayBuffers=0。探針自身 local 變數可能留住資源，不能把每個瞬時非零值都視為產品洩漏。上述每模式 fresh process，未量真 DOM、WebGL／GPU、音訊或真機；forced GC 僅隔離診斷，正式效能體驗不能靠手動 GC 或強制停止應用掩飾。

官方 [Node.js v24.24.0 memoryUsage](https://nodejs.org/download/release/v24.24.0/docs/api/process.html#processmemoryusage) 區別 JS heap、external、arrayBuffers與process RSS，[events](https://nodejs.org/download/release/v24.24.0/docs/api/events.html)實際 listener 生命週期。現有執行版同時唯讀核對內建 events（SHA256 6da38d011d60d106a55616f6d4d67c59cb61b6478d7a247c85bd576b867547a8）removeListener 按實際 function 引用移除、listenerCount 計算存在的 listener；internal/process/per_thread（SHA256 4c4bf8e32964fe1a18e15ea4a38ead7738955685af7db5555e0d40ea6cc7bece）讀原生 memoryUsage 各欄，非由 JS heap 直接推算 external；未改動 runtime，對應公開 Node 原始碼 [v24.24.0 events](https://github.com/nodejs/node/blob/v24.24.0/lib/events.js)、[process per_thread](https://github.com/nodejs/node/blob/v24.24.0/lib/internal/process/per_thread.js)。[Chrome DevTools 記憶體](https://developer.chrome.com/docs/devtools/memory-problems)建議從重複操作趨勢、detached nodes、retainers 及 allocation timeline定位；本輪不冒稱 Chrome 或真 GPU heap 對應 Node 的數字。

**取捨：** 一個有用的回歸檢查應包括代表性合法工作及可辨識的超標狀態；相同實作的負對照告訴我們現環境的分辨能力。測量噪聲較大時先查原因和分階段比較，不盲目多跑幾千次，也不因多工研究時的單筆波動就改正式功能。必要時把真正性能比較安排獨立時段，分別看 CPU、等待、資源峰值及長期 retained。
