from extract import *
import subprocess,shutil
out=Path('work/output/Neorude2-0.8.0')
key='/OVR/DEMO.OVR'
def crc_table():
    for b in range(256):
        for _ in range(8):b=(b>>1)^(0xd8018001 if b&1 else 0)
        yield b
crc_lut=list(crc_table())
def sector(s):
    assert len(s)==2352 and s[15]==2 and not s[18]&32 and s[16:20]==s[20:24]
    s=bytearray(s)
    crc=0
    for b in s[16:2072]:
        crc=(crc>>8)^crc_lut[(crc^b)&255]
    struct.pack_into('<I',s,2072,crc)
    head=s[12:16]
    s[12:16]=bytes(4)
    fw=[(i<<1)^(0x11d if i&128 else 0) for i in range(256)]
    bw={i^a:i for i,a in enumerate(fw)}
    for count,length,stride,inc,start in [(86,24,2,86,2076),(52,43,86,88,2248)]:
        for i in range(count):
            j=(i//2)*stride+i%2
            a=b=0
            for _ in range(length):
                x=s[12+j]
                a=fw[a^x]
                b^=x
                j=(j+inc)%(count*length)
            a=bw[fw[a]^b]
            s[start+i]=a
            s[start+i+count]=a^b
    s[12:16]=head
    return s

def encode(s):
    return ''.join('＠' if c=='|' else '　' if c==' ' else chr(ord(c)+0xfee0) for c in s).encode('cp932')
def card_text(s):
    from dialogue import layout
    return '＠'.encode('cp932').join(layout(line)[1] for line in s.split('|'))

def card(d):
    rows=[r for r in records(key,d) if r['kind']=='card' and r['offset']<0x3ec]
    trans=Path('work/translation/en/card.txt').read_text('utf8').splitlines()
    refs=[*range(0x91fc,0x9260,8),0x931c,0x9320,0x9324,0x9364,0x9368,0x936c,0x9424,0x942c]
    data=bytearray(d)
    pos=12
    log={}
    for r,s in zip(rows,trans,strict=True):
        ptr=[p for p in refs if struct.unpack_from('<I',d,p)[0]==BASE+r['offset']]
        assert ptr and s.count('|')==r['jp'].count('＠') and max(map(len,s.split('|')))<=16,(r,s)
        raw=card_text(s)+b'\0'
        data[pos:pos+len(raw)]=raw
        for p in ptr:struct.pack_into('<I',data,p,BASE+pos)
        log[r['id']]=dict(en=s,offset=pos,refs=ptr,fingerprint=r['fingerprint'])
        pos=(pos+len(raw)+3)&~3
    print('Card end',hex(pos),list(log.items())[:1])
    assert pos<=0x3ec
    data[pos:0x3ec]=bytes(0x3ec-pos)
    return data,log

def build(write):
    with src.open('rb') as f:
        import dialogue,vwf
        fs=files(f)
        groups,table=dialogue.prepare()
        patches={}
        patches[key],log=card(read(f,*fs[key]))
        exe='/SLPS_011.12'
        patches[exe]=bytearray(read(f,*fs[exe]))
        vwf.renderer(patches[exe],table)
        events={}
        for k,jobs in groups.items():
            patches[k],result=dialogue.relocate(k,read(f,*fs[k]),jobs)
            events.update(result)
        import items,books,field
        booklog={}
        extra={}
        fields=json.loads(field.path.read_text('utf8'))
        inventory={}
        for name in sorted(fs):
            if name.startswith('/OVR/AREA') and name.endswith('.OVR'):
                clean=read(f,*fs[name])
                inventory[name]=items.insert(clean,patches.setdefault(name,bytearray(clean)))
                booklog[name]=books.insert(name,clean,patches[name])
                extra.update(field.patch(name,clean,patches[name],fields))
        assert len(extra)==len(fields)==34
        assert sum(map(len,booklog.values()))==32
        print('Inventory',len(inventory),sum(x['refs'] for x in inventory.values()))
        import alternates
        altlog=alternates.install(patches,table)
        import shared
        sharedlog={}
        for group,(name,*_) in shared.sets.items():
            clean=read(f,*fs[name])
            target=patches.setdefault(name,bytearray(clean))
            entries=shared.insert(group,clean,target)
            sharedlog.update(entries)
            for r,b in shared.jobs(group,clean):
                meta=entries[r['id']]
                p=meta['offset']
                assert len(b)>3 and target[p:p+len(b)]==b
                address=(vwf.BASE if group=='common' else BASE)+p
                assert all(struct.unpack_from('<I',target,q)[0]==address for q in meta['refs'])
        import systemtext,nrs
        system=systemtext.patch(read(f,*fs[exe]),patches[exe])
        for name,clean,translated in nrs.scenes():
            assert name not in patches and clean==read(f,*fs[name])
            patches[name]=translated
        assert len(nrs.dialog)==59
        import ui
        textures={}
        for name,clean,translated,meta in ui.update():
            assert clean==read(f,*fs[name])
            patches[name]=translated
            textures[name]=meta
        changes={}
        for name,data in patches.items():
            l,n=fs[name]
            d=read(f,l,n)
            assert len(data)==n
            for i in range(0,n,2048):
                a=data[i:i+2048]
                if a==d[i:i+2048]:continue
                offset=(l+i//2048)*2352
                f.seek(offset)
                s=bytearray(f.read(2352))
                assert sector(s)==s
                s[24:24+len(a)]=a
                changes[offset]=sector(s)
        import strmovie
        movies={}
        for title in ('NR2OP','NR2ED'):
            l,n=fs['/STR/'+title+'.STR']
            f.seek(l*2352)
            raw=f.read(n//2048*2352)
            sub=strmovie.generate(raw,title)
            count=0
            for pos in range(0,len(raw),2352):
                a=raw[pos:pos+2352]
                b=sub[pos:pos+2352]
                if a==b:continue
                assert a[:36]==b[:36] and a[18]&127==72
                assert (l*2352+pos) not in changes
                changes[l*2352+pos]=b
                count+=1
            movies[title]=dict(video_sectors=count,sha256=hashlib.sha256(sub).hexdigest(),fps=15,cues=len(strmovie.allcues[title]))
        print('sectors',len(changes), 'events',len(events))
        if not write:return
        f.seek(0)
        assert hashlib.file_digest(f,'sha256').hexdigest()==SHA
    out.parent.mkdir(parents=True,exist_ok=True)
    image=Path(str(out)+'.bin')
    patch=Path(str(out)+'.xdelta')
    cue=Path(str(out)+'.cue')
    with src.open('rb') as f,image.open('wb') as g:
        for pos in range(0,src.stat().st_size,2352*4096):
            buf=bytearray(f.read(2352*4096))
            for o,s in changes.items():
                if pos<=o<pos+len(buf):buf[o-pos:o-pos+2352]=s
            g.write(buf)
    cue.write_text(src.with_suffix('.cue').read_text().replace(src.name,image.name))
    with image.open('rb') as f:
        rebuilt=read(f,*files(f)[key])
        for name,expected in patches.items():
            actual=read(f,*fs[name])
            assert actual==expected
            for row,b in groups.get(name,[]):
                meta=events[row['id']]
                for ptr in meta['refs']:
                    pos=struct.unpack_from('<I',actual,ptr)[0]-BASE
                    assert pos==meta['offset'] and actual[pos:pos+len(b)]==b
                    assert actual.index(0,pos+3)==pos+len(b)-1
        for r in log.values():
            for p in r['refs']:
                a=struct.unpack_from('<I',rebuilt,p)[0]-BASE
                assert rebuilt[a:].split(b'\0')[0]==card_text(r['en'])
        for title,meta in movies.items():
            l,n=fs['/STR/'+title+'.STR']
            f.seek(l*2352)
            assert hashlib.sha256(f.read(n//2048*2352)).hexdigest()==meta['sha256']
        f.seek(0)
        digest=hashlib.file_digest(f,'sha256').hexdigest()
    x=shutil.which('xdelta3') or shutil.which('xdelta3',path='work/source')
    if not x: raise FileNotFoundError('Install xdelta3 on PATH or in work/source')
    subprocess.run([x,'-f','-e','-s',src,image,patch],check=True)
    with subprocess.Popen([x,'-d','-c','-s',src,patch],stdout=subprocess.PIPE) as p:
        assert hashlib.file_digest(p.stdout,'sha256').hexdigest()==digest
        assert p.wait()==0
    dump('docs/build.json',dict(version='0.8.0',source=SHA,output=digest,changes=log,alternates=altlog,dialogue=events,inventory=inventory,books=booklog,field=extra,shared=sharedlog,ui=textures,movies=movies,system=system,scenes=nrs.checked,scene_samples=nrs.samples))
    print(digest)
if __name__=='__main__':build('--write' in sys.argv)



