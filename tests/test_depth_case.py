import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class DepthCase(unittest.TestCase):
    def test_documented_paths(self):
        for limit in (8, 9):
            run = json.loads((ROOT / f"cases/depth-{limit}.json").read_text())
            steps = run["steps"]
            self.assertEqual(len(steps), 12)
            self.assertEqual(run["final"]["errors"], 0)
            self.assertEqual(sum("/tag/" in r["url"] for r in steps), 11-limit)
            target = run["target"]
            self.assertEqual(target["depth"], 9)
            self.assertTrue(target["url"].endswith("/page/10/"))
            self.assertTrue(target["parent"].endswith("/page/9/"))
            if limit == 8:
                self.assertEqual(target["remaining"], "depth")
                self.assertNotIn(target["url"], [r["url"] for r in steps])
            else:
                self.assertEqual(steps[10], target)
                by_url = {r["url"]:r for r in steps}
                cursor = target
                for i in range(9, 0, -1):
                    self.assertEqual(cursor["depth"], i)
                    cursor = by_url[cursor["parent"]]
                self.assertEqual(cursor, steps[0])
