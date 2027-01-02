# 文檔引用定位、校正目標與版本漂移

原創 Node 確定性模型，三段虛構文字、穩定block ID、段落內容SHA、code point位置及exact/prefix/suffix；執行 node anchor.mjs，[結果](results.json)，無外部程式、資料或網路。

- 同版本與段落重排：穩定ID加內容hash及位置驗證仍找到。
- 在原段落插入文字：同上下文唯一匹配僅是候選，需要重新確認，並非自動授權修改。
- 同段落完整重複→2個候選，標歧義；修改目標字、修改後文或原段落刪除均拒絕自動定位。即使別段落有相同詞，也不默默跳去那段。
- 混合繁中與emoji時，同文字「正確資料」的UTF-16 offset=11、code point=9、grapheme=8；錯用code point當JS字串slice索引，得到「標：正確」，不是真正引用。

模型使用段落hash判定版本、exact及短上下文判定候選，保守策略可能降低可自動重定位覆蓋率；不測HTML文字正規化、PDF閱讀順序、模糊檢索、DOM Range、實際Hypothesis或完整W3C規範相容。對人工閱讀，模糊比對可提供候選；對內容修正，需要比對最新正式文件和明確選定目標。

正式知識：[產物與來源可追溯](../../knowledge/ai-engineering/artifact-provenance.md)。
