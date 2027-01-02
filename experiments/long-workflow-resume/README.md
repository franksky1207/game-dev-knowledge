# 長工作流程：接續意圖 vs 目前列表第一項

原創縮例，4個教材任務／3個視角／前置關係，兩組使用相同資料authority、獨立瀏覽頁。既有 Playwright/Chromium 151，390×844。從本目錄 `node run.cjs`（可指定PLAYWRIGHT_MODULE及CHROMIUM_PATH）。無外網、正式教材／遊戲或真多人。資料為單頁記憶體，保留草稿不代表瀏覽器關閉後持久化；新增／完成前置由隔離腳本模擬外部變更。沒有真登入、授權、後端或完整合法作者工作流。

共同操作：打開B撰寫範例，輸入半份草稿→返回→待複核視角（未列B）→按「接續上次工作」。接著B新增前置D，重複返回／接續。最後D完成，在全部工作完成B、切換寫作工作視角讀回B。

| 觀察 | 跟目前可見第一項 | 獨立上次任務身分 |
|---|---|---|
| 目前篩選不含B，按續行 | 錯開A，空草稿；需要切回全部、點B兩額外操作 | 直接B且草稿保留 |
| 新增前置時按續行 | 再次錯開A；同樣須兩額外操作，才見B被阻擋 | 仍可查看B/草稿，明示先確認授權且禁止完成 |
| 合法完成B後切另一視角 | B已完成 | B已完成，共用資料權威 |

流程實際兩次誤導航／4個額外點擊由腳本執行，不是人類平均操作時間。兩個原型共用記憶體權威，沒有測跨端一致性。保留兩個resume與blocked實圖，已查看錯開A、正確B阻擋畫面。測試中的lastIntent是最近開啟項目ID，實際更複雜產品需區分明確追蹤與臨時查閱，並區分單純移動焦點與真正開始任務。前置禁止完成未包括敏感資料權限檢查，故不可宣稱已具正式安全或任意活動恢復。

來源：GOV.UK [Complete multiple tasks](https://design-system.service.gov.uk/patterns/complete-multiple-tasks/)、[Task list原碼62070ee](https://github.com/alphagov/govuk-frontend/blob/62070ee7343e6b35f3cca7d8bc3524a12fa6219a/packages/govuk-frontend/src/govuk/components/task-list/template.njk)、[GitHub Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)、[Asana依存](https://help.asana.com/s/article/task-dependencies)、[Asana multi-homing](https://help.asana.com/s/article/different-types-of-tasks)。2027-01-03查閱，未執行這些成熟產品。此原型不複製其程式、介面或業務契約。
