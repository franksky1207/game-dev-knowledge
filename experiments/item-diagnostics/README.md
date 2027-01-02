# 合成列聯表、試題鑑別及不確定性

自製無依賴數學反例測試，連回[題庫品質量測](../../knowledge/education-learning/item-diagnostics.md)。沒有真實作答、學生、班級或人口資料，不擬合IRT，也不進行真實DIF判定。

```sh
python3 item-diagnostics.py --output /tmp/item-diagnostics.results.json
cmp item-diagnostics.results.json /tmp/item-diagnostics.results.json
```
本輪 Python 3.12.16。結果保留各層2×2列聯表、共同50/50參照權重、Mantel-Haenszel共通勝算比 A/B、100個人造觀測的獨立及正負相關計算、Wilson區間、2PL人造曲線與尺度檢查。

- 組成差異製造40%對70%的正答差異，分層後兩者55%、MH OR 1。
- 兩版難度原始排序70%對40%與低高兩層差異反轉，共同層權重50%對60%。
- 100個人造觀測，本題與其餘題分數完全獨立的item-rest相關為0，將自己含入總分時機械相關1/3；答題方向顛倒的相關符號轉負；全答對時變異為0，相關為null。
- 9/10、90/100、900/1000的正答率皆90%，Wilson 95%區間顯著不同。
- 3組2PL斜率共用50%正答交界卻有不同資訊量；45組尺度平移或比例重參數化的不變式均通過。

詳[JSON](item-diagnostics.results.json)。這些反例是為說明數學事實而構造，不能將其當作真實教育研究。
