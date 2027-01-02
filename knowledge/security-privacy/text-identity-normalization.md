# 文字比對、識別身分與正規化的界線

## 把搜尋相似、顯示及權威身分分開

同一名稱可以有不同 Unicode 表示；同一視覺也可能來自不同的文字。讀者搜尋時，希望全形/半形、大小寫、同義書寫可以命中；作者原稿、數學式、玩家真實名稱及資料 ID 則可能必須保留差異。不要將為了提高召回而建立的搜尋鍵用作資料主鍵、存檔識別、權限或匯入時的覆蓋判斷。

- Unicode [UAX #15](https://www.unicode.org/reports/tr15/)區別 canonical equivalence 與 compatibility equivalence；NFC保留大部分兼容差異，NFKC會消除相容映射（例如部分數學樣式及上下標）。[官方FAQ](https://unicode.org/faq/normalization.html)也區分一般文本及寬鬆匹配。此處只研讀官方規範，查閱2027-01-03，未轉載規範或資料檔。
- [UTS #39](https://unicode.org/reports/tr39/)另定義混合文字及形似字元偵測方法，skeleton 的用途是識別可能混淆的字串，不是唯一名稱替代，也非跨 Unicode 版本穩定資料。合法跨語名稱不等同可疑名稱；不靠 ASCII-only 限制一般創作內容。Unicode 資料及規範依[授權](https://www.unicode.org/license.txt)，本輪未下載 confusables 表、未實作完整 UTS #39 或安全檢測。
- 正式識別採不可變的 opaque ID，原字串依資料層明定 canonical 或原碼保留契約；搜尋鍵為可重建且非唯一的衍生欄位，結果返回原文及 ID。鍵算法、Unicode 資料版本及重建日期納入索引版本。名稱重複應是合法狀態或明確業務驗證，不該由隱含轉碼決定。
- 對公式尤其保留原始 token 及定義域；寬鬆鍵僅用於導航，不是數學等價（比較[符號與定義域](../mathematical-methods/symbolic-equivalence.md)）；檔案使用系統合法檔名及不變 ID，不從模糊比對構造實際路徑。

## 實際 SQLite 小型碰撞反例

[實驗](../../experiments/normalized-identities/README.md)用 Python Unicode 15.0.0 及 SQLite 3.55.0，10組人工字串，每組各保存兩個不同 ID。NFKC 後 casefold（不是規範的完整 NFKC_Casefold 算法）可讓8組碰撞，包括 x² 與 x2、數學斜體 x、圈碼、大小寫及全形；NFC 只合成其中 canonical 例。以正規化鍵當 PRIMARY KEY 加 INSERT OR REPLACE 的錯誤實作消掉8件原資料。非唯一搜尋鍵保留20 ID。另一種文字系統的形似字元與 variation selector 未在此策略中合併，故正規化不是視覺形似偵測。

適用於知識檢索、教學內容、作者平台、名稱／遊戲物件、跨系統匯入；不是完整帳號防冒名、資安或所有 Unicode 字元測試。是否將 canonical equivalent 視作同一名稱是產品定義，不能從小樣本推定。實際驗收要查看碰撞列表、覆蓋／刪除指向的 ID 是否經明確認可，以及重建衍生索引前後的原文與權威記錄是否一致。設計索引版本與原文分離可參考[檢索方法](../information-retrieval/lexical-retrieval.md)。
