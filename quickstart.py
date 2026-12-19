"""Deep Crawl: verify the offline demo in a fresh folder, with no third-party packages."""
import csv
import json
import subprocess
import sys
from pathlib import Path
from tempfile import mkdtemp

def main():
    root = Path(__file__).resolve().parent
    out = Path(mkdtemp(prefix='run-check-', dir=root))
    raw, ready = out/'crawl', out/'review'
    for script, args in [('explore.py', ['--demo','--out',raw]),
                         ('prospect.py',['pack',raw,ready])]:
        subprocess.run([sys.executable,'-B',root/'scripts'/script,*args], check=True)
    report = json.loads((raw/'health.json').read_text(encoding='utf-8'))['final']
    packet = json.loads((ready/'agent.json').read_text(encoding='utf-8'))
    if len(packet['pages']) != 21 or report['duplicate'] != 1 or report['errors'] != 1:
        raise RuntimeError('Unexpected demo counts. See '+str(raw/'health.json'))
    for path in (ready/'index.txt',ready/'review.csv',raw/'map.html',root/'sales.html'):
        if path.stat().st_size == 0:
            raise RuntimeError('Empty file: '+str(path))
    for i, page in enumerate(packet['pages'],1):
        parts=sorted((ready/'chat').glob(f'{i:03d}-*.txt'))
        if not parts or not all(page['url'] in p.read_text(encoding='utf-8') for p in parts):
            raise RuntimeError('Missing chat source: '+page['url'])
    # Exercise daily counts with fictional rows, leaving the real review template empty.
    sample = out/'demo-only.csv'
    with (ready/'review.csv').open(encoding='utf-8-sig') as f:
        header = next(csv.reader(f))
    with sample.open('x', encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        for key, status in [('A','yes'),('A','yes'),('B','no'),('C','yes')]:
            w.writerow([key,'示例公司','演示'+key,'示例职位','示例职责',
                        'https://example.org/role','https://example.org/team',
                        'https://example.org/contact','2026-01-01',status])
    daily = out/'demo-daily.html'
    counts = json.loads(subprocess.check_output([sys.executable,'-B',root/'scripts'/'prospect.py',
                        'count',sample,'--day','2026-01-01','--html',daily]))
    if [counts[k] for k in ('accepted','pending','repeat','remaining')] != [2,1,1,98]:
        raise RuntimeError('Check demo daily counts')
    daily.write_text(daily.read_text(encoding='utf-8').replace('拓客日报','拓客日报 · 模拟数据'),encoding='utf-8')
    print('Sample report:',daily)
    print('PASS: 21 demo pages, 1 intentional duplicate, 1 intentional 404.')
    print('Open',root/'sales.html')
    print('Import',ready/'agent.json')

if __name__ == '__main__':
    main()
