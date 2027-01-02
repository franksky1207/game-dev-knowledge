# 實驗與實證索引

正式研究正文位於[知識](../knowledge/README.md)。各實驗一組目錄對應可重現的原始程式、結果、代表圖與說明，記錄條件與限制；不按每次研究重複建立正式知識報告。

| 問題領域 | 實驗 |
|---|---|
| 介面・視覺與布局 | [HUD局部襯底](hud-scrim/README.md)、[焦點連續性](focus-continuity/README.md)、[設計代幣作用域](token-scope/README.md)、[多欄適應](adaptive-panes/README.md)、[繁中斷行](cjk-wrap/README.md)、[感知配色](perceptual-color/README.md)、[同時比較](simultaneous-comparison/README.md)、[容器查詢](container-context/README.md)、[布局及視覺視口](viewport-coordinate/README.md)、[版面錨點與CLS](layout-anchor-stability/README.md)、[強制配色](forced-colors/README.md) |
| 介面・命令與可及性 | [命令互動](command-workflow/README.md)、[拖曳意圖與可取消提交](drag-intent/README.md)、[狀態回饋通道](status-channel/README.md)、[低動態生命週期](motion-lifecycle/README.md)、[Canvas語意投影](canvas-semantic-projection/README.md)、[輸入事件所有權](input-ownership/README.md)、[長時操作焦點](long-operation-focus/README.md)、[通知所有權](announcement-owner/README.md)、[選擇性更正](selective-correction/README.md)、[有效觸控面積](hit-area-occlusion/README.md)、[結構化修訂](structured-review/README.md)、[跨語資料字串](localized-data-strings/README.md)、[字素編輯](grapheme-editing/README.md) |
| 渲染、動畫與資源 | [穩定視覺槽位](stable-visual-slots/README.md)、[模擬及呈現時鐘](presentation-time/README.md)、[紋理表示預算](texture-budgets/README.md)、[緩存與預取](asset-prefetch/README.md)、[Canvas分塊快取](chunk-cache/README.md)、[可中斷動態](retarget-motion/README.md)、[環景構圖](panorama-framing/README.md)、[程序美術家族](procedural-visual-family/README.md)、[透明合成及圖集](alpha-atlas/README.md)、[距離場符號](distance-field/README.md)、[像素相位](pixel-phase/README.md)、[色彩空間合成](color-space-blend/README.md) |
| 音訊 | [淡化曲線與聲部預算](audio-envelope/README.md)、[單聲道回饋](mono-feedback/README.md)、[循環接點及解碼](audio-loop-integrity/README.md) |
| 經濟與時間 | [長期經濟及首達分布](economy-progression/README.md)、[事件切點及離線推進](deterministic-time/README.md)、[節奏與難度控制](adaptive-pacing/README.md)、[內容生成分布](procedural-content-diversity/README.md) |
| 教育與資料視覺化 | [評量題目變體](assessment-variants/README.md)、[複習間隔模型](retention-interval/README.md)、[圖表標籤](chart-label-placement/README.md)、[數學圖形](geometry-view/README.md)、[題目診斷](item-diagnostics/README.md)、[題組約束](constrained-assembly/README.md)、[SSA唯一性](ssa-authoring/README.md)、[函數域與繪圖](function-domain-plot/README.md)、[幾何標註布局](diagram-label-layout/README.md)、[跨群表現尺度](cohort-standardization/README.md) |
| 資料・交易、版本及安全 | [IndexedDB原子命令](idb-atomic-commands/README.md)、[非同步世代](async-generation-fence/README.md)、[資料遷移](schema-migration-safety/README.md)、[產物追溯](provenance-check/README.md)、[安全匯入](bounded-import-and-minimal-export/README.md)、[Web版本一致](web-release-cache-consistency/README.md)、[內容完整性證據](cache-integrity-evidence/README.md)、[資源封包傳輸](resource-packs/README.md)、[發布信任邊界](release-trust-boundary/README.md)、[SQLite程序中斷](sqlite-crash-receipt/README.md)、[瀏覽器外部備份](web-origin-recovery/README.md)、[文字識別](normalized-identities/README.md) |
| 工程・驗收與診斷 | [模型式回歸反例](model-based-command-traces/README.md)、[代理驗收](agent-evidence-gates/README.md)、[追蹤與長尾](trace-and-latency-diagnostics/README.md)、[測試oracle](oracle-mutation/README.md)、[變更影響選測](impact-selection/README.md)、[Flaky診斷](flake-diagnosis/README.md)、[消費端契約](consumer-contract/README.md)、[成對效能回歸](paired-performance-regression/README.md)、[引用定位](annotation-anchor/README.md) |
| 敘事、數學與推理 | [狀態圖](story-state-graphs/README.md)、[符號等價](symbolic-equality/README.md)、[敏感度／配對](sensitivity-paired/README.md)、[最佳化界限](pareto-constraints/README.md)、[穩健幾何判定](geometry-predicates/README.md)、[逐步方程推理](algebra-step-relations/README.md) |
| 文件與出版 | [語意文檔往返](document-roundtrip/README.md)、[教育文件分頁](assessment-print/README.md)、[版本依賴投影](edition-dependency-projection/README.md) |
| 資訊檢索 | [知識查詢比較](knowledge-search/README.md) |

皆是隔離實驗而非正式遊戲或真機驗收。新增實驗時保留可重現方式、結果及主題連結，按價值擴展結構。
