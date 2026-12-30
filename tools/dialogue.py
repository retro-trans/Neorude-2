from extract import *
import vwf,collections,functools,textwrap

def encode_row(line):
    b=bytearray()
    for segment in re.split(r'(\{[bi]\d{3}\}|\{[ws]\d\}|[→←↑↓春夏秋冬])',line):
        if not segment:continue
        if segment in '→←↑↓春夏秋冬':
            b.extend(segment.encode('cp932'))
        elif segment.startswith('{'):
            b.extend(segment[1:-1].encode())
        else:
            b.extend(vwf.line(segment))
    return b

def wrap_rows(part,limit):
    # Keep authored breaks, but wrap earlier if a wide pair needs extra cells.
    while part:
        b=encode_row(part)
        if len(b)-2*len(re.findall(rb'[ws][0-9]',b))<=limit:
            yield b
            return
        for pos in reversed([m.start() for m in re.finditer(' ',part)]):
            b=encode_row(part[:pos])
            if len(b)-2*len(re.findall(rb'[ws][0-9]',b))<=limit:
                yield b
                part=part[pos+1:]
                break
        else:raise AssertionError(part)

def layout(s):
    cells=[bytes(b) for part in s.split('|') for b in wrap_rows(part,32)]
    widths=[len(x)-2*len(re.findall(rb'[ws][0-9]',x)) for x in cells]
    assert 1<=len(cells)<=4 and all(0<x<=32 for x in widths),(s,cells)
    width=max(widths)//2
    # Full rows wrap by themselves. Shorter ones use the native newline.
    raw=b''.join(b+(b'\n' if widths[j]<width*2 and j+1<len(cells) else b'') for j,b in enumerate(cells))
    assert len(raw)<255
    return bytes([width,len(cells)]),raw

def pack(raw,lookup):
    best=[b'']*(len(raw)+1)
    for i in reversed(range(len(raw))):
        best[i]=(b'\1' if raw[i]>=144 else b'')+raw[i:i+1]+best[i+1]
        if raw[i:i+2] in lookup:
            alt=bytes([lookup[raw[i:i+2]]])+best[i+2]
            if len(alt)<=len(best[i]):best[i]=alt
    return best[0]

def unpack(b,table):
    it=iter(b)
    result=bytearray()
    for c in it:
        if c==1:result.append(next(it))
        elif c<144:result.append(c)
        else:result.extend(table[2*(c-144):2*(c-143)])
    return bytes(result)

def prepare():
    jobs=[]
    pairs=collections.Counter()
    for path in sorted(Path('work/translation/en').glob('area*.en.json')):
        k='/OVR/'+path.name.split('.')[0].upper()+'.OVR'
        data=(root/k[1:]).read_bytes()
        rows={r['id']:r for r in records(k,data)}
        for rid,entry in json.loads(path.read_text('utf8')).items():
            r=rows[rid]
            assert r['fingerprint']==entry['source_sha256']
            h,b=layout(entry['en'])
            for i in range(len(b)-1):
                pairs[b[i:i+2]]+=1+int(max(b[i:i+2])>=144)
            jobs.append((k,r,h,b))
    lookup={pair:j+144 for j,(pair,count) in enumerate(pairs.most_common(112))}
    table=b''.join(lookup)
    groups=collections.defaultdict(list)
    for k,r,h,b in jobs:
        raw=pack(b,lookup)
        assert unpack(raw,table)==b
        groups[k].append((r,h+b'\xfe'+raw+b'\0'))
    return groups,table

def relocate(k,d,jobs,strict=True,base=BASE):
    out=bytearray(d)
    free=[]
    for r,b in sorted(jobs,key=lambda x:x[0]['offset']):
        a=r['offset']-2
        end=d.index(0,a+2)+1
        if free and free[-1][1]==a:free[-1][1]=end
        else:free.append([a,end])
    if base==vwf.BASE:
        # Reuse bytes vacated by relocated common messages for the row dictionary and shading helpers.
        lut=vwf.effects()[0]
        assert free[0][0]==vwf.LUT and vwf.LUT+len(lut)<=free[0][1]
        out[vwf.LUT:vwf.LUT+len(lut)]=lut
        free[0][0]+=len(lut)
    print(k,'free' ,sum(y-x for x,y in free),'need',sum(map(len,set(b for r,b in jobs))))
    refs=collections.defaultdict(list)
    for p,(v,) in zip(range(0,len(d),4),struct.iter_unpack('<I',d)):
        if base<=v<base+len(d):refs[v-base].append(p)
    mapping={}
    log={}
    for r,b in sorted(jobs,key=lambda x:-len(x[1])):
        orig=r['offset']-2
        if b not in mapping:
            opts=[x for x in free if x[1]-x[0]>=len(b)]
            if not opts:
                if strict:raise ValueError((r['id'],len(b),sum(y-x for x,y in free)))
                continue
            slot=min(opts,key=lambda x:(x[0]==orig,x[1]-x[0]))
            p=slot[0]
            out[p:p+len(b)]=b
            slot[0]+=len(b)
            mapping[b]=p
        dest=mapping[b]
        assert refs[orig]
        for p in refs[orig]:struct.pack_into('<I',out,p,base+dest)
        log[r['id']]=dict(offset=dest,refs=refs[orig],fingerprint=r['fingerprint'])
    return out,log
if __name__=='__main__':
    groups,table=prepare()
    for k,jobs in groups.items():
        print(jobs[0][0]['id'],jobs[0][1].hex())
        out,log=relocate(k,(root/k[1:]).read_bytes(),jobs)
        print(len(log))
