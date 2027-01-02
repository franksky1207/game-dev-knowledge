# 實驗與實證索引

正式研究正文位於[知識](../knowledge/README.md)。各實驗一組目錄對應可重現的原始程式、結果、代表圖與說明，記錄條件及限制。依研究問題查找，不按日期堆疊正式知識；跨域實驗由正式知識內部引用。

## 介面、互動與可及性

- **布局與文字**：[HUD局部襯底](hud-scrim/README.md)、[多欄適應](adaptive-panes/README.md)、[容器查詢](container-context/README.md)、[布局及視覺視口](viewport-coordinate/README.md)、[版面錨點與CLS](layout-anchor-stability/README.md)、[繁中斷行](cjk-wrap/README.md)、[跨語資料字串](localized-data-strings/README.md)、[在地數值解析](localized-number-parse/README.md)、[字素編輯](grapheme-editing/README.md)
- **畫面語意與控制**：[設計代幣作用域](token-scope/README.md)、[感知配色](perceptual-color/README.md)、[強制配色](forced-colors/README.md)、[同時比較](simultaneous-comparison/README.md)、[有效觸控面積](hit-area-occlusion/README.md)、[Canvas語意投影](canvas-semantic-projection/README.md)、[離屏內容查找](content-discoverability/README.md)、[多來源輸入](input-source-aggregation/README.md)
- **命令、焦點及回饋**：[焦點連續性](focus-continuity/README.md)、[命令互動](command-workflow/README.md)、[拖曳意圖與可取消提交](drag-intent/README.md)、[輸入事件所有權](input-ownership/README.md)、[狀態回饋通道](status-channel/README.md)、[語意捲動恢復](semantic-scroll-restoration/README.md)、[長時操作焦點](long-operation-focus/README.md)、[錯誤定位脈絡](error-context-navigation/README.md)、[通知所有權](announcement-owner/README.md)、[低動態生命週期](motion-lifecycle/README.md)
- **校正與復原**：[選擇性更正](selective-correction/README.md)、[未確認意圖](optimistic-intent-ui/README.md)、[結構化修訂](structured-review/README.md)、[長工作續行](long-workflow-resume/README.md)

## 渲染、美術、動畫與聲音

- **素材管理**：[近似素材識別界線](asset-similarity-boundary/README.md)

- **空間及材質**：[穩定視覺槽位](stable-visual-slots/README.md)、[環景構圖](panorama-framing/README.md)、[程序美術家族](procedural-visual-family/README.md)、[透明合成及圖集](alpha-atlas/README.md)、[距離場符號](distance-field/README.md)、[像素相位](pixel-phase/README.md)、[色彩空間合成](color-space-blend/README.md)
- **時鐘與資源**：[模擬及呈現時鐘](presentation-time/README.md)、[可中斷動態](retarget-motion/README.md)、[紋理表示預算](texture-budgets/README.md)、[圖像方向及錨點](image-orientation-contract/README.md)、[緩存與預取](asset-prefetch/README.md)、[Canvas分塊快取](chunk-cache/README.md)
- **音訊**：[淡化曲線與聲部預算](audio-envelope/README.md)、[單聲道回饋](mono-feedback/README.md)、[循環接點及解碼](audio-loop-integrity/README.md)

## 遊戲與敘事系統

- **經濟與節奏**：[長期經濟及首達分布](economy-progression/README.md)、[事件切點及離線推進](deterministic-time/README.md)、[節奏與難度控制](adaptive-pacing/README.md)
- **創作與玩法**：[狀態圖](story-state-graphs/README.md)、[作者預覽跨版](author-replay-identity/README.md)、[分層動畫作者契約](animation-layer-contract/README.md)、[內容生成分布](procedural-content-diversity/README.md)、[亂數串流身份](random-stream-contract/README.md)、[謎題解結構](puzzle-solution-structure/README.md)

## 數學、教育及資料視覺化

- **推理及數學建模**：[符號等價](symbolic-equality/README.md)、[實根隔離](polynomial-root-isolation/README.md)、[數學分支與主值](math-branch-semantics/README.md)、[線性數值條件](linear-conditioning/README.md)、[逐步方程推理](algebra-step-relations/README.md)、[穩健幾何判定](geometry-predicates/README.md)、[動態距離場](incremental-route-field/README.md)、[量和單位](quantity-semantics/README.md)、[保形內插](shape-preserving-interpolation/README.md)、[弧長重參數](arc-length-reparameterization/README.md)、[曲線離散化](bezier-flattening/README.md)、[敏感度／配對](sensitivity-paired/README.md)、[最佳化界限](pareto-constraints/README.md)、[因果政策估計](causal-policy-evaluation/README.md)、[離線政策支持度](off-policy-support/README.md)、[線性不可行證明](linear-feasibility-certificates/README.md)、[分批合併統計](mergeable-metrics/README.md)、[序列觀察與多重比較](sequential-evidence/README.md)、[重複與聚群推論](clustered-observations/README.md)
- **圖形及教學呈現**：[圖表標籤](chart-label-placement/README.md)、[連動圖表查詢](linked-chart-query/README.md)、[統計分母血緣](denominator-lineage/README.md)、[地理座標契約](geospatial-coordinate-contract/README.md)、[數學圖形](geometry-view/README.md)、[函數域與繪圖](function-domain-plot/README.md)、[幾何標註布局](diagram-label-layout/README.md)
- **評量與學習**：[評量題目變體](assessment-variants/README.md)、[多模態構念](modality-task-contract/README.md)、[變體語意家族](semantic-variant-families/README.md)、[SSA唯一性](ssa-authoring/README.md)、[題目診斷](item-diagnostics/README.md)、[測量信度](measurement-reliability/README.md)、[學習歷程](knowledge-tracing/README.md)、[題組約束](constrained-assembly/README.md)、[複習間隔模型](retention-interval/README.md)、[遷移任務矩陣](transfer-task-matrix/README.md)、[跨群表現尺度](cohort-standardization/README.md)、[基線選擇與成長](baseline-selection/README.md)

## 資料可靠性、安全與效能

- **存檔及業務交易**：[IndexedDB原子命令](idb-atomic-commands/README.md)、[SQLite程序中斷](sqlite-crash-receipt/README.md)、[瀏覽器外部備份](web-origin-recovery/README.md)、[認證加密備份](encrypted-backup-envelope/README.md)、[非同步世代](async-generation-fence/README.md)、[資料遷移](schema-migration-safety/README.md)、[雙時間更正](bitemporal-correction/README.md)、[欄式schema血緣](columnar-schema-lineage/README.md)、[文字解析契約](structured-parser-contract/README.md)、[穩定身份與名稱](identity-name-contract/README.md)、[快照與分頁](snapshot-pagination/README.md)、[JSON差量契約](json-delta-contract/README.md)、[投影水位與重播](projection-watermark/README.md)、[事件時間窗](event-time-window/README.md)、[歷史壓縮](history-compaction/README.md)、[民用時間](civil-time/README.md)
- **資源、來源及安全**：[安全匯入](bounded-import-and-minimal-export/README.md)、[文字識別](normalized-identities/README.md)、[Web版本一致](web-release-cache-consistency/README.md)、[內容完整性證據](cache-integrity-evidence/README.md)、[資源封包傳輸](resource-packs/README.md)、[發布信任邊界](release-trust-boundary/README.md)、[產物追溯](provenance-check/README.md)、[引用定位](annotation-anchor/README.md)
- **品質驗收與診斷**：[模型式回歸反例](model-based-command-traces/README.md)、[代理驗收](agent-evidence-gates/README.md)、[依賴鎖定](dependency-lock-boundary/README.md)、[校準與覆蓋](calibration-and-coverage/README.md)、[追蹤與長尾](trace-and-latency-diagnostics/README.md)、[測試oracle](oracle-mutation/README.md)、[SQL不變量](query-invariant/README.md)、[變更影響選測](impact-selection/README.md)、[Flaky診斷](flake-diagnosis/README.md)、[消費端契約](consumer-contract/README.md)、[成對效能回歸](paired-performance-regression/README.md)、[有界工作佇列](bounded-work-queues/README.md)

## 文件創作、出版及檢索

- **作者互動、版本與輸出**：[語意文檔往返](document-roundtrip/README.md)、[教育文件分頁](assessment-print/README.md)、[版本依賴投影](edition-dependency-projection/README.md)、[語意搬移](semantic-doc-move/README.md)、[選取映射](editor-selection-map/README.md)、[結構化貼上](structured-paste/README.md)、[PDF標記順序](tagged-pdf-order/README.md)、[PDF導航與書籤](pdf-outline-navigation/README.md)、[試算表往返](spreadsheet-roundtrip/README.md)、[掃描OCR與版面](ocr-layout/README.md)、[數學OCR語意](math-ocr-semantics/README.md)、[MathML權威往返](mathml-authority-roundtrip/README.md)
- **查詢**：[知識查詢比較](knowledge-search/README.md)、[正規化原文高亮](normalized-highlight/README.md)

皆是隔離實驗或經明確標記的來源實碼／工程衍生證據，而非一律正式遊戲或真機驗收。新增實驗時保留可重現方式、結果及主題連結，按價值擴展結構。
