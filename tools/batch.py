from extract import *
def selected(area):
    k='/OVR/'+area.upper()+'.OVR'
    d=(root/k[1:]).read_bytes()
    refs={}
    for p in range(4,len(d)-3,4):
        pos=struct.unpack_from('<I',d,p)[0]-BASE+2
        if 2<=pos<len(d) and d[p-4] in (1,2,3,4):
            refs.setdefault(pos,[]).append((p,d[p-4],d[p-3],d[p-2]))
            if d[p-4:p]==bytes([2,0,0,0]) and p+12<=len(d):
                for j in (1,2):
                    q=p+4*j
                    target=struct.unpack_from("<I",d,q)[0]-BASE+2
                    if 2<=target<len(d):refs.setdefault(target,[]).append((q,2,0,j))
    out=[]
    for r in records(k,d):
        # Additional three-way branches, including a null first choice.
        if r['offset'] not in refs:
            pos=r['offset']
            if not ((area.upper()=='AREA1E' and pos in (0x9f6e,0x9f87,0x9f9a,0xb314,0xb32d,0xb340,0xc704,0xc71d,0xc730))
                    or (area.upper()=='AREA1B' and pos in (0x83ca,0x83e5,0x8c7a,0x8c95))
                    or (area.upper()=='AREA4A' and (pos in (0x65fd,0x6620) or 0x687e<=pos<=0x6aad))):continue
            q=d.index(struct.pack('<I',BASE+pos-2))
            assert q%4==0
            refs[pos]=[(q,0,0,0)]
        p,op,who,npc=refs[r['offset']][0]
        r['speaker']=who if op==1 else '%d.%d'%(op,npc)
        r['op']=op
        out.append(r)
    return out
if __name__=='__main__':
    area=sys.argv[1].lower()
    rows=selected(area)
    out={}
    for r,s in zip(rows,(root/(area+'.draft')).read_text('utf8').splitlines(),strict=True):
        if s=='_':continue
        assert r['tokens']==[t.replace('|','＠') for t in re.findall(r'[bi]\d{3}|[ws]\d|[|／％]',s)],(r['id'],r['tokens'],s)
        out[r['id']]=dict(en=s,source_sha256=r['fingerprint'],speaker_id=r['speaker'],status='draft')
    print(len(out),list(out.items())[:1])
    if '--write' in sys.argv:
        p=Path('work/translation/en/'+area+'.en.json')
        dump(p,out | (json.loads(p.read_text('utf8')) if p.exists() else {}))
