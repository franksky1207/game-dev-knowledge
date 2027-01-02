# Unicode 寬鬆搜尋鍵碰撞
以自製10組字串區分原始身分、NFC、NFKC+casefold與權威主鍵。重現：`python3 probe.py`；[結果](results.json)（環境 Unicode15.0.0、SQLite3.55.0）、[程式](probe.py)、[正式知識及來源限制](../../knowledge/security-privacy/text-identity-normalization.md)。只是真實本機SQLite與Python轉碼，非帳號服務、全量 Unicode/UTS39/安全實測，不安裝依賴。
