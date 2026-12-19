import csv, json, sys, unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import prospect as p

class TestProspect(unittest.TestCase):
    def test_packet(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            rows=[{'state':s,'url':'https://example.org/'+u,'text':'sample'} for s,u in [('unique','a'),('duplicate','b'),('unique','sitemap.xml'),('error','d')]]
            (root/'pages.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows),encoding='utf-8')
            self.assertEqual(p.packet(root,root/'out')['source_pages'],1)
            self.assertEqual(json.loads((root/'out/agent.json').read_text(encoding='utf-8'))['pages'][0]['text'],'sample')
            self.assertEqual(list(p.read_rows(root/'out/review.csv')),[])
            with self.assertRaises(FileExistsError):
                p.packet(root,root/'out')

    def test_audit(self):
        with TemporaryDirectory() as d:
            today,old=Path(d)/'today.csv',Path(d)/'old.csv'
            row={k:'test' for k in p.FIELDS}
            row.update(verified='yes',checked_on='2026-01-05',role_url='https://example.org/team',authority_url='https://example.org/role',business_url='https://example.org/contact')
            for path,rows in [(old,[dict(row,person_id='OLD',checked_on='2026-01-03')]),(today,[row,row,dict(row,person_id='old'),dict(row,verified='no'),dict(row,business_url=''),dict(row,authority_url='bad'),dict(row,checked_on='')])]:
                with path.open('w',newline='',encoding='utf-8') as f:
                    w=csv.DictWriter(f,fieldnames=p.FIELDS)
                    w.writeheader()
                    w.writerows(rows)
            self.assertEqual(p.audit(today,date(2026,1,5),old),dict(date='2026-01-05',goal=100,accepted=1,remaining=99,repeat=2,pending=3,other_date_or_missing=1))
