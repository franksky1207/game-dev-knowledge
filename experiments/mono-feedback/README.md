# 單音訊通道與核心提示隔離實驗

PLAYWRIGHT_PATH=/path/to/playwright CHROME_BIN=/path/to/chrome-headless-shell node probe.cjs

已有 Playwright/Chromium，OfflineAudioContext 48kHz，100ms非音樂校驗正弦，無播放或音檔，不裝新依賴。比較 speakers/discrete downmix 及真 StereoPannerNode 在五個 pan 值的再 downmix，左右及輸出 RMS、peak；只驗數值和路由，非真人／真機／產品驗收。見[數據](results.json)及[音訊生命週期](../../knowledge/audio-design/audio-lifecycle.md#重要提示的跨通道語意單聲道與環境降階)。
