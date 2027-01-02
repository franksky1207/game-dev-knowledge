# 音訊接點與壓縮資料完整時間線

- PLAYWRIGHT_PATH=/path/to/playwright CHROME_BIN=/path/to/chrome-headless-shell node loop-probe.cjs（已有 Chromium）；OfflineAudioContext 48kHz 校驗正弦、三種 loop 長度，[loop-results.json](loop-results.json)。
- OPENBLAS_NUM_THREADS=1 python probe.py（已裝 NumPy、FFmpeg 7.1.6）；固定 seed 校驗 PCM→AAC MP4/ADTS→PCM；暫存音檔自動清除，只留下[codec-results.json](codec-results.json)。差分噪聲 marker 相關性找延遲。另可加 --browser 選項比較同一暫存來源的 Chromium decodeAudioData 48k/44.1k context，見 [browser-results.json](browser-results.json)；非真機／真人／媒體元素串流路徑驗收。
分析見[音訊生命週期](../../knowledge/audio-design/audio-lifecycle.md#音訊重複合法播放位置與壓縮資料邊界)。無受保護音樂、未播放，未產製素材或正式產品程式。
