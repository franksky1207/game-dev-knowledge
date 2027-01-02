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

## 人類中斷實證：恢復介面位置不等於恢復工作思路

2027-01-03查閱原始人機互動研究：

- Altmann、Trafton，CogSci 2004 [Task interruption: Resumption lag and the role of cues](https://escholarship.org/uc/item/18b4r661)：其複雜資源分配任務的中斷後第一次有效動作約3.8秒，未中斷行動間距約1.9秒；中斷前提供相關情境提示可降低復原延遲。這是特定實驗數值，不是所有工作中斷成本。
- Parnin、Rugaber，Software Quality Journal 2011 [原作者全文](https://chrisparnin.me/pdf/parnin-sqj11.pdf)（DOI 10.1007/s11219-010-9104-9），分析86位程式開發者約10,000次工作片段另有414人問卷，只有約10%在中斷後不到一分鐘開始編輯，約7%編輯前不需移動看其他地方。資料來源能觀察編輯／導覽，不一定觀察到所有其他工具中的工作；作者也討論未觀察到的導航與正在進行相關工作，不應將這些統計直接算成全社會浪費時間。
- Parnin、DeLine，CHI 2010 [作者研究摘要](https://www.microsoft.com/en-us/research/publication/evaluating-cues-for-resuming-interrupted-programming-tasks/)（DOI 10.1145/1753326.1753342），371人調查及控制實驗：聚合程式符號與按時間排序的程式片段兩類自動提示，作者報告完成率為只靠筆記組的兩倍；參與者更偏好按時間排序的片段。此處依實際作者摘要，未取得可核對每組的完整原始數據，不能估算絕對成功率或將喜好等同效率。
- [Mercury，UIST 2019 原始研究全文](https://www.microsoft.com/en-us/research/wp-content/uploads/2019/07/uist2019-mercury.pdf) 以10位訪談、78人問卷及20人實驗研究程式工作跨裝置。將主工作區資料衍生為手機可處理的短查找／程式情境判斷，完成後帶回主環境；20人研究有17人喜歡此方向、平均每人17個微任務，每項74秒，亦有資料不相關、案例過簡單重複、手機讀程式困難的負面回饋。作者明示實驗室、單一大型企業專業開發者、未與其他手機工作方式對照、長期實境未驗，且指出碎片時間工作可能侵占休息。這些研究沒有要求所有桌機功能縮到手機、沒有要求每人都在零碎空檔工作，也不能拿74秒替使用者制定配額。

可轉化的設計取捨：在安全中斷之前提供輕量自然checkpoint（目前目標、已完成而非只看過的結果、下一個待決定項、必要內容定位），不把整套操作錄影、完整私人草稿或所有活動記錄當成復原資料；在接續時提供當前真值與近期有意義變更，而不只開最近文件／返回畫面。長期跨裝置工作可把同一權威的必要檢視、比較、短暫確認或記下想法留在適合手機的界面，精密構圖、大量資料整理、多視窗研究等仍允許回桌機，不必強制行動端具與桌機完全相同布局。復原提示與短任務都是可選擇的幫助；不能擅自通知使用者每個可用空檔、以AI猜測的目標重新啟動不可逆操作或把預覽變成正式修改。

驗收時除機械路徑及資料狀態，另外量測從看見接續入口到第一次真正合法有效行動的時間、需重查來源／重讀說明／重輸入次數及錯誤行動。這些是可啟用後續真人研究的指標，不是以自動化暫停／點擊時間冒稱心理恢復。若玩家刻意暫停、工作者休息、目標已取消或沒有有效可做工作，系統應讓其安然離開，不以任務提示製造持續工作壓力。

### 成熟工作環境：可收回的任務聚焦，而非永遠隱藏不常用資料

Eclipse [Mylyn Task-Focused Interface](https://help.eclipse.org/latest/topic/org.eclipse.mylyn.help.ui/Mylyn/User_Guide/Task-Focused-Interface.html) 及 [FAQ](https://help.eclipse.org/latest/topic/org.eclipse.mylyn.help.ui/Mylyn/FAQ/FAQ.html) 把工作身分對應到task context，依實際編輯及瀏覽投影相關資訊，使用者仍可關閉聚焦或明確加入新的資源。2027-01-03實讀其已封存分庫固定 [60c11bdaa6452a016574cae870f8b4464614bbd7](https://github.com/eclipse-mylyn/org.eclipse.mylyn.context/tree/60c11bdaa6452a016574cae870f8b4464614bbd7)（[EPL-2.0授權](https://github.com/eclipse-mylyn/org.eclipse.mylyn.context/blob/60c11bdaa6452a016574cae870f8b4464614bbd7/LICENSE)；現行專案已合併到新儲存庫，此證據不代表最新所有行為）：

- [InteractionContextManager.java L159–194](https://github.com/eclipse-mylyn/org.eclipse.mylyn.context/blob/60c11bdaa6452a016574cae870f8b4464614bbd7/org.eclipse.mylyn.context.core/src/org/eclipse/mylyn/internal/context/core/InteractionContextManager.java#L159-L194) 啟動前按handle讀載入或既有context，生命週期通知；[L430–467](https://github.com/eclipse-mylyn/org.eclipse.mylyn.context/blob/60c11bdaa6452a016574cae870f8b4464614bbd7/org.eclipse.mylyn.context.core/src/org/eclipse/mylyn/internal/context/core/InteractionContextManager.java#L430-L467) 停用時先保存、從active context移除、暫停捕捉及通知。工作環境被切換不等於原任務完成。
- [DegreeOfInterest.java L91–160](https://github.com/eclipse-mylyn/org.eclipse.mylyn.context/blob/60c11bdaa6452a016574cae870f8b4464614bbd7/org.eclipse.mylyn.context.core/src/org/eclipse/mylyn/internal/context/core/DegreeOfInterest.java#L91-L160) 對編輯、選取、命令、明確調整、預測與傳播分開計算，既有操作分數加權、扣除activity decay，而非只算最近使用時間；decay使用context中的使用者事件數與創建事件數差。用途是使用者工作相關度投影，並非資料授權或任務優先級驗證。沒有執行該程式，也不移植原權重公式。
- [Task editor文件](https://help.eclipse.org/latest/topic/org.eclipse.mylyn.help.ui/Mylyn/User_Guide/Task-Editor.html) 含選擇性附上task context供他人查閱；[FAQ Task-Focused UI](https://help.eclipse.org/latest/topic/org.eclipse.mylyn.help.ui/Mylyn/FAQ/Task-Focused-UI.html) 明示可將私人內容移除後再分享、且長工作中Active Search仍有調整問題。聚焦／恢復是本機援助，不自動承諾分享或傳送工作上下文。

對複雜作者工具、遊戲任務管理或研究工作區，可借鏡「經常使用／最近操作／使用者明確保留／系統關聯推薦」不同訊號，而非首頁以單一分數排序所有功能。只有需要時提供依目前任務聚焦的可撤回視角；完整探索與未見過資源仍有自然入口，保留人工固定重要資源。頻繁查看並不代表重要，低頻但關鍵規範、尚未處理的合法前置不能僅靠熱度被藏掉；切換閒時或離開多日也不應單憑牆鐘消除仍有效的工作目的。關聯推薦顯示為建議，依權限／版本重新檢查，明確追蹤與業務完成保持獨立。若記錄行為以改善個人復原，只保存必要的本地身分與動作語意；分享、同步、傳出工作內容及自動通知需明確允許，不能以任務推薦為由擴張資料用途。先以簡單可預期的選取及檢索驗證價值，再決定是否值得引入複雜分數，不因歷史研究工具具完整模型就全部照搬。

## 智能建議的出現時機、可拒絕與採用粒度

智能輔助應提高使用者完成工作的能力，不只是建議更多、接受率更高。2027-01-03查閱 [Amershi等 CHI 2019 HAX](https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/)（研究將既有設計準則整理後由49位設計從業者對20種AI產品評估；不是所有產品的真實效率證明），以及 [後續HAX Toolkit](https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/)。適用於創作、文字修訂、研究建議及遊戲／應用中的智慧引導：先使能力、限制、何時出現有預期；當系統判斷不佳時容易叫出、忽略、局部拒絕、修正；長期的偏好學習可回退及關閉，不能把每次短暫採納解釋為永久同意或履行結果。

對高風險決策，更多解釋本身未必降低過度依賴。[Buçinca等 CSCW 2021 原始實驗](https://iis.seas.harvard.edu/papers/2021/bucinca21trust.pdf)（DOI 10.1145/3449287，199人，六組條件）在選擇食物替換的特定決策任務，使用可控制錯誤分布的模擬AI，比較無AI、即時解釋／不確定提示、主動索取建議、先自己選再看AI及等待方案。較要求先思考的條件降低錯誤時盲採AI的傾向，仍未消除過度依賴，且更有效的干預評價反而較低，也對認知動機較高的參與者較有利。研究並未驗證所有生成式AI／教材／工程決策，不能將加入固定等待或增加確認次數當通用安全方案；尤其不要捏造「正在運算」訊息來延遲使用者。真正高價值的人工判斷應聚焦來源與有意義的不一致，並降低低價值摩擦。

成熟編輯器可供更細取捨。讀取 [GitHub Copilot 產品責任說明](https://docs.github.com/en/copilot/responsible-use/inline-suggestions) 與 [IDE建議操作](https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/copilot-for-common-tasks/get-ide-code-suggestions)：建議可整段、部分採用、拒絕或繼續正常輸入。實讀 [VS Code固定3d82c900](https://github.com/microsoft/vscode/tree/3d82c900b387d9694f7bdc6ebda7218fb334b910) MIT的 [inlineCompletionsSource.ts L213–235、L380–396](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/editor/contrib/inlineCompletions/browser/model/inlineCompletionsSource.ts#L380-L396) 在非同步建議前後檢查取消、document version與生命週期，舊文件建議不能當作目前有效；[inlineCompletionsModel.ts L510–521](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/editor/contrib/inlineCompletions/browser/model/inlineCompletionsModel.ts#L510-L521) 區別explicit reject與自動停止及清除來源；[L1020–1085](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/editor/contrib/inlineCompletions/browser/model/inlineCompletionsModel.ts#L1020-L1085) 逐字／逐行採用使用語言配置或行分隔；實際該方法在特殊snippet無法部分採用時退回完整accept。本段只核對固定實碼，不宣稱實際UI總會讓使用者誤採或所有建議 provider皆如此。對自研機制的引申是：若某候選無法安全拆分，要清楚標示／提供完整預覽及相應採用方式，不把「接受一部分」暗中擴張為整組正式變更。沒有執行套件、不宣稱Copilot生成品質。

實用決策：

- 低風險、自主可逆、正在輸入的補全可隨情境出現，清楚區分ghost preview及正式文本；保留原輸入、快速拒絕、略過或局部採用。使用者繼續正常操作不等於接受。
- 影響多人、正式權威或大範圍資料的建議，在確認前呈現真正變更範圍、來源版本、可檢查證據與失敗代價；需要獨立判斷時才提供先選自身看法再比較、明確差異複核或從原始證據核對。不以額外重複確認取代真實一致性驗證。
- 非同步生成期間允許使用者繼續其他可安全工作；舊候選保留為僅供參考或取消，不自動投影成當前建議；局部採用後剩餘候選重新驗證，正式變更仍遵守[可逆與選擇性校正](action-discovery-and-reversibility.md)及[來源證據](../ai-engineering/artifact-provenance.md)。
- 接受率、速度與滿意度不足以證明幫助有效。應測正確建議被採納、錯誤建議被拒絕／修正、部分採用是否維持資料合法、需求原目標完成、額外查證及修復時間、拒絕後是否能自然續行；使用自動化能驗證變更與時序，不替代具有真正領域任務的人類評估。模型置信／拒答與校準仍是另一研究問題。

## 大量選擇並非原罪：區分探索與決策的阻力

2027-01-03查閱兩份原始統合分析。[Scheibehenne、Greifeneder、Todd (2010)](https://scheibehenne.de/ScheibehenneGreifenederTodd2010.pdf) 納入50個發表與未發表實驗的63種條件、5,036人，平均選擇過載效應接近零、研究間差異很大，故「越少選項越好」不是可直接採用的法則。[Chernev、Böckenholt、Goodman (2015)](https://chernev.com/wp-content/uploads/2017/02/ChoiceOverload_JCP_2015.pdf) 分析99個觀察、53研究／21篇文章、7,202人，支持決策難度、選擇組合複雜性、不確定偏好及省力目標等因素影響過載；納入這些調節因素時可見選項規模影響。此為消費決策研究，不能據此預定任何遊戲清單的最佳選項數、壓縮所有探索自由或將留存當品質。兩項研究的平均效應差異有其選取研究與調節模型背景，不把較新的結論機械否定前者。

對素材、任務、技能、教材與複雜工具：

- 目標明確、已熟悉選項時，保留快速直達與完整清單，不一定需要逐層篩選或推薦。
- 目標尚未成形、選項差異多時，提供能理解的分面類別與可比較特徵、可改變的篩選及目前合法下一步；減少同時需要理解的屬性，而非直接刪除選項。
- 探索本身有價值時，延伸與偶遇不同內容不一定是浪費時間；要快速完成已知目標時，反覆閱讀同資料和返回查找才是明顯摩擦。應依使用者任務評估，不以停留較久一律判定差。

原始實證 [Yee等 CHI 2003，Faceted Metadata for Image Search and Browsing](https://flamenco.berkeley.edu/papers/flamenco03.pdf) 以32位藝術史學生、約35,000張藝術圖比較分面瀏覽與基準關鍵字搜尋，整體偏好分面約九成、感覺更了解集合；但單一已知概念「玫瑰」兩組偏好15/16幾乎各半。分面在較複雜題目較受青睞，**沒有更快**：兩個指定任務平均約12分06秒／9分 vs 9分30秒／7分45秒，研究者也說分面查詢較慢且5/32次測試有系統故障重啟。這是歷史介面、特定受試者與資料集，不直接證明現代行動圖庫；它支持同時測探索收穫、查找正確性、步驟及效能，不只看完成秒數或卡片數量。

分面至少要讓使用者清楚知道「目前選了什麼、仍有何可選、怎樣回到較寬集合」。例如資料有三個合法素材：水彩/城市、油畫/城市、水彩/森林；已選城市且水彩，目前一項。若同一材質分面允許OR，則材質顯示候選「油畫1」應依城市條件而保留、點入後有兩種材質；若將目前水彩條件也套在候選計數，油畫會錯顯0，使使用者無法擴大查找。相反地，跨類型條件若是AND不能用集合總量假裝兩類已符合。這是三筆自行推導的邏輯例，不是引擎量測。低頻未分類、特殊標籤及空集合應可查，明示篩選原因、一鍵合理清除或回訪前一合法結果，不要回傳未授權內容。顯示數字須指明是同分面可新增結果、替換該分面結果或目前已篩結果，以免不同OR/AND操作造成誤解。檢索正規化與查詢問題應參照[文字檢索](../information-retrieval/lexical-retrieval.md)。

品質驗收用相同素材及使用者目標比較關鍵字、分面與合適的直接選擇入口：簡單已知概念、複合屬性、尚未形成偏好的探索、回到之前篩選、0結果及正確解除一個條件。人類實測方可確認知識發現、偏好、認知負擔；機器可先查實際合法命中、候選數、順序保存及渲染速度。避免光因使用者選擇比較多次就宣稱遊戲更有自主性，也不因縮小清單就宣稱更直觀。

### 回到清單：像素位置與工作對象位置是兩份不同證據

瀏覽器的歷史返回、SPA內容切換、同一工作來源再次開啟及畫面中臨時版面改變不是完全相同情境。2027-01-03 查閱 [HTML Standard history](https://html.spec.whatwg.org/multipage/browsing-the-web.html)、[CSS Scroll Anchoring](https://www.w3.org/TR/css-scroll-anchoring/) 與 [React Router ScrollRestoration官方](https://reactrouter.com/api/components/ScrollRestoration)。後者預設使用唯一location.key存捲動而可另選pathname，意味多次同path不同篩選或項目位置是否應共用需由產品決定；同一path不能直接視為同一工作。實讀固定 [React Router 30e51948fba1cbb78ea9f0744b2b439b046e8707 的 lib.tsx L3028–3209](https://github.com/remix-run/react-router/blob/30e51948fba1cbb78ea9f0744b2b439b046e8707/packages/react-router/lib/dom/lib.tsx#L3028-L3209)（[MIT](https://github.com/remix-run/react-router/blob/30e51948fba1cbb78ea9f0744b2b439b046e8707/LICENSE.md)）設定manual管理history、按key保存/讀回垂直位置，數值復原scrollTo，另有hash定位以及限制不必要reset的分支。這是成熟框架的預設契約，非任意內容變動之後語意位置保持的保證。原生 scroll anchoring 對目前還在畫面上的布局位移有價值，不等於離開後重建內容一定回到原對象。

[實際History API返回隔離測試](../../experiments/semantic-scroll-restoration/README.md)：390×844、844×390，兩組手動scrollRestoration，真進入item-20詳情、列表卸載，離開期間前方插入7列再按history.back。絕對位置組原1138px完全一致但第一整列變item-13，短橫item-20不見；身份組用合法item-20及相對容器偏移將其回到40px（原41，誤差1）。若item-20刪除，原版沒有提示，新版明示已移除且定位合法下一項item-21，並不替代原意圖或自動開始。兩視口／兩方法／兩種狀態8項斷言通過，實圖驗證。未實測UA auto、React Router執行、虛擬化列表、不同篩選、瀏覽器恢復焦點或真正多人狀態。

設計上可優先保留視角identity、篩選、合法工作ID、相對閱讀偏移等，在內容版本與結構相同時使用原生／框架像素位置已足夠。不必把每一個可捲頁複雜化。動態工作清單、圖庫或長文有前方新增／重排／尺寸變動時，再以相符語意錨點及合法附近目標復原；找不到原對象而有鄰近項目，必須說明狀態、不可當成原選擇。若原本是查看、不是正在編輯，不自行開啟輸入焦點；若使用者已重新捲動或切換，放棄晚到的復原，避免跳回過期位置。初次新導航、刻意返回不同視角、來回歷史及刷新時的產品需求應分別裁決。

## 跨人交接、審查與版本復原的介面：讀到一份變更不等於批准或正式採用

創作及研究的多人交接不只需要版本控制，也要讓接手者知道檢查的是什麼版本、經手者能做何事、實際變更有沒有生效，以及不完整時如何保住已完成工作。2027-01-03查閱成熟產品官方文件（未執行這些付費／協作產品，非其原碼證據）：

- Figma [Review branch changes](https://help.figma.com/hc/en-us/articles/5693123873687-Review-branch-changes) 用按頁面與物件的新增／刪除／修改列表、前後並列與疊合／縮放協助視覺複核；[Request branch review](https://help.figma.com/hc/en-us/articles/5691414603543-Request-a-branch-review) 區別提出修改、批准及已正式合併，即使審查者批准仍可能沒有主檔編輯權限。這是隔離修改與正式納入的設計案例，不是建議所有軟體專案都建立Git分支。
- Figma [Get updates from main files](https://help.figma.com/hc/en-us/articles/5665728006423-Get-updates-from-main-files) 實際限制是一般主檔更新整組接收，不能任選其中某個主檔更新；有衝突才逐個比較並選主檔或修改版。更新預覽只顯示最新版本，而合併複核可以做前後比較。文案應明示「接收全部更新」或「採用所選調整」真正作用範圍，不能因兩個介面都有漂亮比較圖就把它們當成同一種選擇權。
- Figma [Incomplete merges or updates](https://help.figma.com/hc/en-us/articles/5691750511383-Incomplete-merges-or-updates) 公開文件描述三種實際故障型別：主檔更新未完造成舊衝突仍需處理、修改已進主檔但工作分支未關閉、只部分修改進入主檔。這說明「修改已生效」和「工作流程關閉／封存」不必然同時完成。官方建議對確定全部已合併但未關閉者可封存；不完整時有復原檢查點再重試等方式，且警告復原整個主檔會影響所有協作者及後續變更。不是介面有Undo就能保證只取消本次成果。
- [Penpot Workspace Basics](https://help.penpot.app/user-guide/designing/workspace-basics/) 有歷史預覽、退出或復原的區別，主檔復原時開檔協作者可見通知與失去之後變更；[Google Docs版本歷史](https://support.google.com/docs/answer/190843) 支援具名版本及舊版副本，並特別提醒Sheets的歷史復原會清空此前的逐格編輯歷史，若需要追溯時可先做適當副本。不能把所有「復原」都描述為無副作用、永久可再復原。
- Figma [View file version history](https://help.figma.com/hc/en-us/articles/360038006754-View-a-file-s-version-history) 分辨通用檔案連結顯示最新版與歷史快照查閱權限。交付明確視圖、已核對版本及真正證據連結有不同用途，不能將主檔「最新」網址當固定研究證據；真實歷史的權限與保留限制需明示。

由此提煉人機／多人交接的最小資訊：**引用版本與範圍、作業真值、待決定項、採用權責及合法恢復路徑**。接手者不需重讀所有操作歷史，而能看到具體已變更物件及其前後，必要時回共同基準及原因；若有未裁決或新變更，只確認相關項目，不擅自把先前批准延伸到新版本。審核通過不代表已提交，已提交也不代表後續發布、封存或告知已完成；需要更新可見狀態的流程應對這些事實分開投影。錯誤或中斷後先查證真實提交範圍，再選擇合法續行、重新審查或具針對性補償。復原整份共同資料是高影響操作，須明示被覆蓋的後續／他人變更並經適當授權；優先保留當前成果與提供安全可檢查修訂，而非用歷史位置覆蓋全部。資料層另參見[選擇性復原及三方校正](action-discovery-and-reversibility.md)及[未知提交狀態](optimistic-intent-recovery.md)。

交付驗收不只比較正常的「批准→採用」：測批准後主檔變更、無權實作的複核者、舊建議仍顯示但不再合法、資料已更新而通知／封存失敗、部分變更落地、他人後續修改、歷史資料不可取得，以及查看舊版與回復舊版的不同後果。可由正式事件收據、真實版本與畫面互驗，不能以介面已顯示完成或某個綠色檢查取代來源讀回。這是工作流推導而非要求所有簡單工具新增重型審核程序；個人低風險草稿可維持直接修改與容易撤回。
