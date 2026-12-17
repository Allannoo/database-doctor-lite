from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


def run(*a):
    return subprocess.run([sys.executable,'-B',str(ROOT/'src/doctor.py'),*map(str,a)],
                          cwd=ROOT, capture_output=True, timeout=8)


class FreeTests(unittest.TestCase):
    def test_examples(self):
        for name,expected in [('demo',0),('clean',0),('pg_dump',0),('incomplete',2)]:
            with self.subTest(name=name):
                p=run('examples/'+name+'.sql','--lang','en')
                self.assertEqual(p.returncode,expected,p.stderr)
                d=json.loads(p.stdout)
                self.assertEqual(d['edition'].lower(),'free')
                self.assertEqual(d['scope'],'static-ddl')
                self.assertEqual(len(d['sources']),1)
                if name=='demo':
                    self.assertTrue({'PK001','FK002'}<={f['rule'] for f in d['findings']})
                if name=='clean':
                    self.assertEqual(d['summary']['findings'],0)

    def test_html_markdown_and_sarif(self):
        for lang in ('ru','en'):
            for fmt,needle in (('html',b'<!doctype html>'),('markdown',b'Database Doctor Lite'),
                               ('sarif',b'2.1.0')):
                with self.subTest(lang=lang,fmt=fmt):
                    p=run('examples/demo.sql','--lang',lang,'--format',fmt)
                    self.assertEqual(p.returncode,0,p.stderr)
                    self.assertIn(needle.lower(),p.stdout.lower())

    def test_safe_paths_and_never_overwrite(self):
        self.assertEqual(run('examples').returncode,2)
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'report.html'
            p=run('examples/demo.sql','--format','html','-o',out)
            self.assertEqual(p.returncode,0,p.stderr)
            before=out.read_bytes()
            self.assertEqual(run('examples/clean.sql','--format','html','-o',out).returncode,2)
            self.assertEqual(out.read_bytes(),before)
            bad=Path(d)/'large.sql'
            with bad.open('wb') as f: f.truncate(16*1024*1024+1)
            self.assertEqual(run(bad).returncode,2)

    def test_pro_options_not_included(self):
        for args in [('--license','show'),('--sqlite','data.db'),('--profile','test.json'),
                     ('examples/clean.sql','examples/demo.sql')]:
            self.assertEqual(run(*args).returncode,2)


if __name__=='__main__':
    unittest.main()
