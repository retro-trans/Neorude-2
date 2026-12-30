from build import *
from dialogue import layout
import vwf
from vwf import letters,asm,font,CODE,BASE as EXE
bitmap=font()
from pac import compress,decompress
dialog=json.loads(Path('work/translation/en/scenes.en.json').read_text())
checked={}
ctrl=re.compile(r'((?:_[a-zA-Z][0-9]*)+)')
def translate(r,name):
    subs={}
    for m in re.finditer(rb'\x11\x00(..)\0\0(_[^\0]*)\0',r,re.S):
        if int.from_bytes(m[1],'little')!=(len(m[2])+8)//2:continue
        i=m.start()
        k=name+'-'+format(i,'04X')
        assert k not in checked
        checked[k]=hashlib.sha256(m[0]).hexdigest()
        parts=ctrl.split(m[2].decode('cp932'))
        if not any(parts[::2]):continue
        targets=iter(dialog[k].split('|'))
        text=b''
        line=0
        for p,v in enumerate(parts):
            if p%2:
                text+=v.encode()
                if '_R' in v.upper():line=0
            elif v:
                t=next(targets)
                buf=vwf.line(t)
                line+=len(buf)//2
                assert line<=20,(k,line,t)
                text+=buf
        assert next(targets,None)==None
        old=(len(m[2])+8)//2*2
        size=(len(text)+8)//2*2
        subs[i]=(old,struct.pack('<HHH',17,size//2,0)+text+b'\0'+b'\xcd'*(size-7-len(text)))
    def u(i):return struct.unpack_from('<I',r,i)[0]
    pointers=[]
    for i in range(80,80+4*u(8),4):
        j=u(i)
        assert j+72==u(j+4)
        pointers.extend([i,j+4,j+32])
        pointers.extend(range(j+72,j+72+u(j)*4,4))
        namepos=u(j+32)
        speakers={'アリア': 'Aria', 'ルーフレイン': 'Rufrain', 'ラグナレク': 'Ragnarok', 'ティル': 'Til', 'シィール': 'Sheel', 'フラハート': 'Fraheart'}
        active=set(int(x) for x in re.findall(rb'_[aA](\d\d)',r[j:namepos]))
        if active:
            names=r[namepos:].split(b'\0')[:u(j)]
            orig=sum(len(x)+1 for x in names)
            for index in active:
                jp=names[index].decode('cp932')
                names[index]=layout(speakers[jp])[1]
            rep=b'\0'.join(names)+b'\0'
            subs[namepos]=(orig,rep+b'\0'*((orig-len(rep))%4))
    a=bytearray(r)
    def newpos(x):
        return x+sum(len(b)-l for i,(l,b) in subs.items() if i<x)
    # Keep each object stream aligned after editing the halfword commands.
    for p in sorted(set(u(i) for i in pointers)):
        if newpos(p)%4!=p%4:
            i=max(i for i in subs if i<p)
            old,b=subs[i]
            subs[i]=(old,b[:2]+struct.pack('<H',len(b)//2+1)+b[4:]+b'\0\0')
    for i in pointers:
        struct.pack_into('<I',a,i,newpos(u(i)))
    for i,(l,b) in sorted(subs.items(),reverse=True):
        a[i:i+l]=b
    return a
def scene(f):
    b=f.read_bytes()
    for i in struct.unpack_from('<%dI'%struct.unpack_from('<I',b)[0],b,4):
        if b[i+8]!=2:continue
        l,size=struct.unpack_from('<II',b,i-16)
        r=decompress(b[i+16:i+16+size])
        new=translate(r,f.stem)
        payload=compress(new,True)
        if r==new:return
        print(f.name,len(r),len(new),size,len(payload))
        assert len(payload)<=size
        out=bytearray(b)
        struct.pack_into('<II',out,i-16,len(new),len(payload))
        out[i+16:i+16+size]=payload.ljust(size,b'\0')
        assert decompress(out[i+16:i+16+len(payload)])==new
        return '/SCENE/'+f.name,b,out
samples={'SCENE-%04X'%(base+i*20):term+str(i+offset) for base,term,offset in [(0xb900,'Opt ',0),(0xbba4,'Picked ',1)] for i in range(3)}
def scenes():
    checked.clear()
    for f in sorted((root/'SCENE').glob('*.PAC')):
        x=scene(f)
        if x:yield x
    assert checked.keys()==dialog.keys()
    b=(root/'OVR/SCENE.OVR').read_bytes()
    out=bytearray(b)
    for k,t in samples.items():
        start=int(k[6:],16)
        data=encode(t)+b'\0'
        assert len(data)<=20 and not any(b[b.index(0,start):start+len(data)])
        out[start:start+len(data)]=data
    # Scene dialogue uses underscore commands. No star or percent tokens in these records.
    classifier=asm("""lbu $v0,0($a0)
    ori $a1,$zero,1
    addiu $v1,$v0,-16
    sltiu $v1,$v1,79
    bnez $v1,done
    srl $v1,$v0,4
    sltiu $v0,$v1,8
    bnez $v0,special
    ori $a1,$zero,2
    sltiu $v0,$v1,10
    bnez $v0,double
    sltiu $v0,$v1,14
    bnez $v0,special
    nop
double:
    ori $a1,$zero,1
special:
    lbu $a0,0($a0)
    ori $v0,$zero,95
    bne $a0,$v0,done
    nop
    ori $a1,$zero,4
done:
    jr $ra
    move $v0,$a1""",0x6fe8+BASE-EXE)
    assert len(classifier)<=0x7054-0x6fe8
    out[0x6fe8:0x6fe8+len(classifier)]=classifier
    assert b[0x5b60:0x5b64].hex()=='03004224'
    # After a name the engine also advances past a character. Its new
    # two-byte advance plus two here consumes the four bytes of _aNN.
    out[0x5b60]=2
    assert b[0x7440:0x7444].hex()=='1e10010c'
    out[0x7434:0x7448]=asm(f'jal {EXE+CODE}\nnop',0x7434+BASE-EXE).ljust(20,b'\0')
    yield '/OVR/SCENE.OVR',b,out
if __name__=='__main__':
    for k,b,o in scenes():print(k,len(b),len(o))


