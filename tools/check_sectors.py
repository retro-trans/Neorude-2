"""Check sector ownership and unchanged audio independently of the builder."""
from extract import *
import collections
from build import sector
def verify():
    m=json.loads(Path('docs/build.json').read_text('utf8'))
    image=Path('work/output/Neorude2-'+m['version']+'.bin')
    assert image.stat().st_size==src.stat().st_size
    stats=collections.Counter()
    with src.open('rb') as f,image.open('rb') as g:
        fs=files(f)
        assert fs==files(g)
        owner={l+j:k for k,(l,n) in fs.items() for j in range((n+2047)//2048)}
        f.seek(0)
        g.seek(0)
        for i in range(image.stat().st_size//2352):
            a,b=f.read(2352),g.read(2352)
            if a==b:continue
            k=owner[i]
            stats[k]+=1
            assert a[:24]==b[:24] and not (a[18]&4),(k,i)
            if k.endswith('.STR'):
                assert k in ('/STR/NR2OP.STR','/STR/NR2ED.STR') and a[18]&127==72
                assert a[:36]==b[:36] and sector(b)==b
            else:assert sector(b)==b
    print('Changed sectors',sum(stats.values()),'in',len(stats),'files')
    if '--write' in sys.argv:dump('docs/sectors.json',dict(version=m['version'],files=stats))
if __name__=='__main__':verify()
