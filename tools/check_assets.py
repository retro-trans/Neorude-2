from dialogue import *
import items,books,shared,nrs,ui,systemtext,field,alternates,build
from pac import decompress
def verify():
    meta=json.loads(Path('docs/build.json').read_text('utf8'))
    with Path('work/output/Neorude2-'+meta['version']+'.bin').open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==meta['output']
        fs=files(f)
        def get(name):return read(f,*fs[name])
        def clean(name):return (root/name[1:]).read_bytes()
        for name,info in meta['inventory'].items():
            b=get(name)
            for k,q,p,r in items.table(clean(name)):
                a=struct.unpack_from('<I',b,q)[0]-BASE
                assert info['start']<=a<info['end'] and b[a:b.index(0,a)+1]==items.encoded(k,r),k
            for k,r in books.books():
                if k not in meta['books'][name]:continue
                o=meta['books'][name][k]['offset']
                assert b[o:b.index(0,o)]==books.load(k,r),k
        print('Inventory and books passed')
        for key,(name,*_) in shared.sets.items():
            b=get(name)
            for r,payload in shared.jobs(key,clean(name)):
                loc=meta['shared'][r['id']]
                o=loc['offset']
                assert b[o:o+len(payload)]==payload
                assert all(struct.unpack_from('<I',b,q)[0]==o+(vwf.BASE if key=='common' else BASE) for q in loc['refs'])
        for name in [build.key,'/SLPS_011.12',*('/OVR/'+k+'.OVR' for k in field.bounds)]:
            b=get(name)
            d=clean(name)
            out=bytearray(d)
            if name==build.key:out,report=build.card(d)
            elif name=='/SLPS_011.12':report=systemtext.patch(d,out)
            else:report=field.patch(name,d,out,json.loads(field.path.read_text('utf8')))
            for k,row in report.items():
                o=row['offset']
                assert b[o:b.index(0,o)+1]==out[o:out.index(0,o)+1],k
        print('Shared, system, card and field passed')
        for name,d,b in nrs.scenes():assert get(name)==b
        assert nrs.checked==meta['scenes']
        for name,d,b,log in ui.update():
            assert get(name)==b
            for k in log:
                o=struct.unpack_from('<I',b,4+int(k)*4)[0]
                l,size=struct.unpack_from('<II',b,o-16)
                assert len(decompress(b[o+16:o+16+size]))==l
        for key,info in meta['movies'].items():
            l,n=fs['/STR/'+key+'.STR']
            f.seek(l*2352)
            assert hashlib.sha256(f.read(n//2048*2352)).hexdigest()==info['sha256']
        print('Scenes, UI and movies passed')
        extras=json.loads(Path('work/translation/en/alternates.en.json').read_text('utf8'))
        table=get('/SLPS_011.12')[0x38fc:0x39dc]
        areas={name:get(name) for name in meta['inventory']}
        for r in alternates.rows():
            v=extras.pop(r['id'])
            assert v['source_sha256']==r['fingerprint']
            h,expected=layout(v['en'])
            loc=meta['alternates'][r['id']]
            b=areas['/OVR/'+r['id'].split(':')[0]]
            p=loc['offset']
            raw=b[p:b.index(0,p)]
            assert p==r['offset'] and b[p-2:p]==h and len(raw)==loc['length']<=loc['capacity']
            assert (unpack(raw[1:],table) if loc['packed'] else raw)==expected,r['id']
            assert r['tokens']==[t.replace('|','＠') for t in re.findall(r'[bi]\d{3}|[ws]\d|[|／％]',v['en'])]
        assert not extras
        print('464 alternate slots verified')
if __name__=='__main__':verify()
