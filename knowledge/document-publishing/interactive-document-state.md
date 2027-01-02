# 互動文件編輯：交易、選取與文字錨點

適用於大型教材、敘事內容作者工具、可協作筆記，以及具有段落、標題、圖片、數學式等內容節點的編輯器。文件內容、呈現 DOM、作者的選取範圍及操作歷史有不同生命週期；輸入、排版、背景修訂不能直接互相覆寫。

## 先維持語意位置，再設計可見編輯器

- 文件有資料模型（穩定節點身分、文字範圍、允許結構與版本），DOM是其編輯/呈現投影。使用者的 caret、選取 anchor/head（含方向）、當前輸入及 composition 等屬編輯狀態；不能只保留 scrollTop、畫面矩形或上次 DOM Text node 的位址。
- 文字範圍通常以當前模型的 UTF-16 offset、樹位置或相對ID表示；跨編輯時位置需使用實際變更 mapping 轉移。插入在選取邊界時需要定義 affinity/bias，決定新文字是否進入選取，不能只把兩端一律加增量。刪除包含選取範圍、刪掉段落節點、公式替換或重排時，若原目標已不存在，選取退化到合法相鄰位置，不默默改為不相關區段。
- 原生 DOM Selection 的 anchor/head 方向代表使用者選取在哪一端，移動／延伸選取可能因此不同；不一律排序成 from/to 後丟掉方向。底層文字 offset 與 grapheme boundaries 亦須區分：參考[文字及混排](../ui-ux/cjk-typography.md)。組字尚未完成勿立即重建文字 DOM 或以遠端替代打斷，必要時暫留來源與合適整合契約。
- 編輯命令以當下版本與合法選取執行，工具列／快捷鍵／命令面板通常共用命令。背景修訂後輕易選中的是不同文字，不能直接按舊章節加標題、刪除或套樣式。合作編輯相對錨點與同步交易另須因果／版本處理（[離線資料收斂](../data-reliability/local-first-and-convergence.md)）；位置 mapping 不是多人資料權威或 conflict-free 保證。延遲批註與搜尋結果需明確舊版本及再定位，找不到不可無聲寫到另一段落。

## 成熟的實作證據：ProseMirror

2027-01-03 實際唯讀讀取 ProseMirror 開源 [prosemirror-state ffad5d9450a0b93438be53a801deee1a223a81bf](https://github.com/ProseMirror/prosemirror-state/tree/ffad5d9450a0b93438be53a801deee1a223a81bf) 與 [prosemirror-transform 662b7a937bafde19b7e2a83241dbc8888e257c89](https://github.com/ProseMirror/prosemirror-transform/tree/662b7a937bafde19b7e2a83241dbc8888e257c89)，兩庫 [state LICENSE](https://github.com/ProseMirror/prosemirror-state/blob/ffad5d9450a0b93438be53a801deee1a223a81bf/LICENSE)、[transform LICENSE](https://github.com/ProseMirror/prosemirror-transform/blob/662b7a937bafde19b7e2a83241dbc8888e257c89/LICENSE) 確認MIT。未安裝、執行或複製原始碼。

- [transaction.ts L47–85](https://github.com/ProseMirror/prosemirror-state/blob/ffad5d9450a0b93438be53a801deee1a223a81bf/src/transaction.ts#L47-L85) selection 由 state 帶入，transaction 追蹤 curSelectionFor 所對應 step 數量，讀 selection 時只映射至最新步；setSelection 要求當前 doc。此種懶映射及進度記錄能避免每次重複映射同一批變更。
- [selection.ts L241–245、287–316](https://github.com/ProseMirror/prosemirror-state/blob/ffad5d9450a0b93438be53a801deee1a223a81bf/src/selection.ts#L241-L245) 對 anchor/head 各自 map，若映射後 head 不在 inlineContent 則 Selection.near；[L287–316](https://github.com/ProseMirror/prosemirror-state/blob/ffad5d9450a0b93438be53a801deee1a223a81bf/src/selection.ts#L287-L316) Selection.between 依 bias 找合法位置，TextBookmark 可經 mapping後在最新 doc resolve。[L338–342](https://github.com/ProseMirror/prosemirror-state/blob/ffad5d9450a0b93438be53a801deee1a223a81bf/src/selection.ts#L338-L342) 被刪除的 NodeSelection 退化到合法附近位置。不同選取種類有各自契約，不只是同一舊整數。
- [map.ts L4–16、42–65](https://github.com/ProseMirror/prosemirror-transform/blob/662b7a937bafde19b7e2a83241dbc8888e257c89/src/map.ts#L4-L16) 定義 assoc 於插入邊界依附方向；[L42–65](https://github.com/ProseMirror/prosemirror-transform/blob/662b7a937bafde19b7e2a83241dbc8888e257c89/src/map.ts#L42-L65) MapResult 提供 deletedBefore/After/Across 等而非只傳座標。[L93–111、252–281](https://github.com/ProseMirror/prosemirror-transform/blob/662b7a937bafde19b7e2a83241dbc8888e257c89/src/map.ts#L93-L111) 以各替換區間的原／新尺寸轉換位置並產生刪除資訊；[L252–281](https://github.com/ProseMirror/prosemirror-transform/blob/662b7a937bafde19b7e2a83241dbc8888e257c89/src/map.ts#L252-L281) 支援多步 mapping 累進及反向關係復原。這是樹位置映射，不直接等於下述自編純字串偏移原型。

採用成熟編輯器可省大量 DOM、選取、文字輸入與交易責任，但仍需為自己的文件節點/schema、數學式合法性、無障礙、長文效能、同步和媒體創作規範實證。使用者若只需要幾個文字欄，不必要引入整套編輯器。

## Chromium 合成選取實驗

[實際證據](../../experiments/editor-selection-map/README.md)：原創 contenteditable「甲 beta 丙」，使用 DOM setBaseAndExtent 逆向選取 beta（anchor6、focus2）；在前面插入「新增 」並刪除前綴一字，再移除實際 beta。直接 DOM textContent 重建使天然Selection變空，恢復舊offset後先誤選「 甲 b」、再「甲 be」、最後「甲 丙」。合成文字變更 mapping 後則先仍 beta（9→5）、再 beta（8→4）、目標完全刪除後在原位置附近收合（4→4），保留方向。只驗一段簡單文字替換，不是 ProseMirror真正執行、複雜樹位置、協作衝突、格式／undo、IME、真人或無障礙合規測試。

必要實驗應涵蓋節點搬移及刪除、圖片／公式等非文字節點、Unicode boundary、文字選取方向、插入邊界偏置、分割/合併段落、延遲提案及 undo/redo；依真實編輯器資料模型及語意選取對照，不以像素 caret、畫面無跳動或資料最後字數代替結果。

關聯：[結構化文件轉換](structured-document-conversion.md)｜[互動焦點](../ui-ux/interaction-continuity.md)｜[可逆創作命令](../ui-ux/action-discovery-and-reversibility.md)。

## 貼上／拖入：結構化來源、純文字退路與資料權責

大型文檔作者工作經常由現有 Word／網頁、編輯器、試算表、大綱或本文件部分選取複製；不能假設剪貼簿只有一種資料型別，也不該直接以 raw HTML 寫入正式文件。真正要保留的是有意義的結構、格式、可交互合法功能與來源文字；原站所有 UI、樣式、隱藏資料與內部版本不一定有價值。

經驗來源：2027-01-03 實讀固定 [prosemirror-view ca4c78e9b56f1b164c0b3758b59d8748f11b7534 clipboard.ts](https://github.com/ProseMirror/prosemirror-view/blob/ca4c78e9b56f1b164c0b3758b59d8748f11b7534/src/clipboard.ts)，[MIT 授權](https://github.com/ProseMirror/prosemirror-view/blob/ca4c78e9b56f1b164c0b3758b59d8748f11b7534/LICENSE)，未安裝／執行外部程式。
- [L5–39](https://github.com/ProseMirror/prosemirror-view/blob/ca4c78e9b56f1b164c0b3758b59d8748f11b7534/src/clipboard.ts#L5-L39) 複製時依 schema serializer 產生 DOM fragment，另外提供 plain text，同源切片以 data-pm-slice 記錄兩端開放深度、包裝及上下文。這讓部分選取能保留結構，不必每次退化成字串；也能給不理解該資料的外部工具相容純文字。
- [L43–109](https://github.com/ProseMirror/prosemirror-view/blob/ca4c78e9b56f1b164c0b3758b59d8748f11b7534/src/clipboard.ts#L43-L109) 貼上依 plainText、code context 或HTML是否存在決定文字路徑，提供 transformPastedText、clipboardTextParser、DOMParser.fromSchema、transformPasted 等接點。內部 slice metadata 及外部片段有不同 normalization 路徑；[L114–154](https://github.com/ProseMirror/prosemirror-view/blob/ca4c78e9b56f1b164c0b3758b59d8748f11b7534/src/clipboard.ts#L114-L154) 根據插入上下文尋找合法父節點／包裝，避免把不合法的 sibling 直接放進文件。
- [L250–264](https://github.com/ProseMirror/prosemirror-view/blob/ca4c78e9b56f1b164c0b3758b59d8748f11b7534/src/clipboard.ts#L250-L264) 解讀 contextual JSON，解析失敗返回原slice；這是文件形狀資訊，不代表來源驗證、目前授權、內容已審核或資產可用。採用 parser/schema 仍需自己驗證自訂 parse rule、外連、屬性、容量、資源導入與資料來歷，不能當通用HTML sanitizer保證。

建議契約：優先解析可理解、被允許的格式（標題、段、清單、表、嵌入公式等），放入合法結構／標準樣式而非原始網站CSS。保留語意及順序，格式不相容時有明確純文字退路或局部警示；使用者可選擇純文字，而不是猜測他想無條件保留所有視覺排版。已知工具來源 metadata 也不能直接授權資料、內容版本或作者權限；貼上視為新的編輯意圖，以實際當下版本、合法選取與一次可理解的復原步完成。外部網址、圖、檔案、追蹤資料與自訂程式內容需獨立安全驗證，未支援時可保留安全文字或提示，絕不無條件插 raw HTML。安全資料處理見[受限匯入](../security-privacy/bounded-import-and-data-minimization.md)；完整來源、檢查與作者權威不能由「貼上成功」證明。

[隔離 Chromium 實測](../../experiments/structured-paste/README.md)：自製 DataTransfer/合成 ClipboardEvent（isTrusted=false 非真OS剪貼簿）含5個文字block、有標題／粗體／清單、外來假 owner/approval metadata 及未採用元素。以小型獨立資料投影保留標題／段／兩清單項／段及粗體，純文字明確全部轉5段；兩次各一筆 model變更，均不把外部屬性或結構外 script／連結目標帶入編輯器。這個原型僅驗已知樣本，故意未支援複雜樹、表、圖片、網址、公式、undo、跨頁與真實剪貼簿，不是HTML安全性測試或可供生產的sanitizer。

## 可回到原文的變更複核，不只紅綠兩欄

2027-01-03 查閱 VS Code [正式差異檢視文件](https://code.visualstudio.com/docs/sourcecontrol/staging-commits) 及實際讀取 [3d82c900b387d9694f7bdc6ebda7218fb334b910 的 accessibleDiffViewer.ts](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/editor/browser/widget/diffEditor/components/accessibleDiffViewer.ts)，[MIT授權](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/LICENSE.txt)。原始碼證據，未安裝或執行VS Code，也未測真人使用者。

- 正式文件描述寬時雙欄、窄時改為同欄；另一個可及差異檢視提供單一閱讀順序與鍵盤移動。源碼 [L447–509](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/editor/browser/widget/diffEditor/components/accessibleDiffViewer.ts#L447-L509) 以 list/listitem 提供變更區塊序號、總數、前後行範圍和變更數量，不能只讀出視覺中的符號。
- [L633–653](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/editor/browser/widget/diffEditor/components/accessibleDiffViewer.ts#L633-L653) 為空行、原文不變但行號移動、新增及刪除提供不同標籤，保存前後行位置。對非程式作者可用自然語言「新增／移除」，不預設讀者懂 +/- 或 Git header。不能只靠背景顏色；高對比環境亦需可辨。
- [L404–439](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/editor/browser/widget/diffEditor/components/accessibleDiffViewer.ts#L404-L439) 的方向鍵在此檢視內移動，Esc離開、Enter／Space回到選定原文；[L217–239](https://github.com/microsoft/vscode/blob/3d82c900b387d9694f7bdc6ebda7218fb334b910/src/vs/editor/browser/widget/diffEditor/components/accessibleDiffViewer.ts#L217-L239) 明確將刪除指向舊版位置，其他行則指向新版。這是重要區別：不能只把已刪除文字的位置套用到新版並跳錯目標。也不將所有變更行加入一般頁面Tab序列。

設計取捨：一般作者可能需要的是「段落前後、刪掉哪個限制、加入哪個例外」，不是逐字數十個小色塊。先顯示變更摘要及區塊，保留完整原文與前後版本定位；可折疊未變更區域，但不得因相同標題或重複句使定位失去身分。純閱讀複核、局部接受、選擇合併及實際提交是不同動作。使用者選擇「查看差異」不等同批准套用，且比較來源必須指明是已確認版本、自己草稿或他人修改。

做產品驗收時，以同一實際變更集比較寬雙欄、窄同欄、鍵盤／高對比及可及單序列，覆蓋插入段落使後方行號全部移位、刪除無對應新行、相同內容兩處、長段落、版本在複核期間更新。要求特定區塊仍可定位並回到正確版本物件；重新比較時保留意圖，不依原畫面索引冒充同一變更。可與本頁選取映射前段的穩定位置契約共用，並結合[未確認草稿與復原](../ui-ux/optimistic-intent-recovery.md)處理遠端變更。上述是由成熟原碼推導的驗收方向，尚不是對新原型或正式產品的通過證據。

## 非破壞性創作、批次套用與繼承影響

先區分編輯參數、可重用設定配方、共用來源物件、某一個實例的覆蓋值、已生成輸出。非破壞性表示原始素材或可編輯底層仍在，不表示所有操作都能Undo、無其他物件受影響，或原始資料可任意刪除。

2027-01-03實查成熟產品（未安裝／執行外部程式）：

- [Adobe Lightroom Classic Develop options](https://helpx.adobe.com/lightroom-classic/desktop/process-and-develop-photos/develop-module-options.html)官方文件把單次複製部分設定、選擇來源與多張目標後Sync、持續Auto Sync模式、根據原始曝光條件Match Total Exposures、虛擬proof copy及快照分開。自動同步狀態下每次調整可影響多張；「同步設定」和依不同照片計算曝光匹配的目的不同。歷史任一步可預覽／採用、返回舊步後新編輯會失去原來較晚步驟；具名快照能保存某一狀態。清除歷史可不改當前畫面但仍刪掉回溯資訊，且有選取照片數確認。Smart Preview為編輯效能選擇，正式輸出仍按原始資源，不應把低解析代理視為發布結果。這是第一方現行操作文件，實際功能依產品版本及授權，未驗證品質或某個模式內部演算法。
- [Unity 6.0 prefab variants](https://docs.unity.com/en-us/engine/6000.0/manual/working-with-gameobjects/prefabs/prefab-variants)及[instance inspector](https://docs.unity.com/en-us/engine/6000.0/manual/working-with-gameobjects/prefabs/prefab-instance-inspector-reference)：變體保留與基底的繼承，覆蓋值優先；可看父層、繼承鏈與覆蓋數、個別套用或還原。歷史官方 [2020.2 多層覆蓋](https://docs.unity3d.com/ru/2020.2/Manual/PrefabOverridesMultiLevel.html)另說明對巢狀實例的修改可有不同向上的套用對象，修改哪個prefab決定影響範圍，必要時連帶移除外層覆蓋以使原實例保持剛套用值。這是其指定版本的契約，不直接外推各引擎。
- [Blender 4.5 Link Data](https://docs.blender.org/manual/en/4.5/scene_layout/object/editing/link_transfer/link_data.html)區分共享資料與各自複製，前者修改一份可能傳播到其他物件，Make Single User可切斷。實讀 [Blender 4.3.2 固定32f5fd 的 object_modifier.cc L2253–2394](https://github.com/blender/blender/blob/32f5fdce0a0a571a39198edf8d7b5d719bf59f2c/source/blender/editors/object/object_modifier.cc#L2253-L2394)（[GPL授權](https://github.com/blender/blender/blob/32f5fdce0a0a571a39198edf8d7b5d719bf59f2c/COPYING)，唯讀）：把modifier烘進底層資料並移出修改器列表時，多使用者資料可選先拆成單用途並在invoke顯示警告；執行遍歷多個物件，缺同名modifier或處理失敗時continue，任一成功便可能回傳FINISHED，並不是全部對象均原子成功的保證。故批次結果須核對每個目標實際狀態，而不能從整體成功旗標推定全成功。

### 可重用的預覽及套用契約

| 意圖 | 例子 | 應讓使用者理解 |
|---|---|---|
| 一次性批次改同值 | 各層標題字級設16 | 哪些目標、哪些欄位；無選取／不合法目標的處理 |
| 相對變更 | 各對象各增加10%字級 | 使用各自原值，非同步一個來源絕對值；有效約束、截限與取整 |
| 智慧配對 | 對照共同畫面目標自動計算各參數 | 計算輸入、無法匹配的項目及預覽，不依「都同一數字」判定一致 |
| 對共享來源修改 | 共用樣式、材質、元件或模板 | 直接目標之外，繼承者的實際影響，哪些已覆蓋而不變 |
| 只改當前實例 | 特定場景局部例外 | 建立覆蓋而不動共享來源；「恢復與基底相同」仍可能是單獨值，重設才解除覆蓋 |
| 解除共用、烘焙或輸出 | 結束調整鏈或發布固定版本 | 哪個關聯切斷、之後不再隨基底更改、原始及可編輯版本是否仍在 |

一個簡例（自推導，非產品實測）：基底標題大小16，A繼承，B覆蓋22，C刻意覆蓋16。預覽基底→18的直接寫入只有1筆，但實際變成18的A和基底本身2個；B及C不變。若UI只按數值相同辨識繼承，C將被錯改。C明確移除覆蓋才會成18。若預覽後新增繼承D、或D改回父來源，正式批次影響又變，應重算並依政策阻止陳舊確認。單次批次多項變更是否允許部分完成，取決於資料權威、相互依賴及對使用者承諾，逐項清楚回報；安全或不可分割業務變更仍須全部合法才提交，不以創作工具的部分成功習慣取代。

精確保留穩定目標、活動選取、來源版本、變更欄位、傳播範圍、明示受影響及跳過項目。先在代表性物件或輕量代理預覽，再用合法正式輸出及相依條件驗證；持續同步模式須明確提示、容易退出，避免使用者只想編輯一個物件卻改整批。Undo應復原那次意圖，保留不相關後續改動；不能假設將整份來源還原便能合法復原過去影響，見前節的選擇性復原。命名快照、可重新生成的配方、輸出版本及Undo歷史解決不同問題，適當分離。[資產與專案導航](../ui-ux/long-workflow-navigation.md)和[來源／衍生物](../ai-engineering/artifact-provenance.md)補充各自的身分及來歷契約。
