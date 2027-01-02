# 自適應單列圖表標籤的權重排程

[知識主題](../../knowledge/data-visualization/adaptive-labels.md)｜[原始程式](run.cjs)｜[完整測量](results.json)｜[390px比較畫面](preview.png)

4種合成數值／事件標籤資料、4視口寬、4策略，共64列結果。真 Chromium headless 151.0.7922.34 使用 SVG getBBox 量每個14px system-ui 字串，不是固定字均寬假設。在端點以必要文字包絡向內位移避免溢出，tick 的資料錨點維持原位置；測試只量水平包絡，未處理斜標籤、引線、多列。6px間隔。同一資料比較全顯、簡化 parity／greedy（自製對照、不是Vega測試）、先落實必保留項再做帶權重一維排程。遇必保留標籤碰撞直接回報不可行，不聲稱已實作另一種構圖。

重現須有 Node、Playwright 及本機 Chromium：

    CHROME_PATH=/path/to/chromium node run.cjs

未指定時使用既有 Playwright 預設 Chromium。只使用本機生成資料與 HTML、未安裝套件，所有 page/browser 均關閉。

全顯139碰撞對，parity/greedy 各零碰撞但省略20/12個必保留標籤；加權法12可行布局零碰撞、零必要標籤遺失，4不可行布局明確標記。實驗並未驗證權重是否適合真實產品、真人閱讀、複雜2D圖、真機文字渲染及資料授權。
