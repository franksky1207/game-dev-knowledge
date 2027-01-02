# 可靠資料、存檔與同步

本機／分散式資料、所有權、交易持久、恢復、收斂及業務不變條件。

## 目前主題

- [命令、收據與可靠本機存檔](atomic-command-persistence.md)
- [Local-first與業務不變條件](local-first-and-convergence.md)
- [非同步生命週期、取消與重播](async-lifecycle-and-replay.md)
- [資料版本演進與遷移](schema-evolution-and-migration.md)

- [瀏覽器外部備份與全失恢復](web-origin-recovery.md)

- [有序投影、重播與水位](ordered-projection-replay.md)

- [民用時間與周期事件](civil-time-recurrence.md)

- [有效時間及雙時間更正](temporal-corrections.md)

## 關聯知識

- [權威事件](../game-systems/authoritative-events.md)
- [模型式回歸](../ai-engineering/model-based-regression.md)

## 跨域案例入口

研究或產品定量報表從匯入到修正、分析與發布：先核對[格式、資料型別及身份](schema-evolution-and-migration.md)，同時保留[有效時間／當時已知](temporal-corrections.md)，固定查詢快照與[分子分母](../data-visualization/simultaneous-comparison.md)，再依[出版及匯出](../document-publishing/structured-document-conversion.md)、[用途最小化](../security-privacy/bounded-import-and-data-minimization.md)選擇對外投影。需恢復才以[獨立備份](web-origin-recovery.md)及適當認證保存並合法還原。這是問題導航，非每項產品強制流程或正式採用。

[返回知識索引](../README.md)｜[管理入口](../../management/README.md)
