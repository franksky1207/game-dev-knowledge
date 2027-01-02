# 狀態式互動敘事、可擴充內容與全路徑驗證

## 從「畫故事樹」改成表達選擇真正造成的變化

線性故事適合作者控制情緒、節奏及必須看到的內容；分支後重合可以維持創作成本；需要世界反覆探索、長期關係或多重目標時，可把內容切成由條件、可選行動及持久結果控制的故事單元（storylet）。獨立單元不是沒有構圖、隨機拼接就算敘事。可將重要事件組成作者設計的因果節點，環境與重複對話依世界狀態自由插入，避免每個選擇都必須撰寫完整平行分支。代價是狀態空間及條件耦合更大，設計需要追蹤「何時可選、為何可選、之後可能發生甚麼」。

- **故事作者層**定義可編輯的節點、單元ID、角色、語音／場景資產、條件、選項、前後結果及結局意圖；同一文字在不同情境可重用譯文與資產，但不是同一個狀態轉移。
- **規則層**讀已存在的權威狀態並判斷可選單元，區別玩家看得到的選項和引擎內部真正可執行條件。選取時再次確認當前狀態、合法結果及原子提交；分離選項序號、持久ID、持久成果及外部副作用，避免重繪或排序後誤選另一條路。
- **呈現層**使用[舞台資料及演出生命週期](stage-data.md)，可用相同狀態投影多語文字、AVG、圖像提示、世界事件。跳過閱讀、返回、功能窗切換及載入失敗不應無意重播持久成果。
- **驗收層**分開結構合法、可達性、所有選擇後都有後續道路、反覆／離線恢復一致性、故事趣味、作者成本與真人理解。測試不能替代文學和情緒品質。

## 成熟架構原理與實際原碼

2027-01-02 查閱。只閱讀公開原始資料、不執行外部引擎或搬入故事。

- Failbetter Games 開發者原始文章 [StoryNexus Developer Diary #2](https://www.failbettergames.com/news/storynexus-developer-diary-2-fewer-spreadsheets-less-swearing)、[Echo Bazaar Narrative Structures II](https://www.failbettergames.com/news/echo-bazaar-narrative-structures-part-two)：故事單元以世界品質值控制出現，選擇改變品質值使其他內容可用；團隊共同約定品質狀態意義及更新界線，讓內容作者可以逐步擴充，而非堆疊無法維護的巨樹。這是作者經驗，不證明所有情節應採故事單元、隨機抽卡或付費，也不能將作品內文／圖像視為可自由重用。
- [inkle/ink 固定快照4011b8c](https://github.com/inkle/ink/tree/4011b8c0a01828c61dd2331613c1038a3a5f294b)（MIT，[LICENSE](https://github.com/inkle/ink/blob/4011b8c0a01828c61dd2331613c1038a3a5f294b/LICENSE.txt)）的 [ArchitectureAndDevOverview](https://github.com/inkle/ink/blob/4011b8c0a01828c61dd2331613c1038a3a5f294b/Documentation/ArchitectureAndDevOverview.md)將來源語言解析、編譯及runtime內容容器分離； [StoryState.cs](https://github.com/inkle/ink/blob/4011b8c0a01828c61dd2331613c1038a3a5f294b/ink-engine-runtime/StoryState.cs)保存多flow、目前flow、變數、evaluation stack、visit／turn、storySeed與previousRandom等，格式版本10、最低相容8； [Story.cs](https://github.com/inkle/ink/blob/4011b8c0a01828c61dd2331613c1038a3a5f294b/ink-engine-runtime/Story.cs)內容格式21，選擇會恢復產生該選擇時的執行緒callstack後跳至target path。這支持保存當前語意狀態而不只是對話第幾行；引擎格式相容不保證任意改作者內容後的舊路徑仍有效。原碼之背景儲存patch亦顯示持續運行狀態與儲存快照需隔離。未測ink自身版本升級或任意修改故事復原。
- [YarnSpinnerTool/YarnSpinner v3.1.0 固定快照560b765](https://github.com/YarnSpinnerTool/YarnSpinner/tree/560b76582a34632f9f028f99bbe417bdf6d02d5f)（MIT，[LICENSE](https://github.com/YarnSpinnerTool/YarnSpinner/blob/560b76582a34632f9f028f99bbe417bdf6d02d5f/LICENSE.md)）。 [VirtualMachine.cs](https://github.com/YarnSpinnerTool/YarnSpinner/blob/560b76582a34632f9f028f99bbe417bdf6d02d5f/YarnSpinner/VirtualMachine.cs)依分離的RunLine、RunCommand、AddOption、ShowOptions等指令運行，SetSelectedOption必須在等待選擇狀態，檢查索引、清空舊選項、轉到等待繼續。應用層若延遲UI回呼，仍需擁有本次選擇世代來防止上一批同索引誤用。
- [BestLeastRecentlyViewedSaliencyStrategy](https://github.com/YarnSpinnerTool/YarnSpinner/blob/560b76582a34632f9f028f99bbe417bdf6d02d5f/YarnSpinner/Saliency/BestLeastRecentlyViewedSaliencyStrategy.cs)先過濾條件失敗者，再按view count升序、complexity score降序穩定排序。這個版本實際使用累計次數而非最後看見的時間戳，不能只根據策略名稱推論演算法。適合「符合當下世界的內容優先、其中少看過者優先」，不等於均勻隨機、近期冷卻或保證任務終會出現。重要敘事可保證選項出現，重複環境台詞才適合去重策略；另驗新內容增加後仍有合法主要行動。

## 可反覆查證的作者工作流

一個互動單元的契約應保存：不可變的內容ID、版本、前置條件、每個選項的穩定ID與結果集、期望狀態轉移、必須播放或可跳過的演出、可重試類型及必要的回復路徑。作者可以修改文句、語音與美術而不任意更改ID；若語意或前置發生實質變化，須記遷移規則。使用節點、選項與事件的ID而非資料列位置作持久進度，舊選擇批次／外部交易使用冪等命令與版本識別。若不支援跨版本中途恢復，清楚規定安全的章節檢查點，不猜測最靠近的新故事位置而使持久獎勵多發或遺失。

靜態圖上每個地點都有連線並不代表在任意合法狀態下有可走的路。至少分離：

1. **結構檢查**：確定ID、參照、權威類型、有沒有明顯非法邊；不執行故事。
2. **條件狀態可達性**：以狀態×選擇建圖，有限狀態可從合法初態向前，從完成集合反向，找出可以到達、卻再也沒辦法達成目標的狀態。保留前向最短反例序列。
3. **安全性不變條件**：禁止同一永久成果多次發放、保持資源公允、選錯不能觸發更動錯誤的支線。成功可達不是所有操作安全的證明。
4. **活性意圖**：有路可完成（存在路徑）與任何玩家選擇終會完成（所有路徑）不同；可以反覆探索的世界本來就可能有不走主目標的循環。只針對設計真正承諾不會鎖死的情境，區別作者刻意的失敗結局與意外軟鎖。若資源、時間、NPC行為或外部狀態無界，不宣稱窮舉全空間；可按不可變條件做有限抽象、邊界、取樣與真實流程互驗。
5. **作者測試與出版**：機器驗合法性、反例與重播資料；編輯／玩家另看情節矛盾、視角、喜劇節奏、懸疑線索及情感、資訊揭露或重複內容。過度簡化的自動合成故事可通過所有圖檢查仍不好玩。

## 本庫實驗

[有限狀態故事驗證](../../experiments/story-state-graphs/README.md)為原創抽象場景，六個地點、有限鑰匙／資源／關閉及完成旗標。四種策略靜態圖都能把每地點連向終局、且未完成狀態都沒有完全無行動的死路；原始設計仍有16/43狀態失去完成能力（最短反例進市場→買非必要紀念物）。保留資源方案27/27、替代路徑73/73都可完成，後者允許玩家不必放棄買物；二者是不同的作者意圖及成本，而非只有一個永遠正確的解。允許重複領取的反例91/91也都可完成，卻存在重複獎勵路徑，證明需分開驗安全性。四種都有未完成探索循環，包括修正後情形；「可以完成」不宣稱任何玩家必然完成。

這不是正式故事、題庫、玩家行為評估或任一第三方引擎測試，亦不推薦所有產品使用狀態機或強制備援劇情。可和[模型式回歸](../ai-engineering/model-based-regression.md)、[可靠命令](../data-reliability/atomic-command-persistence.md)、[學習評量](../education-learning/assessment-authority.md)的證據責任交叉應用。
