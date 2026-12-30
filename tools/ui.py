from atlas import *
from fusion import fusion
def label(r,name,i,s,compact=False):
    im=pixels(r)
    w,h=im.size
    def put(x,y,a,b,t,fg,bg,stroke=None):
        pad=2 if stroke is not None else 1
        if bg is not None:im.paste(bg,(x,y,x+a,y+b))
        for size in ((10,8) if compact else (12,10,8)):
            font=fusion(size)
            l,u,v,d=font.getbbox(t)
            if v-l<=a-2*pad and d-u<=b-2*pad:break
        else:raise ValueError((name,i,t,a,b))
        draw=ImageDraw.Draw(im)
        draw.fontmode='1'
        draw.text((x+(a-v+l)//2-l,y+(b-d+u)//2-u),t,font=font,fill=fg,stroke_width=int(stroke is not None),stroke_fill=stroke)
    if name=='BATTLE/EFFECTAT':
        put(0,0,w,12,s,0,15)
        im.paste(15,(0,12,w,h))
    elif name=='STARTUP':
        if i in [90,96,103]:put(0,0,w,h,s,13,15,1)
        elif i==199:put(0,0,w,h,s,10,15)
        elif i in [35,70,89,92,140]:
            for y in range(h):
                im.paste(im.getpixel((w-2,y)),(0,y,w,y+1))
            put(0,0,w,h,s,0,None)
        else:put(2,2,w-4,h-4,s,0,8)
    elif name=='DEMO/WORLDMAP':
        clut=struct.unpack_from('<16H',r,20)
        shades=sorted(range(1,15),key=lambda z:sum((clut[z]>>j)&31 for j in [0,5,10]))
        put(4,3,w-8,h-6,s,shades[0],shades[-1])
    elif name=='DEMO/CARDVIEW':
        put(4,4,w-8,h-8,s,1,12)
    elif i in (22,23):
        put(0,0,w,8,s,0,7)
    elif i==25:
        im.paste(15,(0,0,w,10))
        put(0,0,24,10,'Fast',0,15)
        put(w-24,0,24,10,'Slow',0,15)
    else:
        fg,bg=(15,0) if i in (53,54) else (0,15)
        if i in [17,18,56,57,58,59]:
            bg={17:6,18:7,56:11,57:4,58:7,59:7}[i]
        lines=s.splitlines()
        for j,t in enumerate(lines):
            put(0,h*j//len(lines),w,h//len(lines),t,fg,bg)
    b=im.tobytes()
    raw=r[:64]+bytes(a+16*z for a,z in zip(b[::2],b[1::2]))
    assert len(raw)==len(r)
    return raw

def update():
    labels=json.loads(Path('work/translation/en/ui.en.json').read_text('utf8'))
    for name,entries in labels.items():
        clean=(root/(name+'.PAC')).read_bytes()
        b=bytearray(clean)
        log={}
        for k,s in entries.items():
            i=int(k)
            off=struct.unpack_from('<I',b,4+i*4)[0]
            length,size=struct.unpack_from('<II',b,off-16)
            p=off+16
            r=pac.decompress(b[p:p+size])
            assert len(r)==length
            for compact in (False,True):
                raw=label(r,name,i,s,compact)
                compressed=pac.compress(raw)
                if len(compressed)>size and length<4000:compressed=pac.compress(raw,True)
                if len(compressed)<=size:break
            else:raise ValueError((name,k,s,len(compressed),size))
            struct.pack_into('<I',b,off-12,len(compressed))
            b[p:p+size]=compressed.ljust(size,b'\0')
            assert pac.decompress(b[p:p+len(compressed)])==raw
            log[k]=dict(size=len(compressed),capacity=size,dimensions=pixels(r).size,source_sha256=hashlib.sha256(r).hexdigest())
        yield '/'+name+'.PAC',clean,b,log
if __name__=='__main__':
    for name,clean,b,log in update():print(name,len(log))
