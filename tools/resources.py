"""Link each source file and extracted run to its disposition without shipping dialogue."""
from alternates import *
from collections import Counter
from items import trans_path
from books import books
def report():
    meta=json.loads(Path('docs/build.json').read_text('utf8'))
    archives=json.loads(Path('docs/archives.json').read_text('utf8'))
    scan=json.loads(Path('docs/inventory.json').read_text('utf8'))
    extra=json.loads(Path('work/translation/en/alternates.en.json').read_text('utf8'))
    classes={k:group for group in ('changes','dialogue','field','shared','system') for k in meta[group]}
    classes.update({k:'alternate in original slot' for k in extra})
    out={}
    for name,entry in scan.items():
        file=root/name[1:]
        if name.endswith('.PAC'):
            data=archives[name[1:]]
            category='archive'
            if name in meta['ui']:category='English texture replacement'
            elif data.get('timed'):category='English timed dialogue'
            elif set(data)=={'VH','VB'}:category='audio bank'
            out[name]=dict(category=category,entries=sum(v for k,v in data.items() if k!='timed'))
        elif name.endswith('.STR'):out[name]=meta['movies'].get(file.stem,dict(category='English logo'))
        elif name.endswith('.XDM'):out[name]=dict(category='XA stream, audio retained',speech_review='see docs/speech.json and coverage.md')
        elif name.endswith('.BIN'):out[name]=dict(category='15-bit words, no confirmed script',format='unresolved')
        elif name.endswith('.DAT'):out[name]=dict(category='English staff roll and illustrations')
        elif name=='/SYSTEM.CNF':out[name]=dict(category='boot configuration')
        else:
            d=file.read_bytes()
            srcrows=list(records(name,d))
            spans=[]
            if name.startswith('/OVR/AREA'):
                spans=[(p,p+len(b),'inventory') for _,_,p,b in table(d)]
                spans+=[(v['offset'],v['offset']+v['capacity'],'pages') for v in meta['books'][name].values()]
            counts=Counter()
            audit={}
            for row in srcrows:
                k=row['id']
                p=row['offset']
                kind=classes.get(k) or next((kind for a,b,kind in spans if a<=p<b),None)
                if kind is None:
                    if file.stem=='SCENE' and p>=0xb900:kind='English sample'
                    elif name=='/SLPS_011.12' and p in (0x25f0,0x9598c):kind='digits or BGM'
                    elif not row['jp'].strip():kind='spacing'
                    else:
                        assert len(row['jp'])<=3,k
                        kind='apparent binary match'
                    audit[k]=kind
                counts[kind]+=1
            assert sum(counts.values())==entry['total'],name
            out[name]=dict(category='executable or overlay',runs=counts,exceptions=audit)
    assert len(out)==111 and len(archives)==69
    return dict(version=meta['version'],files=out)
if __name__=='__main__':
    data=report()
    print(len(data['files']),'disc files classified')
    if '--write' in sys.argv:dump('docs/resources.json',data)
