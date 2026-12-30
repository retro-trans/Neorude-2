from disc import *
import re,struct,sys
BASE=0x800b30dc
SHA='9d6582d7186a2eb4c4032c3fd298d2a52e8877d96a94559cbb9fba78134c30cf'
root=Path('work/source')
pair=rb'[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]'
runs=re.compile(rb'(?:'+pair+rb'|[bi][0-9]{3}|[ws][0-9])+\x00')
def records(k,d):
    refs={}
    for i in range(4,len(d)-3,4):
        a=struct.unpack_from('<I',d,i)[0]-BASE
        if 0<=a<len(d)-2 and d[i-4]==1:
            refs.setdefault(a+2,[]).append([i,d[i-3]])
    for m in runs.finditer(d):
        pos=m.start()
        try: jp=m[0][:-1].decode('cp932')
        except UnicodeError:continue
        if not re.search('[ぁ-ヿ一-龯０-９Ａ-Ｚ！？・・％＠　]',jp): continue
        category='candidate'
        if pos in refs and k.startswith('/OVR/AREA'):category='event'
        elif k=='/OVR/DEMO.OVR' and pos<0x4e8:category='card'
        elif len(jp)<2 and (Path(k).stem,pos) not in {('AREA2A',0x86d1),('AREA2A',0x86d6),('AREA2A',0x7600),('AREA4B',0x6828)}:continue
        yield dict(id=Path(k).name+':%06x'%pos,offset=pos,kind=category,
                   fingerprint=hashlib.sha256(m[0]).hexdigest(),jp=jp,
                   header=d[pos-2:pos].hex(),refs=refs.get(pos,[]),
                   tokens=re.findall(r'[bi][0-9]{3}|[ws][0-9]|[＠／％]',jp))
def dump(p,obj):
    Path(p).write_text(json.dumps(obj,indent=1,ensure_ascii=False),'utf8')
def scan(write):
    allrows=[]
    report={}
    with src.open('rb') as f:
        if write:assert hashlib.file_digest(f,'sha256').hexdigest()==SHA
        for k,(l,n) in files(f).items():
            r=report[k]=dict(lba=l,size=n)
            if k.endswith(('.STR','.XDM')):
                r['status']='unreviewed stream'
                continue
            if k.endswith(('.PAC','.BIN','.DAT')):
                r['status']='unresolved assets'
                if k.endswith('.PAC'):
                    if write:
                        p=root/k[1:]
                        p.parent.mkdir(exist_ok=True,parents=True)
                        p.write_bytes(read(f,l,n))
                    d=read(f,l,min(8192,n))
                    count=int.from_bytes(d[:4],'little')
                    if 0<count<2047:
                        offsets=struct.unpack_from('<%dI'%count,d,4)
                        if sorted(offsets)==list(offsets) and offsets[-1]<=n:r['entries']=count
                continue
            d=read(f,l,n)
            rows=list(records(k,d))
            r.update(event=sum(x['kind']=='event' for x in rows),total=len(rows),
                     mixed_runs=len(re.findall(rb'(?:'+pair+rb'|[\xa1-\xdf]){4,}\0',d)))
            allrows+=rows
            if write:
                p=root/k[1:]
                p.parent.mkdir(exist_ok=True,parents=True)
                p.write_bytes(d)
    print(len(allrows),sum(x['kind']=='event' for x in allrows))
    for row in [x for x in allrows if x['kind']=='event'][:3]:print(row)
    if write:
        dump(root/'records.json',allrows)
        dump('docs/inventory.json',report)
if __name__=='__main__':scan('--write' in sys.argv)
