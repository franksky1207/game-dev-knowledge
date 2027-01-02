# 清冊完整性與更新信任的原創最小反例

執行 `node release-trust-boundary.mjs`；可指定輸出JSON。以Node內建crypto產生兩個短期Ed25519測試key pair，只在程序記憶體使用，不保存key、不讀取憑證、無網路、無產品資料。固定fixture JSON serialization不是正式canonicalization標準。模擬已信任v2、高水位2、固定時點1100的更新客戶端。結果：[七組案件](release-trust-boundary.results.json)。

單純比對同一清冊自述hash只能拒絕直接壞body及混用錯body；清冊與body同時替換、合法簽名但過時/過期、同版本不同內容仍可通過。加入信任公鑰的簽名驗證、版本高水位、固定已知版本摘要、有效期限及body hash後，只有正常v2一組通過。實際呼叫Node Ed25519 sign/verify，不是數學上完整安全證明；不模擬密鑰輪替、角色門檻、委任、撤銷、重放、可信時間、canonicalization衝突、第一次啟動、持久化與損壞等正式安全問題，**不是TUF實作或推薦自製簽名協定**。實驗回答的只是不同證據回答不同問題；使用成熟框架應另外測其真正採用契約。

對應知識：[資源更新信任邊界](../../knowledge/security-privacy/release-trust-boundary.md)。
