from dialogue import *
sets={'atbattle':('/OVR/ATBATTLE.OVR',0x2a0,0x468,20),'battle':('/OVR/BATTLE.OVR',0xcf0,0xf78,25),
      'locations':('/OVR/DEMO.OVR',0x3ec,0x9430,12),'common':('/SLPS_011.12',0x90a76,0x913bb,89)}
def jobs(key,data,create=False):
    path=Path('work/translation/en/'+key+'.en.json')
    name,lo,hi,n=sets[key]
    rows=[r for r in records(name,data) if lo<=r['offset']<=hi]
    assert len(rows)==n
    if create:
        lines=(root/(key+'.txt')).read_text('utf8').splitlines()
        if key=='common':
            repeat=lines[9:38]
            repeat[3]='A door...? It has no knob|or anything...'
            lines=lines[:41]+repeat+lines[41:]
        trans={r['id']:dict(en=s,source_sha256=r['fingerprint'],status='draft') for r,s in zip(rows,lines,strict=True)}
    else:trans=json.loads(path.read_text('utf8'))
    todo=[]
    for r in rows:
        v=trans[r['id']]
        assert v['source_sha256']==r['fingerprint']
        s=v['en']
        assert re.findall(r'[ib]\d{3}|＠',s.replace('|','＠'))==r['tokens'],(r['id'],s,r['tokens'])
        if key=='common':
            h,b=layout(s)
            todo.append((r,h+b+b'\0'))
        else:
            chunks=[]
            for part in s.split('|'):
                if not part:chunks.append(b'');continue
                h,b=layout(part)
                assert h[1]==1,(s,h)
                chunks.append(b)
            todo.append((r,'＠'.encode('cp932').join(chunks)+b'\0'))
    if create:dump(path,trans)
    return todo

def insert(key,data,out,create=False):
    name,lo,hi,n=sets[key]
    todo=jobs(key,data,create)
    if key=='common':
        assert data[lo-2:data.index(0,hi)+1]==out[lo-2:data.index(0,hi)+1]
        modified,log=relocate(name,data,todo,base=vwf.BASE)
        for j,(a,b) in enumerate(zip(data,modified)):
            if a!=b:
                assert out[j]==a
                out[j]=b
        return log
    base=lo
    log={}
    for r,b in todo:
        p=r['offset']
        if key=='locations' and p>=0x48c:
            t=p
            limit=data.index(0,p)+1
            refs=[]
        else:
            t=base
            base=(base+len(b)+3)&~3
            limit=0x48c if key=='locations' else data.index(0,hi)+1
            refs=[m.start() for m in re.finditer(re.escape(struct.pack('<I',BASE+p)),data) if m.start()%4==0]
            assert refs,r['id']
            for ptr in refs:struct.pack_into('<I',out,ptr,BASE+t)
        assert t+len(b)<=limit,(key,r['id'],t+len(b)-limit)
        assert data[t:t+len(b)]==out[t:t+len(b)]
        out[t:t+len(b)]=b
        log[r['id']]=dict(offset=t,refs=refs)
    return log
if __name__=='__main__':
    for key,(name,*_) in sets.items():
        d=(root/name[1:]).read_bytes()
        print(key,len(insert(key,d,bytearray(d),'--write' in sys.argv)))
