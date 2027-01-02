# 模擬、呈現與中斷時計隔離實驗

- [正式知識](../../knowledge/animation-game-feel/simulation-presentation-time.md)
- [實驗程式](presentation-time.mjs)、[結果資料](presentation-time.results.json)
- 2027-01-02，Node v24.24.0，無外部依賴、網路、資產或正式產品資料。

重現：在本目錄執行 `node presentation-time.mjs /tmp/presentation-time-results.json`，再以 `cmp presentation-time.results.json /tmp/presentation-time-results.json` 檢查。內容為固定種子合成數學結果；程式自動斷言 fixed-step 權威結果各種顯示時序完全一致、恆速補間誤差小於指定精度。它不量測效能、實際遊戲、真人或實機，也沒有宣稱固定 step 必然更準；例如 120Hz variable-step 在此例終點誤差較小。

比較同一振盪器在不同繪製時序的積分誤差、穿越零點事件時間、位置與能量；不同繪製時序的恆速 hold 與 delayed interpolation 位置和速度誤差；離散傳送重設；2秒 hitch 的200步追趕、8步限額 retain/discard 與刻意暫停。恆速補間結果基於延後一 tick 的有效時刻，不是當前真實時間零延遲。詳細參數見 JSON。
