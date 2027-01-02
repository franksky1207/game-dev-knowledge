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

## 來源定位與文件修正的版本漂移

AI摘要、教育教材勘誤、研究引用、共編評論若只保存頁碼／行號／字元範圍，文件一旦插字、換序或改版便可能把引用或校正指向錯誤段落。[W3C Web Annotation Data Model 2017 REC](https://www.w3.org/TR/2017/REC-annotation-model-20170223/) 區分 source/state 與 selector；TextQuoteSelector 提供 exact、prefix、suffix，有相同文字時可借上下文區分；TextPositionSelector賴特定正規化文字流及起訖code point位置，易受內容改版影響，應搭配可定位版本的State。文字引用也要最小化：不要為可追溯性而將使用者整份私人文件、未授權內容或註解上下文公開保存。

實讀[Hypothesis client 固定1c9d82c](https://github.com/hypothesis/client/tree/1c9d82c8beed244d42cb2f685ae17fdf4824ad70)（[BSD-2-Clause](https://github.com/hypothesis/client/blob/1c9d82c8beed244d42cb2f685ae17fdf4824ad70/LICENSE)，2027-01-03查閱，未執行/安裝）的 [anchoring/html.ts](https://github.com/hypothesis/client/blob/1c9d82c8beed244d42cb2f685ae17fdf4824ad70/src/annotator/anchoring/html.ts)：依序先嘗試range、position，若同時有exact quote則比對其所選文字，再退至quote或媒體時間；[types.ts](https://github.com/hypothesis/client/blob/1c9d82c8beed244d42cb2f685ae17fdf4824ad70/src/annotator/anchoring/types.ts) 以rendered文字讀取exact與32字元左右上下文、配對後轉回raw text位置。這是以閱讀／註解重定位為目的，不等於能授權AI直接覆寫最新正式資料或保證每一次重複文字定位唯一；該固定原碼的文字表示需另結合實際標準與DOM/瀏覽器相容性核對。

自行整合：引用票據保留來源URI/commit/內容hash、穩定段落或資料ID、必要上下文、明確位置單位及實際來源版本。內容更新後應區分「同版本且精確驗證」「版本已變但有唯一可檢查候選」「多重歧義」「失去來源／無匹配」；對新版本的語義校訂，要重新閱讀並確認相關上下文，候選唯一不等於原判斷必然仍適用。段落消失不默默移到別頁同一句；可呈現原版及候選並標示當前修正未執行。JS string length/index用UTF-16 code units，Unicode code point及使用者看到的grapheme cluster皆不同；文字正規化（合字、換行、HTML文字節點與PDF文字流）必須有明確映射，不可把固定字數當成通用offset。長文及中文數學符號等須以實際呈現與讀回驗證。

[原創定位反例](../../experiments/annotation-anchor/README.md)：繁中加emoji「正確資料」位置為UTF-16 11、code point 9、grapheme 8，誤把9當JS索引會選出「標：正確」；重排保留stable ID及段落hash仍命中，插字後一候選需要確認，重複上下文為兩候選、換字、改上下文及刪原段均拒絕自動重定位。它是原創字串與資料定位模型，不是實測Hypothesis、PDF、HTML或正式資料修改。與[選擇性復原及校正](../ui-ux/action-discovery-and-reversibility.md)互補，不能用過去引用證據代替當下執行權限與資料版本。
## 可重現建置、內容清冊與實際發布的不同證據

同一 source commit、同一輸出檔案集合、逐 bytes 相同的封包、實際使用者收到的版本，是四個不同判斷。通用的[可重現建置指南](https://reproducible-builds.org/docs/archives/)及 [SOURCE_DATE_EPOCH](https://reproducible-builds.org/specs/source-date-epoch/)處理時戳、檔案順序、owner/mode、建置路徑等環境差異；設定此變數只對支援的建置工具有效。資源清冊的內容去重可避免壓縮封包重新排序便被當成所有素材變更，但仍應獨立驗證封包真實 digest，且不能只看 hash 清單而不查檔名唯一性、類型與執行語義。保留來源 commit 的正常 provenance 不需為使不同 commit 封包強行等值而剝除。[版本快取契約](../performance-resources/web-release-cache-consistency.md)另負責真實部署讀回、跨頁及原子版本切換；本節不以本機建置重現冒稱公開發布通過。

2027-01-03 定點原始碼：

- **Git 2.56.1** [03b41523](https://github.com/git/git/tree/03b41523c576f26ad34085378717a0c1b287470f)（[GPLv2](https://github.com/git/git/blob/03b41523c576f26ad34085378717a0c1b287470f/COPYING)）：[archive.c L511–551](https://github.com/git/git/blob/03b41523c576f26ad34085378717a0c1b287470f/archive.c#L511-L551)取 commit 時間、可由 `--mtime` 覆寫；tree 沒有 commit 資訊時取目前時間。通常以該 tree 的屬性，`--worktree-attributes` 例外。[archive-zip.c L590–650](https://github.com/git/git/blob/03b41523c576f26ad34085378717a0c1b287470f/archive-zip.c#L590-L650)ZIP 註解寫入 commit ID，並以 localtime 生成 DOS 時間；因此同 tree 或固定 `--mtime` 不保證不同 commit 的 ZIP 相同，同 commit 也需留意時區。[官方 archive](https://git-scm.com/docs/git-archive)另允許加入未追蹤檔案、export-subst 等，source tree 與真正輸出集合不能直接畫等號。
- **CPython 3.12.16**（[PSF/Python license](https://github.com/python/cpython/blob/v3.12.16/LICENSE)）[ZipInfo.from_file](https://github.com/python/cpython/blob/v3.12.16/Lib/zipfile/__init__.py#L561-L597)取實際檔案 mtime、mode；[zipapp.py L133–145](https://github.com/python/cpython/blob/v3.12.16/Lib/zipapp.py#L133-L145)有排序，但仍以 `ZipFile.write` 採來源檔案 metadata；若自行產生入口則 `writestr`。本機實際執行此版並記錄模組 SHA-256，不能將其他新版本的 SOURCE_DATE_EPOCH 支援倒推回此版本。不任意更改 archive mode：程式腳本、symlink、資料檔、靜態 HTTP 檔案具有不同的正式語義。

[隔離實驗](../../experiments/provenance-check/reproducible-artifacts.py)（`python experiments/provenance-check/reproducible-artifacts.py`，[原始結果](../../experiments/provenance-check/reproducible-artifacts-results.json)）以三個相同內容的合成檔案，真 Git 2.56.1、Python 3.12.16、zlib 1.4 實測兩次一致：

| 改變項目 | 檔名＋內容SHA-256集合 | ZIP實際bytes |
|---|---|---|
| ZipFile 僅 mtime、僅成員排列、僅 mode | 各相同 | 各不同 |
| 固定排序、顯式 UTC 時間、宣告相同 mode／壓縮參數 | 相同 | 相同 |
| zipapp 設定 SOURCE_DATE_EPOCH，但來源 mtime 差1小時 | 相同 | 不同 |
| git archive 固定 commit、dirty worktree | 相同 | 相同 |
| 同 commit，TZ=UTC 改 UTC-8 | 相同 | 不同 |
| git archive 同 tree 不同 commit，且固定 `--mtime` | 相同，成員 metadata 也相同 | 不同；commit comment 不同 |
| 固定 commit，選 `--worktree-attributes` 或 `--add-file` | 拒絕原清單等值，實際少/多檔 | 不同 |

附負向控制：ZIP 中兩個 `same.txt` 含不同內容，Python 由名稱查回只得後者，遍歷各 ZipInfo 才看見兩份；因此 build manifest 必須拒絕歧義路徑及重複成員，不能先轉唯一 key 的 map 再驗證，並處理正式用途必要的路徑安全與成員類型。本實驗未解壓任何外部封包，也未執行建置產物。單機同版本、同壓縮工具的結果只證明設計控制及反例，不是多環境工具鏈獨立重建或簽章證明。

可採最小工程契約：固定來源及生成器參數；以排序的實際檔案路徑、必要類型／mode、size＋hash 描述輸出語義；有封包分發便另存實際封包 digest、metadata／壓縮版本；有清冊驗證再確認導出集合與合法動態引用；真正上線後要以外部讀回核對該份清冊與必要實際資產，不以本機成功替代。重建 bytes 不同先辨識來歷標記／非功能 metadata 與實際內容差異，不自動認定發布遭竄改或全部功能失效；真正需要位元完全重現時才擴大獨立環境比較，省去不必要的全專案重測。

同樣的合成資料在 Python gzip 封裝中，header 的原始檔名與 mtime 可讓壓縮檔SHA變動而解壓內容不變；這是另一線實際本機 gzip 核對所得的補充。固定封裝時間只為可重建，不應冒稱真實建立/發布時間；保留來源與產物兩份契約。

最小 gzip 重現（Python 標準庫；自編資料、同環境）：

```python
from io import BytesIO
import gzip
def pack(name, t):
    output = BytesIO()
    with gzip.GzipFile(fileobj=output, mode='wb', filename=name, mtime=t, compresslevel=6) as f:
        f.write(b'v,1\n')
    return output.getvalue()
a,b = pack('a',1),pack('b',2)
assert a != b and gzip.decompress(a) == gzip.decompress(b)
assert pack('',0) == pack('',0)
```
## 閱讀註解、來源管理與研究綜合的分工

成熟研究工具的價值不在保存更多 PDF，而在從論述回到可核對來源。2027-01-03 查閱 Zotero 官方文件（現行文件、無固定版本；未執行軟體，也未複製外部文章或原碼）：

- [Library Items](https://www.zotero.org/support/kb/library_items)、[Collections and Tags](https://www.zotero.org/support/collections_and_tags/)：有書目資料的來源項目與其附件分開；同一項目可屬多個集合，不需複製同份來源。連結網頁與保存網頁快照並不等同，引用目前網頁仍須核對實際讀到的版本；保存附件必須另有適當權限。
- [PDF Reader and Note Editor](https://www.zotero.org/support/pdf_reader)、[Notes](https://www.zotero.org/support/notes)：閱讀者可把 PDF 註解帶入筆記保留引用及回到 PDF 頁面的連結；來源的子筆記和跨來源獨立筆記不同，適合分辨摘錄與綜合。外部 PDF 閱讀器不一定能開在指定頁面，從外部增刪、旋轉、重排 PDF 頁面亦可讓註解定位失效，故可追溯連結不是永遠正確的內容證明。
- [Annotations in database](https://www.zotero.org/support/kb/annotations_in_database)：Zotero 的註解保存在資料庫，而不是一般寫入整份 PDF。原附件和匯出含嵌入註解的 PDF 是不同分享產物。外部原有註解可閱讀，但不是所有軟體在所有時間都看見相同註解狀態。不可為協作便利而將未授權私人註解、評語或原文整份對外散布。

可借用的最小研究流程：同一來源使用書目識別及實際版本／取得日；個別證據記錄對應頁、段落、圖表、必要上下文及來源限制；自己的推論、反例、未解問題和跨來源綜合則依知識主題管理。一個來源可跨多個主題引用，但不複製正文。引用格式正確、頁碼可開、原稿可下載分別是三項能力，都不等於文獻支持當前結論；審查時抽查具關鍵影響的「主張→原始證據→適用條件」，來源改版只重驗受影響主張。以此補充前節的版本漂移與 [長工作流導航](../ui-ux/long-workflow-navigation.md)，避免把閱讀紀錄當正式知識正文。
