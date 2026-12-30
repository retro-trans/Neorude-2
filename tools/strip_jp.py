"""Validate and export all English-only area records, keeping editorial changes."""
from batch import selected
from dialogue import *

def export(path,write):
    rows={r['id']:r for r in selected(path.name.split('.')[0])}
    clean={}
    for k,v in json.loads(path.read_text('utf8')).items():
        r=rows[k]
        assert v['source_sha256']==r['fingerprint'],k
        s=v['en']
        assert r['tokens']==[t.replace('|','＠') for t in re.findall(r'[bi]\d{3}|[ws]\d|[|／％]',s)],k
        assert layout(s)[0][1]<=4,k
        clean[k]={key:v[key] for key in ('en','source_sha256','speaker_id','status')}
    if write:dump(path,clean)
    return len(clean)
if __name__=='__main__':
    area=next((x.lower() for x in sys.argv[1:] if x.lower().startswith('area')),'area*')
    paths=sorted(Path('work/translation/en').glob(area+'.en.json'))
    assert paths
    print(sum(export(p,'--write' in sys.argv) for p in paths),'English events')
