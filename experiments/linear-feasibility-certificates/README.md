# 線性不可行證書與求解容差

依賴：本次現成本機 Python3.12、SciPy1.17.0（其 `_highspy._core` 公布 HiGHS1.8.0）。沒有安裝新依賴，`python check.py` 輸出 `results.json`，兩次逐字一致。

用 Fraction 原始不等式 x≤1−10^-k、x≥1；首式分別乘正數 1、1000、1000000，證書 (1/s,1)。對所有模型先做精確乘數驗證和無效證書反例，再將同原始係數獨立轉成 binary64 執行 HiGHS。若回傳見證，依原始係數用精確分數重查；另查浮點輸入本身的精確證書是否成立，以區分輸入捨入和求解容差。10個差量、3尺度、2容差合計60呼叫。另有可行正控制及2x=1的整數/實數鬆弛反例。

非正式任何遊戲模型、非大模型效能基準、非通用 MILP proof checker。此實驗驗證明確構造的證書，不實作尋找任意不可行證書的演算法。來源與版本：[Farkas lecture](https://cs.uwaterloo.ca/~r5olivei/courses/2024-spring-cs466/lecture-notes/lecture11/)、[HiGHS KKT](https://ergo-code.github.io/HiGHS/stable/guide/kkt/)、[SciPy v1.17.0](https://github.com/scipy/scipy/tree/v1.17.0/scipy/optimize) BSD3、HiGHS MIT。
