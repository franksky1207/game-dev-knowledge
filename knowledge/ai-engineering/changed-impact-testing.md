# 變更影響與回歸選擇：證據完整才可少跑

大型開發專案不需要每次純文字或局部美術修改重跑已結案的全量流程。另一方面，單靠檔名或「以前跑過」跳過共用底層測試，可能漏掉資料、動態資源、執行條件等實際相依。目標是有理由地選出受影響驗收，並維持可追溯的未驗證範圍，不以測試數或跑完比率衡量品質。

## 區分選擇、優先與再驗證

1. **選擇（selection）** 運用正確且完整的依賴圖找出確實可能受到變更影響的測試。未知則擴大，不以所得集合小視為成功。共用規格、編譯設定、鎖檔、權威資料、資源發行與入口變更應列明其下游範圍。版本、環境、測試依賴也納入圖。
2. **排序（prioritization）** 若仍有數百個受影響測試，先做高風險、快速的核心不變條件，再依影響與成本排序其他項；尚未執行項保留為未驗。風險排名或歷史通過率不是證明沒有影響。
3. **證據再用** 只在實際測試棧、相依資料、資源及允許的環境前提未改變時引用舊驗收。例如測試版 CSS 純文字校正不必重跑完全不相依的數學模擬，反之資源套件／共用交易更動通常需要代表性端到端流程。可使用[產物追溯](artifact-provenance.md)固定來源，另以[變體及獨立答案](oracle-quality.md)測檢查本身能否抓錯。

## 真實來源與架構取捨

2027-01-03 實際唯讀查閱：

- [Bazel Query guide](https://bazel.build/query/guide) 的 rdeps 在明確 universe 內列出反向依賴，可將目標展開至 test suite，另可查來源與 generated file、buildfiles 及工具鏈。這是對已知圖查詢，不會憑空發現漏宣告的外部 I/O、功能旗標或服務。未執行 Bazel，官方文件為可更新頁；Bazel 專案本身採 Apache-2.0，使用時應另固定實際工具版本。
- [Jest 30.0 CLI](https://jestjs.io/docs/30.0/cli) 的 findRelatedTests 與 onlyChanged 可減少重跑，官方明確限制 onlyChanged 依賴靜態依賴圖；動態 require 是反例。未安裝或執行 Jest。文檔版本已固定為 30.0 路徑，Jest 專案 MIT，文檔只摘要。
- [Assessing Transition-based Test Selection Algorithms at Google](https://research.google/pubs/assessing-transition-based-test-selection-algorithms-at-google/)（ICSE 2019，官方摘要）比較五種過往測試結果變化的排序策略，作者指出最近結果歷史並非預期般有用，還需處理 flaky 與資料取得。
- [Regression Test Selection at Scale](https://research.google/pubs/regression-test-selection-at-scale-2/)（2026 官方論文摘要）以 hybrid call graph 和預測模型排序巨大共享函式庫下游測試；10 個函式庫平均 22 萬測試，固定 2,000 預算（作者報 0.9% 執行成本）能抓到 40% 有回歸的提交。這顯示巨大成本節省伴隨未抓到的提交，不是安全的完整選擇上限；評分模型不可代替明確受影響範圍。僅查實際作者官方摘要，未重跑或外推。

### 實碼深化：Jest 的反向圖查詢不等於全域動態追蹤

同日核對 Jest main [7aab4f6](https://github.com/jestjs/jest/tree/7aab4f669038fdf1440d7faad3efc91968e5ab12)（jest/package.json 30.5.2，[MIT LICENSE](https://github.com/jestjs/jest/blob/7aab4f669038fdf1440d7faad3efc91968e5ab12/LICENSE)已讀），與前述 30.0 文檔分開版本。

- [jest-changed-files git adapter](https://github.com/jestjs/jest/blob/7aab4f669038fdf1440d7faad3efc91968e5ab12/packages/jest-changed-files/src/git.ts#L25-L95)依旗標以 git show last commit，或合併共同祖先以後 committed、staged、unstaged／untracked 路徑。基準 SHA 的選擇差異是真實範圍問題，不能把所有模式結果當相同「本次變更」。
- [jest-resolve-dependencies](https://github.com/jestjs/jest/blob/7aab4f669038fdf1440d7faad3efc91968e5ab12/packages/jest-resolve-dependencies/src/index.ts#L105-L174)從目前 haste FS 取得存在的變更路徑；snapshot 路徑轉回對應 test，逐層沿反向依賴用 visited 防重複，篩出符合 test 判斷者。這段函式會跳過目前 haste FS 不存在的 path；不能由這部分推論 Jest 整個 CLI 在所有移除情境一定漏測，但顯示只查新圖可能看不到舊路徑依賴。系統自行做變更選擇時尤其要保存舊圖、舊路徑及新圖的聯集，並標記新舊 reference ambiguity。
- [SearchSource.findRelatedTests](https://github.com/jestjs/jest/blob/7aab4f669038fdf1440d7faad3efc91968e5ab12/packages/jest-core/src/SearchSource.ts#L179-L233)真正轉呼叫 inverse resolver；要求 coverage 時也由同一 mapping 得出相對應 coverage 收集路徑。不是以外部所有檔案 I/O、目錄列舉、網路、環境變數為完整可追溯圖。

未運行此版本工具，不為 Jest 宣稱新缺陷。實際改造原則是依工具能力擴充自己的正式資料／資源契約與變更基準，不任意安裝另一套大型依賴圖。

## 關鍵缺口：負相依、集合相依與配置宇宙

記錄依賴時不能只有已成功載入的檔案：

- **正相依**：實際讀到的檔案／資料版本。
- **負相依**：查找不存在的可選檔案、feature flag、預設路徑 fallback；若後來新增，舊結果可能失效。
- **集合相依**：曾列舉某目錄、過濾前綴、資料庫條件結果集合；新增或移除成員可能改變結果，即使當時沒有一個正相依文件被改。
- **配置及選擇規則**：模組、功能旗標、資源名稱產生式、相對路徑、平台條件、DB schema 及工具鏈。舊執行只反映當時實際走到的分支，不代表未走分支不存在。在新配置啟用、前綴變更、無完整圖證據時擴大定點及端到端測試；版本新增／刪除／重新命名均以舊、新依賴聯集判斷受影響候選。

[隔離實驗](../../experiments/impact-selection/README.md)實際執行 6 個讀取小檔案的產品函式，12 種檔案變化，每次全量重跑建立實際觀測差異；對比三種手動選擇器。8 個測試×變更結果確有改變：

| 方法 | 選擇數（72 次全量為上限） | 漏掉的改變結果 | 保守多選 |
|---|---:|---:|---:|
| 靜態宣告（刻意缺漏動態檔） | 3 | 5 | 0 |
| 靜態加已成功讀取的 trace | 5 | 3 | 0 |
| 補上缺檔、目錄列舉及未知 build 配置擴大 | 15 | 0 | 7 |
| 全量 | 72 | 0 | 64 |

新增之前不存在的季節旗標、目錄新成員、目錄圖檔改名是成功讀取 trace 仍失敗的三個案例。保守選擇因未知建置設定擴大及讀取內容未影響名稱列表而多選七次。這僅計執行數，不量測時間或正式產品回歸；所有輸入、相依、變更由研究者設計，不證明一般程式安全選擇器。相同輸出不代表測到未被檢查的語意。主動量測代表性未知變更、定期以完整驗收結果比對「漏掉的實際轉變」，是發現選擇器漏洞的一種手段。

第二個小 fixture 保持正向 file trace 不變，另變更傳入的版型 context（desktop／mobile）。四種實際檔案讀取：context-only、舊活動檔編輯、未活動檔編輯、context與新活動檔同時變更，共有三個輸出確實變更；成功讀取舊 trace 只抓到一個，兩個漏測；另比較 context key 後三個全抓到，不選未活動且 context 不變的檔案。此不是修改真實 OS 環境變數，context 是由 fixture 傳入以保留測試隔離；但能具體展示無檔案改動的執行配置也會使先前的依賴假設失效。相同 manifest hash 若代表不同解析策略、工具版本或執行模式，也不應直接沿用舊證據。

## 工作者適用流程

- 記錄實際修改範圍（含動態引用、資料、產物和規格改變）、舊證據版本、保守的候選測試及落選理由。在每次選擇器執行報告中，未選擇及未執行均不可當成通過。
- 文件整理只做路徑、引用、規格矛盾檢查；若改動實際被程式解析的文件則可能涉及執行期契約。
- 共用底層改動需優先驗查交易、活動生命週期、多頁、異常恢復、資源與狀態等權威；再做各受影響種類的代表合法流程，而非純 DOM 或每種內容全量重跑。對高風險疑點不能依成本苟且選擇；無能力安全確認則保存已證據、明示限制。
- 測試重試若成功，先保留第一個失敗、環境、版本及排程，不把重試洗成 100% 綠；可另釐清 flake 與確定性失敗，勿用任意擴大重跑代替根因診斷。

### 重試不是根因修正：真瀏覽器測試與統計界線

失敗只發生一部分時序，不必然是測試問題；也可能是產品遲到回呼、持久化、競爭或無效的測試前提。先固定輸入、版本及錯誤時刻，分開測試環境污染、合理順序不同、真的產品權威被污染。採合法的可觀測狀態作等待契約（例如有效交易的讀回、控件確實可操作），以明確 barrier／故障點重現；避免無理由加長 sleep、純 DOM presence 或在 retry 中重設正式玩家資料掩蓋產品問題。

[Playwright retries](https://playwright.dev/docs/test-retries)、[trace 選項](https://playwright.dev/docs/api/class-testoptions) 及 [pytest 8.2 flaky tests](https://docs.pytest.org/en/8.2.x/explanation/flaky.html)（2027-01-03 官方文件）說明重試可能另起 worker／browser、測試隔離及留存失敗軌跡；重試後通過標示 flaky 而不是等同首輪通過。若只錄 first retry 就可能失去初次真失敗證據，需依實際版本使用保存失敗的 trace 模式。Google [Flake Aware Culprit Finding](https://research.google/pubs/flake-aware-culprit-finding/)（ICST 2023，官方摘要，13,000+ test breakages）研究將先驗與 noisy binary search 融合，降低非決定性干擾定位錯誤提交的成本；本庫未執行其演算法、未重現大樣本。

[原創 Browser fixture](../../experiments/flake-diagnosis/README.md)實際 Playwright 1.62.1、Chromium 151.0.7922.34，以 route 攔截自建 HTML，不連外部站台。明確控制 ready barrier：初始「送出」已 visible 但 disabled、狀態載入中；完成 barrier 後 visible、enabled、狀態完成。重載同 BrowserContext 仍保存 toy localStorage；獨立 context 才回到空白。兩個具體反例說明「已顯示」不是已可操作、測試乾淨 session 也不可取代真實重載驗收。初次 harness 因自建 HTML 回覆未指定 UTF-8，繁中 locator 找不到而逾時；補 charset/meta 後同 fixture 通過。此為測試頁編碼錯，不是產品或 Playwright 缺陷，保留第一個失敗原因，不以重跑掩蓋。

再以現有安裝的 Playwright 1.62.1 真 Test Runner（不需另起瀏覽器）運行四個原創測例，配置 workers=1、retries=2、JSON reporter。實讀本機 lib/runner/index.js（內容 SHA-256 6dcf135a144b0f243848128bb68e0a25898b8ad764a34326f36ab45d9a9e1685），_onDone 在非不可重試失敗候選依 retries+1 上限及 immediate/isolated 策略安排剩餘工作，run payload 帶 retry=既有結果數；實際讀來源和運行版本相同，不將現行官方最新版文檔套至本機未支援的策略。[實際 reporter 結果](../../experiments/flake-diagnosis/retry-results.json)：stable=expected 1次／worker0，first-failure-then-pass=flaky 2次／worker0、1，always-fail=unexpected 3次／worker1、2、3，not-executed=skipped／worker−1，exit=1。此為 fixture 明確依 retry index 製造的失敗，非隨機 flake 實測；確實證明報告保留首敗、後續成功與跳過、重啟 worker 不是同一環境。消費測試報告時保留每次 status、attempt、版本及實際失敗原因，不只取最後 result 或用綠色任務數當覆蓋。

統計上若每次獨立同條件出現缺陷機率 q，n 次只要任一通過便綠燈的機率是 1−q^n。當 q=20%、2 次 retry（總3次）時，報綠機率竟 99.2%；若三次都跑且查任何一次失敗，三次全過機率僅 51.2%。反之連續 n 次無故障，單側 95% 故障率上界（理想 iid 假設）為 1−0.05^(1/n)，試10次仍約25.89%、30次約9.50%、100次約2.95%。真實測試之間可能共享環境、資料、熱快取或負載，無法假定獨立；不同裝置亦不能混成同一母體。這些是精確算式示例，不是測得的產品 flake rate 或要求固定 n。優先用高辨識力定點排程、不同隔離環境及已觀察失敗軌跡驗收，避免無意義重跑。
