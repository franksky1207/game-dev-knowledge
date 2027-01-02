# 自願支線節奏與難度階梯：可理解控制器的隔離實驗

2027-01-02自行建立的兩組合成對照，不使用實際玩家或遊戲數據，不測量心理狀態。目的與成熟來源見[節奏與難度調節](../../knowledge/player-experience/adaptive-pacing.md)。

## 重現

Python 3.12.16標準函式庫，無套件安裝。兩份結果均重跑逐位元相同：

```sh
python3 run.py > /tmp/pacing-results.json
cmp results.json /tmp/pacing-results.json
python3 staircase.py > /tmp/staircase-results.json
cmp staircase-results.json /tmp/staircase-results.json
```

- [run.py](run.py)、[results.json](results.json)：三種合成負荷各100個固定種子，四種候選安排同50件可延期提示；另有未新增提示的對照。300步內每6步到一件提示；固定間隔方法每8步才可送。負荷以任意單位計算，必須活動按共同時間序列進行，任選提示使該步負荷增加20，負荷每步可下降7。若完成全部且負荷歸零便停止，最多額外600步；未送出的提示及終止負荷需報告，不能以少辦事製造優勢。種子為重用相同偽隨機輸入，非真人樣本。結果的P90延遲先在每次模擬內求，再跨100次平均；另保存最壞延遲。
- [staircase.py](staircase.py)、[staircase-results.json](staircase-results.json)：21個離散難度狀態、6種固定能力與三組加減步長，在假設的logistic成功機率下求有限狀態馬可夫鏈的長期分布。停止條件為L1殘差小於1e−13並驗證機率和、平穩期平均實際步長接近零。迭代中發現直接乘轉移矩陣在部分接近週期案例收斂慢，改用保持平穩分布的半步自迴圈迭代；這只作用於解分布的數值方法，不是控制器本身加入暫停。另以合成勝敗序列比較限制估計值與限制可見難度兩種邊界。
- 所有模型單位、偏好與門檻皆為教學假設，不是人類實際最佳值。可選提示無到期限制，實際產品需另驗期限、取消、合併、使用者控制、無障礙與資訊不延誤。禁止因高負荷數字推論玩家需要悄悄更改主線數值或競賽結果。
