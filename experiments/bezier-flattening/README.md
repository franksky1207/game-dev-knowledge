# Bézier 曲線離散化幾何與同參數誤差

現成本機 Python3.12、NumPy2.3.5、Matplotlib3.10.8；`python check.py` 輸出 `results.json` 並生成 `comparison.png`，JSON重跑cmp一致，圖實際檢視。五種原創曲線，對無限端點直線、有限端點線段、同參數Bernstein控制差三種遞迴細分方法與自推導二階導數Wang固定步法比較。獨立以原控制點於每段1001參數採樣，計到該有限線段與同t線性位置誤差。另映射x×10與y×2驗世界容差不直接等於螢幕容差。

本例為普通浮點控制值與數值採樣，非通用精確幾何驗證器，不執行外部工具、實際渲染程式、碰撞、導航或正式產品流程。

來源：[lyon_geom1.0.20固定原碼 MIT/Apache2](https://github.com/nical/lyon/blob/ee33f833d4db57fc1946ed81c105f8fb582dce65/crates/geom/src/cubic_bezier.rs)、[Skia固定原碼 BSD-style](https://skia.googlesource.com/skia/%2B/fd708655ae4a2e410fcdf72f3ab224f9e27d1268/src/gpu/tessellate/GrStencilPathShader.cpp)。
