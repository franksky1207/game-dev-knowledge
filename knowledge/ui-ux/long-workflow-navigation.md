# 長任務、跨視角導覽與意圖復原

> 證據：成熟公共服務官方指引與明示使用者研究、固定版原碼、GitHub/Asana官方產品文件，以及原創真瀏覽器縮例。未以完整成熟產品實玩、真多人、真人研究或正式應用驗收。

## 先辨識工作本質，不先套用看板或步驟條

工作導覽的目標是讓使用者知道「要做什麼、做到哪、為何此刻不能到下一步、離開後去哪接續」。導覽層不該變成第二套工作／任務權威。2027-01-03查閱三種成熟產品：

| 工作形態 | 成熟案例與合理選擇 | 限制 |
|---|---|---|
| 必須循序的短程序 | 等前置完成再引導下一步；[GOV.UK question pages](https://design-system.service.gov.uk/patterns/question-pages/) 保留上一頁及已輸入內容，不讓瀏覽器返回重複單次交易 | 若工作可自由先後，強制所有步驟順序會增加重開、重查及等待。 |
| 較長交易，多任務跨數個會話、可按合法順序選擇 | [GOV.UK Complete multiple tasks](https://design-system.service.gov.uk/patterns/complete-multiple-tasks/) 先簡化服務，而非預設任務列表；用少數必要狀態，逐步加「進行中」「尚不能開始」；需要跨次則保存進度 | 不是每個工作都值得新增總覽。尚不能執行不代表要藏掉原因，也不等於需要展示整個依存圖。 |
| 大量持續工作，需不同視角掌握狀態、時程、負責人 | [GitHub Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)、[layout](https://docs.github.com/en/issues/planning-and-tracking-with-projects/customizing-views-in-your-project/changing-the-layout-of-a-view) 共享項目，在表格比較欄位、看板查看狀態、時間軸規劃日期，依任務規模選用 | 不必在所有產品都加入三種視角。拖到看板另一欄可以改正式狀態，和單純排序不同，不可將視覺配置誤當安全權威。 |
| 跨團隊/領域共享任務、有真正起動先後依存 | [Asana task types](https://help.asana.com/s/article/different-types-of-tasks) 的 multi-homing 同一項目可出現在多專案，修改反映各視角；[dependencies](https://help.asana.com/s/article/task-dependencies) 區分誰被阻擋、阻擋誰，多前置全完成後才通知一次 | 同時屬於多分組不等於多份成果、不應重複結算。部分產品需隱藏資訊或限制看見跨團隊前置，不能原樣複製所有連結。 |

GOV.UK 官方[Task list研究說明](https://design-system.service.gov.uk/components/task-list/) 記錄使用者曾將狀態標籤誤認為按鈕，已完成的強烈色塊也難以快速找未完成工作；因此新版減弱已完成視覺、讓整列成為入口。官方同時誠實列出新版整列誤觸風險與對比、文案仍需進一步真人測試。實讀固定 [govuk-frontend 62070ee7343e6b35f3cca7d8bc3524a12fa6219a](https://github.com/alphagov/govuk-frontend/tree/62070ee7343e6b35f3cca7d8bc3524a12fa6219a) 的 [task-list/template.njk L8–30](https://github.com/alphagov/govuk-frontend/blob/62070ee7343e6b35f3cca7d8bc3524a12fa6219a/packages/govuk-frontend/src/govuk/components/task-list/template.njk#L8-L30)、[MIT授權](https://github.com/alphagov/govuk-frontend/blob/62070ee7343e6b35f3cca7d8bc3524a12fa6219a/LICENSE.txt)：有href才呈現真連結，連結關聯status及hint，否則提供非連結狀態。可移植的是入口、狀態、合法性與目的之間關係，不是該政府網站的視覺樣式或一律禁用無法開始的詳情查閱。

## 四種不同狀態不應擠成同一個「進行中」

- **目標與身分**：穩定工作ID、父目標、目前內容版本。顯示名稱、所屬分組、排序及檢索結果是可變投影。同一工作出現在「我的」「待複核」「相關領域」不代表要做三次。父子目標與前置關係是不同圖：A屬於B，不代表A一定要先完成B或B可立刻啟動A。GitHub [Parent issue及Sub-issue progress](https://docs.github.com/en/issues/planning-and-tracking-with-projects/understanding-fields/about-parent-issue-and-sub-issue-progress-fields) 明確計算子項目數進度；這不等於所有任務都同時間／重量。
- **實際成果生命週期**：未開始、有合法草稿、正在提交、正式完成、正式拒絕等。成果認定由合法操作及收據，不憑進入頁面、播放動畫或樂觀顯示。未確認結果與復原見[Optimistic意圖回饋](optimistic-intent-recovery.md)。
- **當前可執行性**：前置未完成、資源不足、等待權限、不可逆狀態等可與已有未提交草稿並存；可以看詳情、原因、前往合法前置而不能做被阻擋動作。不要錯誤地丟掉草稿或把進度降為未開始。必要時只顯示使用者有權知道的限制。
- **注意力及操作位置**：正在查看、明確選定稍後繼續、追蹤／置頂、暫停、上次開啟都只是意圖與呈現，不代表已承接、完成或重新啟動。暫停導航可保留目的，移除追蹤不等於删除工作／撤消交易。

主進度顯示應清楚分母及範圍，例如「必要3/5完成、其中1等待前置」而非沒有依據的75%工時。若正式範圍增加、某項重新開啟或篩選只顯示子集，標明實際變化；不可把篩選造成列數減少誤報整體完成。可選工作、重複工作、替代分支的計數另明確約定。優先級與是否可執行不等於使用者必須採同一推薦順序。

## 接續路徑的最小契約

入口至少把「接續我先前的意圖」與「找下一個可做工作」區別：前者根據明確工作身分和可恢復狀態，後者查真正合法候選及必要條件。不要讓續行按鈕取目前篩選結果第一項、上一個列表索引或最新日期後直接當作原意圖。閱讀過某項內容也不一定就是使用者要繼續做的工作。

可保存目前合法目標ID、步驟／子節、草稿與確認版本、來源視角、篩選及閱讀位置；保存範圍以實際恢復必要性及隱私為準。回來先驗證身份、權限、前置、版本及結果狀態：

- 原工作仍可執行：回到相關步驟，保留草稿及前一視角；直接進入不表示已送出正式動作。
- 原工作仍可看但新增前置／正式結果變更：指出變更與合法下一步；不默默換另一工作、不宣稱已可提交，也不擅自再執行。
- 已完成：提示完成、允許合法查看或提供相關下一步，不能默認重做消耗。
- 已移除、無權存取或身份歧義：誠實指出不能回復，僅在取得合法身分或使用者選擇後改到新工作，不洩漏已撤權資料。

無需將全部工作圖永久顯示在主場景。日常只顯示少量目前有價值的下一步與「回到先前工作」，完整總覽提供分類、依存、未完成及其他合法選擇。不同裝置可用常駐精簡列、完整面板或單一視圖；進程權威一致，查看／篩選不改資料；若支援直接拖曳更動權威狀態，需另有等效操作及明確結果，參見[操作連續性](interaction-continuity.md)。過多同時動作不應讓主工作畫面被提示淹沒。一般產品不需單純為統一而新增大量新狀態或進度百分比。

## 代表性真瀏覽器證據

[長工作流續行縮例](../../experiments/long-workflow-resume/README.md) 為4個教材任務、3種視角及依存的原創研究，不是正式作品。390×844 Chromium實際輸入半份草稿B→回總覽→切換不顯示B的待複核視角→接續。當前可見第一項策略錯開A共2次（另測B新增前置後），需共4個額外點擊返回B；獨立身分策略始終接到B，保留原草稿；新增前置時仍能查看及讀到禁止完成原因，不當成已可執行。合法完成後在另一視角讀到同一已完成B。兩組共享同一記憶體模型而每組獨立頁面，並非跨頁持久資料、真人平均操作或GitHub/Asana產品實測。

後續產品評估應從真實使用者完整目的出發，比較初次自由安排、暫時中斷、跨裝置、篩選後返回、依存改變、重複名稱、原目標改版／移除、已完成或權限變化。記實際完成與恢復意圖、額外尋找／重複輸入步數、錯誤執行、失效下一步、畫面負擔和是否仍能自由選其他合法工作。不同工作形態應以正確度和可恢復性優先於首頁顯示項目數、固定最少點擊或表面一致性。

## 創作者的素材工作流：檢索、引用與變體不必綁定實體檔案路徑

長期工作還包含回到先前挑選的素材、比較多種變體、在不同專案重用資產。2027-01-03查閱兩種不同領域的成熟工具：

- Blender [4.3 Asset Browser](https://docs.blender.org/manual/fi/4.3/editors/asset_browser.html) 及 [資產目錄工程文件](https://developer.blender.org/docs/features/asset_system/backend/asset_catalogs/) 分離語意catalog與實體.blend所在資料夾，資產主要歸屬一個catalog，另以tags等查找。實讀 [Blender 4.3.2固定32f5fdce0a0a571a39198edf8d7b5d719bf59f2c](https://github.com/blender/blender/tree/32f5fdce0a0a571a39198edf8d7b5d719bf59f2c) 的 [asset_catalog.cc L118–176](https://github.com/blender/blender/blob/32f5fdce0a0a571a39198edf8d7b5d719bf59f2c/source/blender/asset_system/intern/asset_catalog.cc#L118-L176) 以ID查找目錄、路徑重複時按穩定順序找到代表，目錄filter考量自身及子路徑覆蓋；[L239–263](https://github.com/blender/blender/blob/32f5fdce0a0a571a39198edf8d7b5d719bf59f2c/source/blender/asset_system/intern/asset_catalog.cc#L239-L263) 重命名更新子路徑、標記未保存及失效索引，不需要替所有資產重換ID；該版也有待同步資產簡稱之TODO，不把目錄更新解讀成每份冗餘顯示文字一定已變。[L683–708](https://github.com/blender/blender/blob/32f5fdce0a0a571a39198edf8d7b5d719bf59f2c/source/blender/asset_system/intern/asset_catalog.cc#L683-L708) 由目錄路徑創建隨機UUID及適當簡稱，簡稱不是穩定身分。該源碼GPL-2.0-or-later，僅閱讀、不執行、不移植；授權詳見[COPYING](https://github.com/blender/blender/blob/32f5fdce0a0a571a39198edf8d7b5d719bf59f2c/COPYING)。
- Lightroom Classic [Catalog basics](https://helpx.adobe.com/lightroom-classic/desktop/manage-catalogs-and-files/lightroom-catalog-basics.html) 區分原圖、目錄內編輯指令及預覽；可瀏覽缺少原檔的預覽，但不等於原圖仍在線可匯出。[Collections](https://helpx.adobe.com/lightroom-classic/desktop/organize-photos-in-lightroom-classic/photo-collections.html) 與條件式Smart Collections和實體資料夾分離，甚至保存最近存取來源的各自選取（文件寫最多25個來源；非我們建議固定數）。[Photos](https://helpx.adobe.com/lightroom-classic/desktop/manage-catalogs-and-files/photos.html) 的virtual copy保存不同編輯，而非為每種色彩調整複製完整原圖。[Missing photos](https://helpx.adobe.com/lightroom-classic/desktop/manage-catalogs-and-files/locate-missing-photos.html) 說明作業系統搬移原圖會使目錄失連，提供個別或整個目錄重新連結。官方文件非原始碼或實玩。
- 引用與實體副本另有採用語意。Blender [Link & Append](https://docs.blender.org/manual/sl/4.3/files/linked_libraries/link_append.html) 以Link保留來源變更可於重載時反映，Append形成可獨立修改的副本；遺失來源可用placeholder標示及重新連結。[Unity Asset metadata 6000.7](https://docs.unity.com/en-us/engine/6000.7/manual/assets-and-media/import-assets/asset-metadata) 則以資產伴隨.meta記錄身份及匯入資訊，外部改檔名而不帶meta可能使原引用失效。不是使用者看見同名、同縮圖就能視為相同來源或允許批量修復。

將這些取捨用於長期創作工具：一個素材有「來源記錄＋版本」「內容檔案」「可搜尋的語意歸屬」「可重複使用的收藏／工作集合」「變體指令或衍生產物」「採用關係」等不同角色。不是每個產品都需要全部層級；少量資產可從簡單索引開始。素材瀏覽池同一資產跨集合展示時保持身份；將素材自收藏移除不能等同刪掉原檔或已正式引用。對需重複比較的作者，不強制為每種預覽建立一份大圖；只在確定性匯出、特殊編輯或可攜性需要時產生真實衍生。

重要的是讓作者在當下知道下一步的代價：縮圖可用但原資料不在線，能挑選而不能承諾輸出；「連結使用」是否會因來源更新而改變既有作品，「複製使用」是否獨立及如何追查來源，「固定某版本」是否有完整證據與內容能再取得。顯示下載／解碼／原檔缺失及引用版本的狀態，不任意重定向同名素材。對正式作品的已核對資產，若允許連到可變來源，後續採用／建置時仍須鎖定真實來源版本，版本變更要有受影響範圍與重新驗收；參考[產物來源追溯](../ai-engineering/artifact-provenance.md)與[版本資源權威](../performance-resources/web-release-cache-consistency.md)。一般資料夾更名和搜索分類調整則不該造成正式使用內容無關變動。

驗收情境：同素材置入兩個集合，其中一方重新分類；切換兩個資料來源各保留最近選取；原檔暫時不在線但預覽存在；同名不同來源、相同內容不同授權；原檔搬移、來源更新、固定版不可取得；虛擬變體未發行與實際衍生版；從引用回原內容／版本及從原內容找出實際使用位置。操作證據須包含實際成功採用與合法建置，不單靠圖庫瀏覽正常。以上為文件及固定原碼推導，未自行重做素材管理引擎、安裝第三方工具或測真人創作者工作。
