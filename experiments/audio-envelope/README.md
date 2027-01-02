# 音訊包絡與聲部預算的隔離比較

2027-01-02 自編，未下載、使用、播出或生成音樂；實驗只在離線AudioContext渲染人造測試訊號及控制增益，不輸出音檔。另一實驗純邏輯事件，不產生音訊。詳[音訊生命週期知識](../../knowledge/audio-design/audio-lifecycle.md)。

## 渲染包絡

[HTML](audio-envelope.html)可獨立於相容瀏覽器開啟，將結果顯示在頁面；[runner](run.cjs)使用已存在的 Playwright＋Chromium，不下載或安裝。此輪 Headless Chromium 151.0.7922.34、48kHz長度48000樣本，0 page error。以固定種子±0.5測試訊號、另一時序向量或反相向量比較線性和等功率，兩路都進入 OfflineAudioContext；量測45～55%區間的RMS和相對單路dB，非LUFS、不等於true peak。另以常量source實際驗證預排0→1增益斜率於0.4切點更改目標。

```sh
CHROMIUM_PATH=/path/to/existing/chromium node experiments/audio-envelope/run.cjs > /tmp/envelope.json
python3 experiments/audio-envelope/voice-budget.py > /tmp/voices.json
cmp /tmp/voices.json experiments/audio-envelope/voice-budget.results.json
```

相同runtime重跑數據逐位元一致。不同瀏覽器或版本的浮點數、UA或API支援可不同，應比較合理容差及語義，不一律要求逐位元一致。

| 合成訊號 | 線性中段RMS／相對單路 | 等功率中段RMS／相對單路 |
|---|---:|---:|
| 近似不相關 | .357286／−2.919dB | .504453／＋.077dB |
| 同訊號 | .5／0dB | .70638／＋3.001dB |
| 反相 | .028868／−24.771dB | .032044／−23.864dB |

包絡切點：cancel後以set重建未來值在0.2取樣仍為0而非0.2、切點0.4跳幅0.4；cancelAndHold及線性斜率預重建在切點鄰接樣本最大跳幅0.000021。使用預先排程而非實時播放取消；不是不同任意曲線均可重建的證明。完整數值見[結果](audio-envelope.results.json)。

## 事件聲部

[Python程式](voice-budget.py)為可重現邏輯事件模型；5秒375個裝飾hit、13操作確認、13重要警示。上限6聲部（合成約束，非產品推薦上限），hit的重觸發間隔100ms。比較不限量、先到先得、優先淘汰、同時加重觸發。

| 策略 | 峰值邏輯聲部 | 警示完整／13 | 被淘汰裝飾 |
|---|---:|---:|---:|
| 無上限 | 23 | 13 | 0 |
| 先到先得 | 6 | 0 | 0 |
| 優先淘汰 | 6 | 13 | 20 |
| 優先＋重觸發 | 5 | 13 | 0 |

在0.552秒額外塞入10個同優先警示，優先策略只能完成18/23，表明超載要設計訊息替代、合併或允許等待。重觸發減少裝飾hit發聲但不是人類偏好或打擊感的結果；模型沒有實際尾端、gain、音訊成本、真機與聽力測試。詳[結果](voice-budget.results.json)。
