#!/usr/bin/env python3
"""Original synthetic DOCX/HTML structure comparison via an already installed Pandoc."""
import collections, json, pathlib, struct, subprocess, tempfile, xml.etree.ElementTree as ET, zipfile, zlib
def run(args,cwd,data=None):
    return subprocess.run(["pandoc",*args],input=data,text=True,cwd=cwd,check=True,capture_output=True).stdout
def png():
    def c(tag,data):return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
    # 8×8 two-tone synthetic geometry, not an image-model or external asset.
    raw=b"".join(b"\0"+bytes([80,160,220]*4+[240,200,80]*4) for _ in range(8))
    return b"\x89PNG\r\n\x1a\n"+c(b"IHDR",struct.pack(">IIBBBBB",8,8,8,2,0,0,0))+c(b"IDAT",zlib.compress(raw))+c(b"IEND",b"")
source=r"""---
title: 結構化原型資料
lang: zh-TW
---

# 第一章：推理 {#proof-chapter}

這是一段 **重要**、*可忽略* 不同語意的文字。公式 $x^2+1$。跨頁引用見 [章節](#proof-chapter)，[示意](https://example.invalid/guide_(v2))。

## 附加圖示

![藍黃區塊的比較，左藍右黃](shape.png)

| 欄位 | 假資料 |
|:---|---:|
| 樣本 | 14 |
| 合計 | 20 |

\[
\frac{1}{2} = 0.5
\]

1. 第一選項
   - 內層項目
   - 第二內層
2. 第二選項

腳注示範[^demo]。

[^demo]: 這是腳注的文字。

```text
# 這是程式文字，不是標題
<literal> & percent 100%
```
"""
# Pandoc's markdown extension identifies $...$ display math reliably.
source=source.replace("\\[","$$").replace("\\]","$$")
def walk(x):
    if isinstance(x,dict):
        if "t" in x:yield x
        for y in x.values():yield from walk(y)
    elif isinstance(x,list):
        for y in x:yield from walk(y)
def keycounts(ast):
    kinds=("Header","Strong","Emph","Link","Image","Table","Math","OrderedList","BulletList","Note","CodeBlock")
    cnt=collections.Counter(n["t"] for n in walk(ast))
    return {k:cnt[k] for k in kinds}
def details(ast):
    return {"header_ids":[n["c"][1][0] for n in walk(ast) if n["t"]=="Header"],
            "math":[[n["c"][0]["t"],n["c"][1]] for n in walk(ast) if n["t"]=="Math"],
            "links":[n["c"][2][0] for n in walk(ast) if n["t"]=="Link"],
            "image_alt":[[i.get("c") for i in n["c"][1] if i.get("t")=="Str"] for n in walk(ast) if n["t"]=="Image"],
            "markdown_ast_version":ast["pandoc-api-version"]}
def inspect(docx):
    ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main","m":"http://schemas.openxmlformats.org/officeDocument/2006/math"}
    with zipfile.ZipFile(docx) as z:
        root=ET.fromstring(z.read("word/document.xml"))
        prefix="{"+ns["w"]+"}"
        bookmarks=[x.get(prefix+"name") for x in root.findall(".//w:bookmarkStart",ns)]
        internal=[x.get(prefix+"anchor") for x in root.findall(".//w:hyperlink",ns) if x.get(prefix+"anchor")]
        return {"bookmarks":bookmarks,"internal_hyperlink_anchors":internal,"missing_internal_bookmark_targets":[x for x in internal if x not in bookmarks],"package_parts":len(z.namelist()),"table_count":len(root.findall(".//w:tbl",ns)),
                "office_math_count":len(root.findall(".//m:oMath",ns)),
                "footnotes_part":"word/footnotes.xml" in z.namelist(),"media_parts":sum(p.startswith("word/media/") for p in z.namelist()),
                "text_has_zh":"推理" in "".join(t.text or "" for t in root.findall(".//w:t",ns))}
with tempfile.TemporaryDirectory() as d:
    f=pathlib.Path(d);(f/"shape.png").write_bytes(png());(f/"input.md").write_text(source,encoding="utf8")
    fmt="markdown+tex_math_dollars+footnotes+pipe_tables"
    ast=json.loads(run(["--from",fmt,"--to","json","input.md"],d))
    run(["--from",fmt,"--to","docx","-o","out.docx","input.md"],d)
    after=json.loads(run(["--from","docx","--to","json","out.docx"],d))
    run(["--from",fmt,"--to","html","-s","--mathml","-o","out.html","input.md"],d)
    ah=json.loads(run(["--from","html","--to","json","out.html"],d))
    result={"pandoc_version":run(["--version"],d).splitlines()[0],
            "input_counts":keycounts(ast),"docx_roundtrip_counts":keycounts(after),"html_roundtrip_counts":keycounts(ah),
            "input":details(ast),"docx_roundtrip":details(after),"html_roundtrip":details(ah),
            "docx_package":inspect(f/"out.docx"),
            "roundtrip_missing_heading_targets":[x for x in details(after)["links"] if x.startswith("#") and x[1:] not in details(after)["header_ids"]]}
    print(json.dumps(result,ensure_ascii=False,indent=2))
