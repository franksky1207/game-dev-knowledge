# 來源可追溯的內容、資產與軟體產物

## 完整性、來歷、權限及內容品質是四件事

大規模AI輔助創作、圖像衍生、遊戲資料、教材、應用程式建置都需要追查產物來自哪份已核對來源。雜湊可識別特定資料，但不能證明誰創作、授權可用、內容真實、是否有安全問題或藝術／教學品質。即使來源證據與驗收全部通過，也不表示允許所有用途；允許的使用情境、權利人及範圍需另外核對。沒有有效授權不能自動視為允許，對引用研究、程式依賴、修改後素材、輸出以及再散布應分別處理；個案不確定時向有權者取得授權或請專業人員核對。這是通用工程分工，不提供個案法律意見。

| 要回答的問題 | 適當證據 |
|---|---|
| 這個檔案是當時通過驗收的版本嗎 | 內容digest、固定來源commit、實際讀回 |
| 它如何產生 | 原始材料／衍生關係、工具版本、輸入設定、建置身分、變更歷史 |
| 我可以如何使用／發布 | 文件／程式／媒體各自來源、權利及授權條件、許可審查紀錄 |
| 結果是否符合目標 | 受影響功能的真實／隔離／人工品質證據，對應實際來源digest |

## 成熟標準與實碼

2027-01-02 查閱。這些標準不是互相替代，也不是此庫已合規或簽章的聲明。

- [SPDX 3.0.1 scope](https://spdx.github.io/spdx-spec/v3.0/scope/)與[Licensing Profile](https://spdx.github.io/spdx-spec/v3.0.1/model/Licensing/Licensing/)分開artifact、來源／組成關係、宣告及判定授權；宣告（declared）是檔案實際找到的資料，concluded是有依據的判斷，不可混淆；[license expressions](https://spdx.github.io/spdx-spec/v3.0.2/annexes/spdx-license-expressions/)表示AND、OR、WITH及LicenseRef等組合，不要自己粗略拆字串判斷合法性。
- [FSFE REUSE 3.3](https://reuse.software/spec/)提供檔案內或相鄰 .license、REUSE.toml集中註記方式。實讀 [reuse-tool 6.3.0 固定快照3dc7613](https://github.com/fsfe/reuse-tool/tree/3dc7613625d82c67505bb846316808f84a84703e)的 [project.py](https://github.com/fsfe/reuse-tool/blob/3dc7613625d82c67505bb846316808f84a84703e/src/reuse/project.py#L207) 如何合併檔案、.license和全域註記及precedence，[REUSE.toml](https://github.com/fsfe/reuse-tool/blob/3dc7613625d82c67505bb846316808f84a84703e/REUSE.toml)、[pyproject](https://github.com/fsfe/reuse-tool/blob/3dc7613625d82c67505bb846316808f84a84703e/pyproject.toml)實際以不同授權覆蓋文檔、程式及其他資料，套件metadata合併標示 Apache-2.0、CC0-1.0、CC-BY-SA-4.0、GPL-3.0-or-later；不是整庫一種授權適用所有檔案。未安裝／執行工具或判定第三方實際再散布合規。
- [SLSA 1.2 Build Provenance](https://slsa.dev/spec/v1.2/build-provenance)從輸出subject digest、buildDefinition、externalParameters、resolvedDependencies到builder身分，消費者核對預期來源與產物；[Build requirements](https://slsa.dev/spec/v1.2/build-requirements)另涉及可信建置控制面與簽署等級。僅在自建manifest內宣告來源不等於達到任何SLSA level；可解析的描述、實際信任鏈與真實證據仍分開。
- [C2PA 2.3 Content Credentials說明](https://spec.c2pa.org/specifications/specifications/2.3/explainer/Explainer.html)的manifest/claims/簽章可附帶數位內容來源／變更及生成式AI聲明；有效的憑證只提高來歷資訊完整性及可查證性，不能保證描述真實、內容事實、所有者或授權已確認。媒體可能經非支援工具而失去或中斷證據鏈，不因缺憑證自動宣稱偽造。不能任意收錄私密創作過程、個資或不必公開的來源資訊。

## 對獨立創作與工程的輕量應用

- 先分辨「來源ID＋版本」和「本地檔案路徑」，再建立有價值的衍生關係。資料記錄最少必要的名稱、來源／版本／取得方式、使用階段、適用授權及核對時間、產物digest、衍生自何份父來源digest、工具與重要參數；審查與正式採用須對應具體版本。如果來源重新生成、重新編碼或模型設定改變，即使檔名沒變也重新核對受影響的下游和憑證。
- 批次轉換時用父資產及產物的鍵、範圍與清單，不以全部重新生圖或重新驗收取代影響範圍分析。資料清單可以是可產生的索引，由原始資產及權威紀錄推導，不強迫每件衍生物建立長報告。完全重複素材可以共用索引，但不要因內容相同就推斷權利或用途一致。
- 在必要發布邊界核對本機實際檔案、輸出manifest、原始commit、建置資產完整、版本讀回及權限適用；若來源缺少、hash錯誤、父版本變化、審查無效或遞迴循環，先標示待重驗。依產品風險選使用者核對或外部簽章；僅用無簽章單機清單不應宣稱防供應鏈攻擊或具有法律證明。證據及資料欄位也需避免公開可被利用的私密內容。

[原創合成manifest檢查](../../experiments/provenance-check/README.md)九個案例中，7個資料不一致／缺審查狀態等拒絕，正常及偽造但格式完整的授權字串兩者皆通過。後者是刻意保留的信任反例：本機檢查不能認定權利人授權，也無法從雜湊找出有意偽造的完整資料鏈。未做簽章、第三方合規、正式作品或真實資產審查。和[第三方工具採納](third-party-tools.md)、[代理任務證據](agent-task-evidence.md)互補：檢查工具結果及資料來歷，仍不代替人類裁決。
