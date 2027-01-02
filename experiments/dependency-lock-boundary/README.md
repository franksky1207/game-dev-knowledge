# 相依鎖定與平台選擇邊界

2027-01-03，Node24.24.0/npm11.21.3。執行 python run.py [輸出路徑]（預設results.json）；需既有npm，不安裝未知套件或取外網。程式於暫存目錄用Python tarfile自建只含package.json的本機tar檔，沒有JS、install scripts或任何外部程式；所有npm操作強制offline/ignore-scripts/no-audit/no-fund及隔離cache/config，最後自動清除。兩次結果布林與名稱列表逐位元一致，不保存隨機暫存路徑或tar時間。

- 根別直接local-parent/兩個平台選擇optional，parent又依賴local-common。實際lockfile包含4項及sha512 integrity；相同lock bytes下，模擬linux取得common/linux/parent，模擬darwin取得common/mac/parent，--omit=optional則common/parent。
- 修改manifest新增本機依賴、不刷新lock，npm ci拒絕不同步；lock bytes皆不變，舊tree在此次驗證失敗後保留。
- 此僅測本機npm的OS選擇旗標及實際虛擬相依解析，不是實體macOS、不同libc/CPU、native build、外部registry、安全審查或跨版本通過。

範例自生tar使用本機絕對暫存路徑、不是推薦正式可攜lockfile配置。

延伸同一fixture：local-common名稱與版本保持1.0.0，只改本機tar中的description；warm cache下npm ci仍成功並從cache取回未修改的原始package.json；全新cold cache讀變更來源時EINTEGRITY拒絕、lock bytes不變。恢復原檔後可正常重裝。此區分內容完整性與來源可取用性；不是外部registry安全實測。

實際root Node require.resolve 也能解析並定位只由parent宣告、根本沒有列為根直接依賴的local-common/package.json；僅解析metadata路徑、不執行任何套件。這是此hoisted配置的可觀察phantom dependency，非穩定直接依賴語意。
