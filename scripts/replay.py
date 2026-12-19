"""Replay one recorded scheduling decision locally, without fetching site content."""
from pathlib import Path
import json
from types import SimpleNamespace
from frontier import Frontier, rank

def load():
    return json.loads((Path(__file__).resolve().parents[1] / 'cases' / 'snapshot.json').read_text(encoding='utf8'))

def ordered(case, focus):
    # The candidate order, depth and link hints are held fixed across both runs.
    q=Frontier(SimpleNamespace(pages=6))
    q.cap=1000
    entries=[]
    for path, depth, hint in case['candidates']:
        url=case['site']+path
        entries.append((url,depth,rank(url, focus, {url:hint})))
    for url,depth,score in sorted(entries,key=lambda obj:-obj[2]):
        if not q.push(url,depth,'',score):
            raise ValueError('duplicate URL or queue limit')
    result=[]
    while q:
        result.append(q.pop()[0][len(case['site']):])
    return result

def summary():
    case=load()
    base=ordered(case,'')
    focused=ordered(case,'partner')
    if focused[:4] != case['visited']:
        raise ValueError('ranking no longer reproduces the recorded visits')
    return {'candidates':len(base),'focus':'partner','results':[
        {'url':case['site']+path,'baseline':base.index(path)+1,'focused':focused.index(path)+1}
        for path in case['visited']]}

if __name__=='__main__':
    print(json.dumps(summary(),indent=2))
