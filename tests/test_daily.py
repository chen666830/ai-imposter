"""Smoke test the same offline flow used by the quick start guide."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class DailyTest(unittest.TestCase):
    def test_quickstart(self):
        project = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ('quickstart.py', 'sales.html'):
                shutil.copy(project/name, root/name)
            shutil.copytree(project/'scripts', root/'scripts')
            subprocess.run([sys.executable, root/'quickstart.py'], check=True)
            run, = root.glob('run-check-*')
            html = (run/'demo-daily.html').read_text(encoding='utf-8')
            self.assertIn('模拟数据', html)
            self.assertIn('还差人数<b>98</b>', html)
            self.assertNotIn('example.org', html)
            report = json.loads((run/'crawl/health.json').read_text(encoding='utf-8'))
            self.assertEqual(report['second']['new_unique'], 13)
            self.assertEqual(report['errors'], {'HTTP 404': 1})
            self.assertEqual(len((run/'review/review.csv').read_text(encoding='utf-8-sig').splitlines()), 1)
