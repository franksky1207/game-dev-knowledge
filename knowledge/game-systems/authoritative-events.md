# 權威事件及視覺代理契約

## 核心風險與方法

角色本體呈現、遊戲判定座標和裝飾特效是三個不同責任。純視覺配置應由**原始權威事件及ID**派生，不能改寫位置、碰撞、射程、攻擊來源、次數、時間、傷害或存檔。若同一個召喚實體的真實位置是攻擊原點、範圍或被選為目標的依據，將其圖像偏離真實位置會讓玩家誤解；需要區分位置只屬美術代理的協戰實體，以及獨立移動、有空間判定或可被攻擊的實體。後者如果改實際出生點／移動，應當成**遊戲機制變更**，受正式數值驗證和設計授權拘束，不是介面美化。特效可以跨實體交疊，但玩家必須仍能辨識本體及實際來源。

建議介面資料區分 authoritativePosition、visualAnchor、bodyBounds、sourceId、lifeState；渲染代理不改原事件。若視覺與權威位置分離，需針對每個技能確認呈現如何保留真實命中域和來源；必要使用真實地面錨點或其他清楚一致的提示，不能把整條攻擊路徑移到無對應判定處。保持傷害/命中/控制/事件序及終局相同是純呈現改良的驗收之一。[穩定視覺槽位與小型實驗](../rendering-vfx/stable-visual-slots.md#重疊實體的視覺配置穩定槽位碰撞代理與戰鬥座標分離)提供規劃方法。

## 實碼案例：主人與召喚實體

來源：唯讀2027-01-02查閱公開《萬道學園》main固定SHA [e507a5d](https://github.com/franksky1207/wandao-stories/tree/e507a5de505fdc5c3194847805c6f0f64dbdf2f9)。查詢該固定版本的根目錄 LICENSE 未取得授權文件（404），不推定為開源授權；僅引用可查證連結與通用原理，不複製其正式程式、資料、資產或未授權內容；本庫不替該遊戲作正式裁決。本案例證據屬**原始碼確認**，尚未在正式戰鬥實測新排列或變更任何遊戲檔案。

- [引擎model.mjs L176–185](https://github.com/franksky1207/wandao-stories/blob/e507a5de505fdc5c3194847805c6f0f64dbdf2f9/src/battle/engine/model.mjs#L176-L185)：生成協戰實體時位置未提供就採召喚者原點，穩定ID、ownerId及壽命由權威記錄；L78–84普通召物非敵方合法目標、替身另有目標責任。[geometry.mjs L270–272](https://github.com/franksky1207/wandao-stories/blob/e507a5de505fdc5c3194847805c6f0f64dbdf2f9/src/battle/engine/geometry.mjs#L270-L272)普通召物及特定替身無通行障礙實體，不應只為視覺空間增加真實碰撞。
- [skills.mjs L96](https://github.com/franksky1207/wandao-stories/blob/e507a5de505fdc5c3194847805c6f0f64dbdf2f9/src/battle/engine/skills.mjs#L96)實際有原生移動召物；[L248–258](https://github.com/franksky1207/wandao-stories/blob/e507a5de505fdc5c3194847805c6f0f64dbdf2f9/src/battle/engine/skills.mjs#L248-L258)從召物位置傳出線、扇形、範圍等實際事件，故不能只改真實座標或整條命中幾何來營造不重疊。
- [renderer.mjs L186–190](https://github.com/franksky1207/wandao-stories/blob/e507a5de505fdc5c3194847805c6f0f64dbdf2f9/src/battle/presentation/renderer.mjs#L186-L190)接收提交事件並保留視覺自己的狀態，[L203–209](https://github.com/franksky1207/wandao-stories/blob/e507a5de505fdc5c3194847805c6f0f64dbdf2f9/src/battle/presentation/renderer.mjs#L203-L209)依實體ID呈現持續形象，[L279–287](https://github.com/franksky1207/wandao-stories/blob/e507a5de505fdc5c3194847805c6f0f64dbdf2f9/src/battle/presentation/renderer.mjs#L279-L287)依腳點、投影高度、visibleBounds及anchor繪製，現行主要使用原位置，前後繪製順序不能避免相同錨點遮蔽。若未提供圖片，正式視覺不走舊形狀備援的分支；這是可讀性檢查線索，不等於已證明實際缺圖或任務敵人不可見根因。另見[既有程序化效果](../rendering-vfx/procedural-effects.md#程序化特效00gamedevs-vfx-library)的權威幾何分離原則。

後續可從各類召喚技能的真實事件軌跡、峰值併發及美術包絡，先做少數有代表性的隔離視覺前後圖，明確釐清哪些是純呈現、哪些涉及正式位置與戰鬥判定。此研究只提出技術選項，正式採納與戰鬥平衡仍需使用者裁決。
