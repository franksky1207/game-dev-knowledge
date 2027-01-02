#!/usr/bin/env python3
"""Small regression fixtures for the two lightweight read-only tools."""
import importlib.util
import tempfile
from pathlib import Path
import subprocess
import sys
import unittest

HERE=Path(__file__).resolve().parent
def load(name, filename):
    spec=importlib.util.spec_from_file_location(name,HERE/filename)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

check=load("check","check-doc-links.py")
search=load("search","search-knowledge.py")

class KnowledgeTools(unittest.TestCase):
    def test_duplicate_slug_and_parentheses(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            (root/'README.md').write_text('# alpha\n# alpha-1\n# alpha\n[one](#alpha)\n[two](#alpha-1)\n[three](#alpha-2)\n[example](a(b).md)\n',encoding='utf-8')
            (root/'a(b).md').write_text('# a\n',encoding='utf-8')
            args=[sys.executable,str(HERE/'check-doc-links.py'),'--root',td,'--coverage']
            self.assertEqual(subprocess.run(args,capture_output=True).returncode,0)
            (root/'README.md').write_text((root/'README.md').read_text()+'\n[broken](#alpha-3)\n[missing](c(d).md)\n',encoding='utf-8')
            fail=subprocess.run(args,capture_output=True,text=True)
            self.assertNotEqual(fail.returncode,0)
            self.assertIn('missing Markdown anchor #alpha-3',fail.stdout)
            self.assertIn('missing c(d).md',fail.stdout)
    def test_excerpt_exact_fence_bounds(self):
        body='# A\nfirst\n```\n# not a heading\nneedle 原文\n```\n## B\nneedle outside\n'
        a,b,excerpt=search.evidence_excerpt(body,1,'needle 原文',3)
        self.assertEqual(body.splitlines()[a-1:b],excerpt)
        self.assertLess(b,7)
        self.assertTrue(any('needle 原文' in x for x in excerpt))
        self.assertLessEqual(len(excerpt),3)
    def test_excerpt_empty_and_short(self):
        self.assertEqual(search.evidence_excerpt('',1,'a',3),(0,0,[]))
        self.assertEqual(search.evidence_excerpt('# heading\n內容\n',1,'內容',20),(1,2,['# heading','內容']))
    def test_invalid_excerpt_bound(self):
        r=subprocess.run([sys.executable,str(HERE/'search-knowledge.py'),'--evidence-lines','21','查詢'],capture_output=True,text=True)
        self.assertNotEqual(r.returncode,0)
        self.assertIn('evidence-lines must be 0..20',r.stderr)

if __name__=="__main__": unittest.main()
