# 錯誤連結：焦點正確，卻看不到輸入與問題脈絡

原創最小作者工具樣本，Chromium 151（results.json）使用安裝好的Playwright在390×844、844×390、1280×900各測兩組（共6次）。`node run.cjs` 可重現；PLAYWRIGHT_MODULE、CHROMIUM_PATH可覆寫。真瀏覽器按鈕點擊，未安裝GOV.UK frontend，無真機OSK／AT語音。

原版錯誤摘要單純連結 `#answer`；改善版點擊後先將label捲至頂端安全區，再 focus input 不重複捲動。兩者焦點都真的在answer、輸入仍是「數」。原版三視口label/error均在viewport上方，input top=0 bottom=38，被固定header 52px覆蓋；改善版label top=64/error top=126/input top=155，三者皆在可見視窗且避開header。三組全部效果一致，可查看6張PNG。短横844圖已實際閱讀。雖然空白spacer是極端隔離例，缺陷與內容高度無關，真正產品仍需測可變長題幹、多組欄位、內部捲動及軟鍵盤。CSS只對input加 scroll-margin 也可能讓input可見，但不保證上方問題與解釋都可見；此樣本未比較所有CSS解法。

來源：GOV.UK Frontend固定[62070ee](https://github.com/alphagov/govuk-frontend/tree/62070ee7343e6b35f3cca7d8bc3524a12fa6219a) [error-summary.mjs L45–149](https://github.com/alphagov/govuk-frontend/blob/62070ee7343e6b35f3cca7d8bc3524a12fa6219a/packages/govuk-frontend/src/govuk/components/error-summary/error-summary.mjs#L45-L149)，MIT授權、原碼閱讀，非外部元件移植。2027-01-03 查閱。
