# 延後渲染、原生搜尋與章節定位

原創極小長文瀏覽頁，使用既有 Playwright/Chromium；從本目錄 `node run.cjs` 即重現。可自行指定 PLAYWRIGHT_MODULE、CHROMIUM_PATH。四種處理每次新頁，390×844，瀏覽器版本見 results.json，無網路、套件下載、外部資料或正式作品。搜尋是非標準 window.find()（腳本替代），不等於 Ctrl+F 瀏覽器 UI。不計效能，不測螢幕閱讀器語音，不是 WebKit/Firefox/實體手機。CSS auto 的 AX 讀取和搜尋可能引發額外 layout，故不可據此推算運算省量。搜尋完移除 selection/re-hide until-found，再實際點 anchor。截圖為點 anchor 後。

| 方法 | 初始 AX 標題 | window.find 回傳／選取 | 實際 anchor 點擊 |
|---|---|---|---|
| content-visibility:auto | 有 | true，選中識別碼 | 1315px，目標可讀、按鈕 top758.8 |
| content-visibility:hidden | 無 | false，無選取 | 捲到空白容器，仍無 AX 標題 |
| hidden=until-found | 無 | true，未選中且未揭露 | beforematch，移除 hidden，標題入 AX、按鈕 top758.8 |
| DOM未掛載（最小虛擬化反例） | 無 | false | 不捲動，目標不存在 |

4張實圖保留。auto 與 until-found anchor 後內容可見，hidden 只有框，detached 停在原連結。hidden=until-found 的 window.find() 雖回 true 卻未揭露/選取，明示腳本查詢不是驗證原生瀏覽器搜尋完整成功的充分證據。若產品用真正窗口化的清單，實際須另有全文索引與按穩定ID掛載、揭露、定位的流程；此反例沒有實作完整虛擬清單，不宣稱任何第三方套件必然失敗。

來源：[CSS Contain 2](https://www.w3.org/TR/css-contain-2/)、[HTML Standard hidden](https://html.spec.whatwg.org/multipage/interaction.html#the-hidden-attribute)、[HTML fragment](https://html.spec.whatwg.org/multipage/browsing-the-web.html#scroll-to-fragid)、[Chrome 官方延後渲染指引](https://developer.chrome.com/docs/modern-web-guidance/guides/performance/defer-rendering-heavy-content)。2027-01-03 查閱。
