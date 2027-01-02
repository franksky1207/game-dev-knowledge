# 資源封包、Range及增量傳輸

適用大量小型圖片、媒體、離線文件、互動產品資產，以及大檔中斷續傳。與[內容尋址及版本一致性](web-release-cache-consistency.md)分工：本頁處理傳輸粒度，不另建持久資源契約。

## 先決定傳輸粒度，不改使用與驗證粒度

小檔封包可降低每檔fetch、請求頭、後端物件查找等固定成本；HTTP/2/3的多路並行也降低單檔逐次RTT成本，不能僅計算請求數然後宣稱封包加速。封包傳輸、單member完整性、內容去重與執行期解碼是不同層級。可使用不可變pack URL及可信manifest列舉 member ID、偏移、大小、MIME、hash；存入仍以已驗member的內容hash為鍵，不多保留整包重複body。若格式整包壓縮才可解開，任意切片不一定可解碼；逐member獨立壓縮或可尋址chunk才適合Range。不要讓網頁對部分回應當成完整編碼資料。

若N個等大獨立檔、每檔一輪更新機率p、每包k檔，該包需更新機率為1−(1−p)^k；整包重下載相對逐檔增量的期望byte放大倍率為[1−(1−p)^k]/p。低p時接近k，p近1時趨近1。相關性、大小不等、分組、完整性、metadata、CDN快取會改變結果。以實際commit差異按member統計更新關聯、依穩定邏輯ID或用途分群，而非依排序位置重新填滿；避免新檔插入造成尾端全部pack hash失效。每個member仍應按原hash判定缺失，pack hash變更不表示所有舊member都失效。

[固定合成比較](../../experiments/resource-packs/README.md) 1,024檔、9檔變更只71,980B。每4/16/64成包，冷啟256/64/16請求，整包增量200,062/731,352/2,941,280B。新增1檔使依排序編包全庫pack hash改變（5,239,724B），但member-level缺失判定可以避免大部分不必要抓取；穩定群ID亦有價值。這只是數量模型，不是瀏覽器速度或真實產品。若後續要採封包，須先測實際網路首裝、增量、取消續傳、記憶體與長尾；按缺member位置選單檔、整包或合併連續range，不固定所有產品同一策略。只有當省下的請求成本超過多傳輸、重試與解包成本時才值得。

## Range續傳與回放的版本契約

依[RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html) §13.1.5、§14、§15.3.7 及[RFC 9111 §3.3–3.4](https://www.rfc-editor.org/rfc/rfc9111.html)，已收到的部分內容必須綁定同一選定 representation 的強validator；不同ETag或encoding不能只因路徑和长度相同而組合。If-Range可在validator變更時得到完整200；這表示重新接收完整body，不應追加於舊prefix。206需核對Content-Range的單位、起終、總長與實際讀取長度；416依總長重新判斷本地偏移與manifest一致，不盲目重試。多段multipart不是串接純bytes、須逐part解析實際range和順序。最終所有member或整檔須以可信release hash驗證才publish completion。跨域確認實際可讀body與CORS header（如ETag、Content-Range）；若不可驗證，應安全退回完整可讀來源。僅有HTTP Content-Digest 也不等同可信清冊的全檔hash，[RFC 9530](https://www.rfc-editor.org/rfc/rfc9530.html)區分訊息內容與整體representation的digest；對partial回應有所差異，還需知道hash來源與表示編碼。

[真Chromium HTTP及Cache反例](../../experiments/resource-packs/README.md)：舊v1首4bytes＋新v2末4bytes長度仍為8，錯拼得到ABCDefgh；採If-Range舊ETag時 server回完整200，不可拼接。過界取得416；直接以Cache.put存206時被拒絕。離線媒體的「播放Range」與「下载續傳Range」必須區分；前者可以由已完整驗證的本地200資料產生206及適當Content-Range，來源可唯讀參考[Workbox Range Requests文件](https://developer.chrome.com/docs/workbox/modules/workbox-range-requests)（未引入程式）；不能反過來把播放器的局部資料當完整安裝。後者若使用持久分片需獨立staging與有界讀取、明確累進verified bytes與當前傳輸bytes差異，避免同一檔的未驗prefix標為已完成。WebCrypto digest的輸入是BufferSource；不能假設它直接接受ReadableStream或必有常數記憶體。大檔可預先在可信manifest定義chunk hash或已審查可重現增量hash實作，完整hash若仍是契約必須保留；只驗每塊不當作驗證完整順序/長度/來源。

## 驗收證據

- 使用真實資源分布與新版本commit，檔案和bytes、實際請求時間分別量測；首下載與第二次增量、跨頁已驗member不重下載。
- Range服務端不支援、200降級、範圍外、不同ETag/總長、跨域限制、掉線中斷、同長度錯誤與錯索引；不得以片段數代替真hash。
- 離線時真媒體seek、實際快取response與呈現內容；初始傳輸成功不代表播放器正確支援Range。
- 分開傳輸buffer、解壓與已解碼記憶體；大pack可能造成暫存放大。以成本實證決定預算，不預設封包必然高效。

來源：2027-01-03查閱上述RFC、Workbox官網；[Web Cryptography API digest](https://www.w3.org/TR/WebCryptoAPI/#SubtleCrypto-method-digest) 規格介面需BufferSource。隔離程式獨立撰寫；未安裝外部套件或驗證第三方原碼效能，未測真機及正式CDN。
