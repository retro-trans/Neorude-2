from dialogue import *

def inspect(query):
    build=json.loads(Path('docs/build.json').read_text('utf8'))
    trans={}
    for path in Path('work/translation/en').glob('area*.en.json'):
        trans.update(json.loads(path.read_text('utf8')))
    for group in ('field','system','common','battle','atbattle','locations','alternates'):
        trans.update(json.loads(Path(f'work/translation/en/{group}.en.json').read_text('utf8')))
    for group in ('scenes','items','ui','subtitles'):
        t=json.loads(Path(f'work/translation/en/{group}.en.json').read_text('utf8'))
        for k,v in t.items():
            label=v['en'] if group=='items' else str(v)
            if query.casefold() in (k+' '+label).casefold():print(build['version'],group,k,label)
    image=Path('work/output/Neorude2-'+build['version']+'.bin')
    with image.open('rb') as f:
        fs=files(f)
        table=read(f,*fs['/SLPS_011.12'])[0x38fc:0x39dc]
        for path in [*sorted((root/'OVR').glob('*.OVR')),root/'SLPS_011.12']:
            k='/'+path.relative_to(root).as_posix()
            d=None
            for r in records(k,path.read_bytes()):
                rid=r['id']
                event=build['dialogue'].get(rid)
                change=build['changes'].get(rid)
                en=(change or trans.get(rid,{})).get('en','')
                if query.casefold() not in (rid+' '+r['jp']+' '+en).casefold():continue
                print(build['version'],rid,r['jp'][:100],en)
                meta=event or change
                if not meta:continue
                if d is None:d=read(f,*fs[k])
                a=meta['offset']
                assert all(struct.unpack_from('<I',d,p)[0]==BASE+a for p in meta['refs'])
                print('target',hex(a),'refs',*[hex(p) for p in meta['refs']])
                if event:
                    h,b=layout(en)
                    assert d[a:a+3]==h+b'\xfe'
                    assert unpack(d[a+3:d.index(0,a+3)],table)==b
                    print('cells',*h,'verified')
                else:
                    from build import card_text
                    assert d[a:d.index(0,a)]==card_text(en)
                    print('card verified')
if __name__=='__main__':inspect(sys.argv[1])
