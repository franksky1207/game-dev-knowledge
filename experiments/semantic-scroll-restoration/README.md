# 返回長清單：絕對捲動位置 vs 工作對象錨點

原創SPA，真Chromium 151、Playwright（可指定PLAYWRIGHT_MODULE、CHROMIUM_PATH）；node run.cjs。實際 localhost HTTP頁、History API pushState/popstate、按清單項目進入詳細頁後卸載清單，再真實 history.back 返回。390×844/844×390 ×2方法 ×有無刪除原目標，8定點全部斷言通過。七筆前方新增／刪除目標為研究隔離狀態更新，非真多人；無正式資料。兩方法均手動scrollRestoration、此實驗**不是**對UA預設auto或React Router實測。

初始60列、每列62px，點item-20時距容器頂41px，scrollTop1138。離開列表後前方新增7列，返回比較：

- pixel：1138仍相同，第一個完整顯示列變成item-13；390×844 item-20偏至475px，844×390則完全不在容器可見區；刪除item-20時無任何提示。
- anchor：依item-20找到新位置，scrollTop1573，距頂40px（原41，誤差1px）。若原item-20被刪除，顯示移除原因及合法鄰近item-21，距頂40px；不是把item-21當原工作，也未自動打開/完成。
- 保存8張實圖，已實際閱讀短橫原版/定位/移除三圖。first是第一個起始位置>=0且可見的列；畫面頂部可能還見上個部分列。原型僅在資料同一個排序集合中插入，未處理真無窮列表、篩選變更、圖片載入、同一記錄內容改版／不再可讀、軟鍵盤、焦點恢復和多頁資料權限；選取與業務目標需另檢查。不是人類工作效率或完整路由框架驗收。

來源：[React Router ScrollRestoration](https://reactrouter.com/api/components/ScrollRestoration)、[固定30e51948 lib.tsx](https://github.com/remix-run/react-router/blob/30e51948fba1cbb78ea9f0744b2b439b046e8707/packages/react-router/lib/dom/lib.tsx#L3028-L3209)、[WHATWG HTML history](https://html.spec.whatwg.org/multipage/browsing-the-web.html)、[CSS Scroll Anchoring](https://www.w3.org/TR/css-scroll-anchoring/)。2027-01-03查閱。React Router原碼閱讀，MIT授權，未安裝執行。
