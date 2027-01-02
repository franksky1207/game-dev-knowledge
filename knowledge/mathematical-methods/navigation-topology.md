# 路徑、導航拓樸與合法抵達

## 核心概念：一個位置不一定是一個完整搜尋狀態

尋路問題首先要確定移動權威、合法邊、搜尋狀態與成本。此層完成後才選 A*、Dijkstra、區域分層或增量演算法。相同位置可能有不同抵達方向、通行權、移動模式或已取得的必要物件；將這些差異忽略，會把兩個未來不等價的狀態錯誤合併。

- 無權通過、地形不合法、目的地不在實際圖上是硬限制；不能僅以極高成本代表禁止。
- 權重是最佳化目標，不一定是距離或真實通行時間，也不一定是使用者偏好的安全、簡單、舒適路徑。介面預估時間及距離應與權重分離。
- 目標頂點存在、成功回傳一段路徑、抵達最近點、合法抵達指定互動位置應有不同結果。不要將路徑搜尋 API 成功視作任務完成。
- 雙向、單向移動、地圖跨區、門的前後條件及轉角限制都須屬於正式導航拓樸；最近的座標可能實際在另一區、牆另一邊或不同樓層。
- 路徑圖與可走幾何只是一部分。實際角色碰撞、最低可通行寬度、輸入與一連串互動仍要實測。

## A* 啟發式的陷阱：廉價跨區邊與負擔不同的路徑

對非負邊成本的搜尋，Dijkstra 使用已走成本 g；A* 使用 g+h，而 h 必須在目標成本模型下是不高估的估計，若不允許重新開啟已展開節點還需注意一致性：h(u) ≤ c(u,v)+h(v)。可靠通用備援 h=0 即 Dijkstra。

自行推導反例（純數學，不是遊戲實測）：
- S=(0,0)、G=(10,0)、X=(0,100)。
- S→G 成本 10；S→X 成本 1；X→G 成本 1（廉價跨區轉移）。
- 若直接使用直線歐氏距離 h，X 的 h≈100.50。標準 A* 先從 S 展開後，G 的 f=10，X 的 f≈101.50；若首次取出目標即停止，回傳成本 10 而非真正最小成本 2。
- 若所有邊的成本都 ≥ k × 實際端點距離，取同一全域 k 的歐氏距離可以保留一致性；若有零費用且無法幾何表達的跨區邊，k 可能只能取 0。對任意門、電梯與傳送，不要沿用同平面行走距離的啟發式。可分開規劃上層跨區路徑及局部單區尋路，也可改用以實際圖距離為基礎的合法下界。

另一自行推導反例：起點到交會點 J 有兩個方式，經 A 花 2，經 B 花 3；從 J 出發到目的地花 1，但由 A 抵達 J 不允許轉至該目的地。若只依 J 保留最省成本 2 的路徑，經 B 的合法解會被剪掉。應把狀態展開為至少包含抵達方向/前一條邊，找到成本 4 的合法解。該方法與 OSRM 的邊展開概念相通，但不是其完整轉向限制實作。

## 開源實作：Recast & Detour

固定閱讀 [recastnavigation @ b4acaf06](https://github.com/recastnavigation/recastnavigation/tree/b4acaf060c35b1358733a6476f511097c87743f8)（2026-12-28，zlib 授權，查閱時約 9,135 星；未執行原始碼或 benchmark）。

### 可走區域與角色空間

[RecastArea.cpp L75–284](https://github.com/recastnavigation/recastnavigation/blob/b4acaf060c35b1358733a6476f511097c87743f8/Recast/Source/RecastArea.cpp#L75-L284) 的 rcErodeWalkableArea 計算離不可走邊界的距離並將太靠近邊界的格點排除，為移動實體保留空間。可採用相同基本觀念：由角色碰撞形狀推導可行走中心，而不是將角色當無體積的點。實際格子侵蝕使用近似距離及離散閾值，角色半徑、窄道與斜向接縫仍需比對真正的碰撞邏輯。

### 查詢合法性、成本及不完整路徑

[DetourNavMeshQuery.cpp L30–101](https://github.com/recastnavigation/recastnavigation/blob/b4acaf060c35b1358733a6476f511097c87743f8/Detour/Source/DetourNavMeshQuery.cpp#L30-L101) filter 將 include/exclude 通行旗標與 areaCost 成本分開；排除優先於包含。預設成本以移動距離乘區域權重，原始碼亦提醒成本小於距離時可能破壞既有 A* 假設。

- [L687–730](https://github.com/recastnavigation/recastnavigation/blob/b4acaf060c35b1358733a6476f511097c87743f8/Detour/Source/DetourNavMeshQuery.cpp#L687-L730) 搜尋框內找不到多邊形時仍可回傳 DT_SUCCESS，nearestRef=0；因此必須實際核對引用，而非直接使用 nearestPt。
- [L962–1006、1089–1165](https://github.com/recastnavigation/recastnavigation/blob/b4acaf060c35b1358733a6476f511097c87743f8/Detour/Source/DetourNavMeshQuery.cpp#L962-L1006) findPath 會回傳通往最接近目標的可達多邊形、或因結果緩衝容量只回傳前半段；[L1156–1164](https://github.com/recastnavigation/recastnavigation/blob/b4acaf060c35b1358733a6476f511097c87743f8/Detour/Source/DetourNavMeshQuery.cpp#L1156-L1164) 明確標記 DT_PARTIAL_RESULT 與 DT_OUT_OF_NODES，[DetourStatus.h](https://github.com/recastnavigation/recastnavigation/blob/b4acaf060c35b1358733a6476f511097c87743f8/Detour/Include/DetourStatus.h#L35-L37) 還區分 DT_BUFFER_TOO_SMALL。
- [L1793–2005](https://github.com/recastnavigation/recastnavigation/blob/b4acaf060c35b1358733a6476f511097c87743f8/Detour/Source/DetourNavMeshQuery.cpp#L1793-L2005) findStraightPath 在已找到的多邊形走廊門口之間維持左右可行邊界，交錯時確立轉折，減少無意義的幾何繞行。這層只在已有走廊中整理路徑，不表示一定取得全域連續幾何最短路。

### 執行中的路徑修復

[DetourPathCorridor.cpp L158–196](https://github.com/recastnavigation/recastnavigation/blob/b4acaf060c35b1358733a6476f511097c87743f8/DetourCrowd/Source/DetourPathCorridor.cpp#L158-L196) 路徑走廊可納入實際移動結果，並對局部偏離作修復。函式的局部查詢限制清楚：位移過大時可能未抵達期望多邊形，需檢查並重新規劃；局部修復後路徑也可能不再最優。[L439–462](https://github.com/recastnavigation/recastnavigation/blob/b4acaf060c35b1358733a6476f511097c87743f8/DetourCrowd/Source/DetourPathCorridor.cpp#L439-L462) 根據實際合法位置更新走廊；[L543–596](https://github.com/recastnavigation/recastnavigation/blob/b4acaf060c35b1358733a6476f511097c87743f8/DetourCrowd/Source/DetourPathCorridor.cpp#L543-L596) 驗證圖形及旗標變動後可用部分，必要時截斷既有路徑，且檢查前方多少節點是有上限的。

可重用契約：合法移動反映實際物理位置；預定路徑是意圖，不是已發生的領域狀態；若發現部分路徑仍可用，先保存目標與意圖，重新取得合法路徑，不能誤發抵達事件。

## 開源成熟路網：OSRM

固定閱讀 [Project-OSRM/osrm-backend @ 904f9657](https://github.com/Project-OSRM/osrm-backend/tree/904f96572f2f1aabb2be3633b3d3199dd9e0dda7)（2027-01-01，BSD-2-Clause，約 8,336 星）；僅原始碼及官方文件，未實際查詢地理服務或測試路線。

- [docs/profiles.md](https://github.com/Project-OSRM/osrm-backend/blob/904f96572f2f1aabb2be3633b3d3199dd9e0dda7/docs/profiles.md) 與 [官方 profile 說明](https://project-osrm.org/docs/v26.4.0/profiles) 讓合法通行模式、方向、速度及最佳化權重分開；速度關係到實際 ETA，權重可反映偏好不同道路。若使用較舒適的路線卻直接調低速度表示偏好，就會扭曲通行時間估計。不是每次請求都重新套用任意道路規則，profile 與資料預處理有相依。
- [edge_based_graph_factory.cpp L190–231](https://github.com/Project-OSRM/osrm-backend/blob/904f96572f2f1aabb2be3633b3d3199dd9e0dda7/src/extractor/edge_based_graph_factory.cpp#L190-L231) 實際分配邊展開節點並為跨多邊轉向限制保留額外狀態；[L788–799](https://github.com/Project-OSRM/osrm-backend/blob/904f96572f2f1aabb2be3633b3d3199dd9e0dda7/src/extractor/edge_based_graph_factory.cpp#L788-L799) 實際以通行規則判定能否轉向，而非純座標相連。這是「位置」不一定為完整狀態的現實路徑案例。
- [docs/tools.md L68–103](https://github.com/Project-OSRM/osrm-backend/blob/904f96572f2f1aabb2be3633b3d3199dd9e0dda7/docs/tools.md#L68-L103) Multi-Level Dijkstra 先建立路網分區，再獨立預算路由 metric；速度與轉向權重改變可重新 customize 而不必每次重分區。對穩定區域的大型產品，可參考「拓樸版本」與「權重版本」分離；真正改變通行拓樸仍需正確更新依賴。
- [docs/http.md L276–308、321–338](https://github.com/Project-OSRM/osrm-backend/blob/904f96572f2f1aabb2be3633b3d3199dd9e0dda7/docs/http.md#L276-L308) API 區分路線、替代方案、路段描述與無路；其 table 服務求較快路線的實際長度，不保證是最短距離，且允許對無路處選用直線估算。任何這類估計都必須明確區分真正可導航路徑，不可用估計矩陣證明物流排程可行。

## 大型搜尋何時需要分層或增量

- Botea、Müller、Schaeffer [Near Optimal Hierarchical Path-Finding](https://webdocs.cs.ualberta.ca/~mmueller/ps/2004/hpastar.pdf)（2004 原始論文）提出以網格分區及區域間入口抽象加速查詢，該摘要報告測試中最高約 10 倍速度、路徑在最優 1% 內。本次查閱可存取的原始論文摘要；完整連結開啟受限，因此不據此推測所有實作細節，更不保證任意圖形或代價有相同性能。
- Koenig、Likhachev [D* Lite](https://idm-lab.org/bib/abstracts/Koen02e.html)（AAAI 2002；作者頁另列一處 rhs(s_start) 的 pseudocode 勘誤）使用增量啟發式搜尋，重用舊路徑代價與一致性資訊，在路網改變時修正受影響結果。[2005 擴充論文作者頁](https://idm-lab.org/bib/abstracts/Koen05d.html) 特別註明：若非增量方法改成只有阻塞目前路徑才重新規劃，D* Lite 在小網格中可失去優勢。因而不應僅憑前一算法大量反覆搜尋的低品質基準宣稱更複雜的增量方案必然快。
- 靜態小地圖且單一角色移動，直接搜尋與合法路徑快取往往最簡單、可靠。地圖很多時才區分區域級與局部級；多角色共用固定目標可考慮反向距離場，頻繁局部變化可考慮增量搜尋或局部走廊修復。以同樣合法路徑需求、同樣重規劃政策及版本比較，不用效能優勢犧牲存檔和碰撞一致性。

## 驗收方法

保留搜尋的開始與結束世界版本、路徑狀態（成功/部分/無路/過期）、目標身份、可用路徑見證及搜尋代價。用 Dijkstra 或小規模枚舉校驗啟發式，再以真實角色碰撞、方向及不同操作測試完整執行。

必要反例：起點或目標不在可走區、樓層不同但相近、一側單行、廉價遷移、不同抵達方向、門狀態改變、取消/手動偏離、畫面或世界切換、緩衝不足、角色速度變化、窄道與轉角、舊非同步結果。只有合法到達可交互區且當前意圖仍有效時才觸發領域事件。路徑搜尋正確只是探索品質的第一層；可辨識、易操作與發現價值需接著以[探索與空間認知](../player-experience/exploration-wayfinding.md)的玩家流程評估。
### 動態成本的增量修復及退化界線

[Koenig、Likhachev、Furcy (2004) Lifelong Planning A*](https://www.cs.cmu.edu/~maxim/files/lpa_aij04_abs.html)與[原論文](https://www.sciencedirect.com/science/article/pii/S000437020300225X)把重複搜尋視作局部變更後修復一致性；[D* Lite (AAAI 2002)](https://ocs.aaai.org/Library/AAAI/2002/aaai02-072.php)將增量及啟發式方法用於重規劃。本輪閱讀原研究，不安裝或執行第三方規劃器。

自行實作[固定目的地的反向距離場修復](../../experiments/incremental-route-field/README.md)（零啟發式、有界正成本網格）：持久 g 值，另存 rhs(v)=min_{鄰點 u}(cost(v,u)+g(u))，目標rhs=0。只把不一致節點放佇列；成本增加要撤銷已過時g、再傳播鄰接變化，成本下降也要重新比較。不要只因舊路線仍合法就認定最短，也不要持續使用舊世界的部分距離。等所有不一致處理完成後，再獨立核對當前版本的Dijkstra和四個路徑見證。

24×24合成對稱網格，共133輪變更；每輪所有576點距離及四個見證均等於全量求解（不存在路徑也核對）。均勻成本的64次局部來回變更，修復有效出佇列24次 vs 全量36,864次，但許多變更因等長替代根本不影響最短距離；異質正權的另64次為3795 vs 36,864，單次700有效出佇列甚至多於全量576。切斷整條邊界時修復288 vs 全量288 reachable；所有邊改成雙倍成本時1150 vs 576，退化時反而更昂貴。這些是有效出佇列計數，不是CPU秒數或完整開銷（更新rhs、heap垃圾、記憶體也有成本），也不是 D* Lite 全功能、任意移動目標、有向圖、零權、真正地圖或玩家碰撞驗收。

動態修復適合固定目的地、變動可由合法事件列出且範圍小、常反覆查同一圖；變更後應保存圖版本／更新涉及的邊，若事件不完整、目標或節點契約變更、修復代價長期偏大，可重建乾淨全量場。仍要使用每次當前合法位置、移動及目的地守門，不以資料場一致替代實際角色到達；效能優勢需在實際需求及配對環境測量。
