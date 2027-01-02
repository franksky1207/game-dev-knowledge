# 程序化內容生成：從合法組合到有效多樣性

## 設計層次

程序化生成（PCG）不是將所有內容隨機化，也不是以大量不同種子衡量重玩價值。較可靠的架構先定義有意義的世界規則及可重用內容單元，再在合法範圍中改變排列、機制、策略及情境，適量保留作者創作的節奏、特色與意外。

- 全域骨架：重要地標、可行操作順序、必要連通、進度與回報契約。先解出全域必要性，再派生局部細節。
- 局部組成：模組入口、碰撞、方向、對應尺度、功能相容及美術語意。局部可組合不保證全域設計可行。
- 實例配置：用種子與版本產生初始內容，玩家變更應由正式狀態管理。若使用碎片式載入或持久世界，種子本身不足以在未來版本安全重現舊內容，需保留生成器版本及必要已實例化資料。
- 遊玩層次：不同內容是否改變玩家決定、操作方式、探索結果、資源消耗或可達新策略。相同玩法只換素材可有視覺價值，但不應被統計為全新的玩家機制。

有時根本不需要即時生成：作者端先生成、測試、挑選及凍結內容，運行時只載入合法已驗收實例，更符合穩定世界或大量正式創作。反覆重玩且變化本身是玩法時才需考慮即時生成。兩者共用內容規格，驗收權責不同。

## 成熟程式案例：先選房間功能，再做拓樸與幾何

Shattered Pixel Dungeon 的公開原始碼本次核對於 [f04c9b09](https://github.com/00-Evan/shattered-pixel-dungeon/tree/f04c9b092c9ebd8f7b2bb1e23fc67c30a39c3200)（2026-12-19，GPL-3.0 或後續版本，GitHub 查閱時約 7,045 星，只作來源發現訊號）。本次僅閱讀原始碼，未執行遊戲，不宣稱各種配置都已實玩驗證。

1. [RegularLevel.java L106–167](https://github.com/00-Evan/shattered-pixel-dungeon/blob/f04c9b092c9ebd8f7b2bb1e23fc67c30a39c3200/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/levels/RegularLevel.java#L106-L167)：先選出入口、出口、普通房間、特殊房間、祕密及特定樓層商店，房間數可受樓層情境影響；同一批已選定房間在幾何放置失敗時重試，清除舊連線而非無條件重新選擇全部內容。最後由 painter 輸出實際地圖。這把一次生成的玩法組成與位置安排區分開。
2. [RegularBuilder.java L89–140](https://github.com/00-Evan/shattered-pixel-dungeon/blob/f04c9b092c9ebd8f7b2bb1e23fc67c30a39c3200/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/levels/builders/RegularBuilder.java#L89-L140)：依房間實際可允許的連接數分配到主路徑或支線，較大的房間依連線權重增加選中機會；先選主路長度，再置入符合條件的房間，不將只適合單入口的房型硬塞到環路。
3. [LoopBuilder.java L73–173](https://github.com/00-Evan/shattered-pixel-dungeon/blob/f04c9b092c9ebd8f7b2bb1e23fc67c30a39c3200/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/levels/builders/LoopBuilder.java#L73-L173)：最初將出口插於主路中段，以參數曲線安排各房間放置方向；使用連接房間嘗試封閉環路，放置失敗返回 null。再生成支路、辨識幾何鄰接並機率性加入額外連線。[RegularLevel.java L177–190](https://github.com/00-Evan/shattered-pixel-dungeon/blob/f04c9b092c9ebd8f7b2bb1e23fc67c30a39c3200/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/levels/RegularLevel.java#L177-L190) 另選擇 figure-eight 生成器，因此拓樸族本身也是變化來源。
4. [RegularBuilder.java L145–221](https://github.com/00-Evan/shattered-pixel-dungeon/blob/f04c9b092c9ebd8f7b2bb1e23fc67c30a39c3200/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/levels/builders/RegularBuilder.java#L145-L221)：支路失敗時實際移除先前放置的連接房間及清除其連線，嘗試次數有上限；失敗超過閾值整個 builder 回傳失敗。但上層以 do-while 重試；從引用片段不能證明所有不合法擴充模組皆有全域終止保證。未來自製工具應增加整體時間/重試預算與可診斷失敗，而非盲目採用無上限重試。

可借鑑的模組權威不是「這是一張房間圖」，而是房間用途、可接方向、最小/最大接點、幾何占用、是否能成為主路及必要前置條件。將實體生成失敗留在生成層，不向玩家暴露非法情境；不要為了排得下而靜默改變已選定的玩法組成。

## 局部約束演算法：Wave Function Collapse（WFC）

固定查閱 [mxgmn/WaveFunctionCollapse @ de7d22e7](https://github.com/mxgmn/WaveFunctionCollapse/tree/de7d22e705e816b62b4d613199d0463820fcaef3)（2026-03-22；直接讀取 LICENSE 確認 MIT，GitHub metadata 的 NOASSERTION 不作授權結論；約 25,760 星）。

重疊模式版不是逐格自由畫圖，而是從樣本抽取 N×N 模式及其頻率，依允許設定加入旋轉/反射，檢查相鄰模式重疊區一致以建立相容關係。參見 [OverlappingModel.cs L26–103](https://github.com/mxgmn/WaveFunctionCollapse/blob/de7d22e705e816b62b4d613199d0463820fcaef3/OverlappingModel.cs#L26-L103)。

核心 [Model.cs L75–177](https://github.com/mxgmn/WaveFunctionCollapse/blob/de7d22e705e816b62b4d613199d0463820fcaef3/Model.cs#L75-L177)：
- 每個位置具有多個仍可選的模式，依權重資訊熵、最少剩餘選項（MRV）或掃描順序選下一位置。
- 選定位置時按仍可選模式權重取樣，排除其他模式；將刪除傳遞至相鄰位置，更新仍擁有多少相容條件。
- 輸出局部約束衝突時可直接失敗，而非證明整個問題無解；程式的迭代 limit 耗盡也會回傳 true，因此呼叫端若採有限迭代，仍需確認真正完成全部所需位置，不能以布林值一律視為完整排版。
- 頻率只影響抽樣權重，不代表所有全局輸出等機率，也不能保證生成物品比例精確等於樣本。

WFC 的優點是美術風格及相鄰構造一致，重要限制是**相鄰合格不能推出主路可達、收集順序合法、整體有意義**。DeBroglie 相關作者 Boris 的 [局部與全域約束原理](https://www.boristhebrave.com/2020/04/13/wave-function-collapse-explained/) 與 [實務注意](https://www.boristhebrave.com/2020/02/08/wave-function-collapse-tips-and-tricks/)（2020）介紹路徑等額外全域約束；[無限分塊修補](https://www.boristhebrave.com/2021/11/08/infinite-modifying-in-blocks/)（2021）討論邊界固定後的局部生成及其非普遍可靠性。

適合混合方式：由作者或圖結構先定義功能區及保證主路，再用 WFC 或其他局部生成補充材質、建築細部、相鄰裝飾；另以正式可行性檢查核對圖層、碰撞、關卡解法、資源可達及視覺一致。不要直接採用大量生成後通過率不明的全域拒絕方法。

## 測量多樣性：樣本數、合法範圍與分布要分開

Smith 與 Whitehead [Analyzing the Expressive Range of a Level Generator](https://www.pcgworkshop.com/archive/smith2010analyzing.pdf)（PCGames 2010 原始論文，ACM 版權；只連結與提煉方法）針對 Launchpad 的 2D 平台關卡使用「線性程度」與「容錯度」描述大量生成結果。每組圖一般取 10,000 關。研究發現原是為增加局部重複模式而設置的微小機率改變，卻使整體高度變化堆疊、生成傾向較線性；提高節奏密度時，偏差亦隨之擴大。研究採描述性代理指標，作者明確不將容錯值直接稱作真實難度。這是小幅設計變動經全域分布被發現的實際案例。

應分別記錄：
- 硬條件合法率、拒絕原因、重試次數及尾端成本。
- 原始唯一數、正規化去重後的候選數。旋轉、鏡像若改變操作或語意，就不必強認為等價；應依實際機制定義。
- 行為描述組合的覆蓋及頻率；可用可達性、主路長度、捷徑改變的行動幅度、替代路徑、策略數量、可探索內容與回頭成本、節奏分布等。
- 接受前與接受後分布，以及不同種子、輸入、參數值造成的差異。只報最漂亮的案例會忽略常見情況。
- 指標數值的代表形狀、同一描述組中互異內容、罕見情境，另以實際遊玩核對所選描述是否對玩家有意義。

自行推導的 [3×3 圖形精確枚舉實驗](../../experiments/procedural-content-diversity/README.md) 中，共 4,096 種邊排列，1135 種有出口可達，431 種全圖連通；依保留入口與出口的特定反射正規化後 218 種。以同一組 3 個行為描述量僅占 18 組。先選生成樹再加邊與均勻抽樣後拒絕非法圖，可調至完全相同的 431 種支援及平均 8.761 條邊，卻有 0.06565 的總變差距離；個別圖機率相對差 0.5647～1.8140 倍。此為精確小型數學模型，不是任何作品的玩家樣本或趣味證據，但可直接反證「合法範圍與平均相同，所以生成分布相同」的直覺。

## Quality-Diversity：不只是找最高分

Mouret 與 Clune [Illuminating search spaces by mapping elites](https://arxiv.org/abs/1504.04909v1)（2015 原始預印本）提出 MAP-Elites：將候選依設計者選擇的行為特徵分桶，保留各桶中較佳者，從不同已探索桶取樣、變異、評估和更新。相對單一最佳分數的搜尋，這保留不同風格或不同限制下的高品質解，且可揭露未發現區域。原研究的覆蓋分母使用所有比較方法已找到的聯集估計可達桶，因為理論可達桶數本身不易得知。不能把空桶直接視為必然可填或生成缺陷。

[Interactive Constrained MAP-Elites](https://arxiv.org/abs/2003.03377v2)（Alvarez 等，IEEE Transactions on Games，2021 預印本 v2）在 Evolutionary Dungeon Designer 研究工具中提供作者切換特徵維度，將作者修改回饋到搜尋，並分析維度組合與表達範圍。代表混合式創作介面並非單向按一下隨機生成，而是作者可以修正、保留及探索替代方案。不是對任何實際商業產品重玩價值的普遍證明。

自行實作的最小工作流程：
1. 建立可解釋生成器及合法性驗證器；把必須合法的條件與偏好分數分開。
2. 先固定預算比較單純隨機生成及簡單分類挑選；若足夠，不強制導入演化搜尋。
3. 只有需要探索大量互異及高品質候選時，才導入多維度檔案庫與變異，對各桶局部比較；選定少量真正有意義的描述維度。
4. 固定相同評估預算，比較搜尋覆蓋、每桶品質、重複及真正合法率。帶人類評分的部分保留評分人、情境與不確定性，不自行聲稱已學得玩家喜好。
5. 讓作者保留特別好的候選、鎖住關鍵內容、修改後重新搜尋。即時生成若不能保證少量重試成功，另行安排可靠備援，不將作者工具的搜尋時間轉成玩家等待時間。

注意：若十個維度各切十格即 10^10 桶，檔案庫迅速稀疏；先採少量正交、可解釋、可驗證的維度，按設計問題切換。若分桶指標不反映真實玩法，覆蓋提升也只是代理數據改善。這與 [玩家體驗證據](../player-experience/experience-evidence.md) 對代理量測的限制一致。

## 正式接入前的驗收

- 對所有必要玩法條件提供可重現的合規見證，結構連通與合法玩家操作不是同件事；用實際角色碰撞/能力、門檻、時序及資源限制驗證。
- 確認隨機決定的範圍，必要時分開功能組成與幾何種子；保留失敗種子、版本、規則及候選，不因重跑恰好成功而忽略舊缺陷。
- 對固定世界不必加入重覆遊玩隨機化。合成生成器也可作作者工具，讓正式內容保留獨特敘述及人工裁決。
- 真實重玩價值需觀察玩家是否形成新策略、學習先前未見行為、發現環境可利用的關係，並控制重複資產及操作摩擦。更多房間不是更多決策；更長最短路徑不是更好探索。
- 適時拒絕高複雜度但無明顯人類價值的生成方式，與[有意義的成長](meaningful-progression.md)共同檢查長期遊玩目的。
