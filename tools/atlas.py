from extract import *
import pac
from PIL import Image,ImageDraw,ImageFont
def pixels(b):
    w,h=struct.unpack_from('<HH',b,60)
    assert len(b)==64+w*h*2
    return Image.frombytes('L',(4*w,h),bytes(z for i in b[64:] for z in (i&15,i>>4)))
def sheet(name):
    p=next(root.rglob(name+'.PAC'))
    im=Image.new('RGB',(1050,6500),'#45454a')
    draw=ImageDraw.Draw(im)
    x=y=line=0
    for i,entry in enumerate(pac.entries(str(p.relative_to(root)))):
        try:b=pac.decompress(entry)
        except (ValueError,IndexError):continue
        if b[:8]!=bytes.fromhex('1000000008000000'):continue
        if int.from_bytes(b[8:12],'little')!=44:continue
        t=pixels(b)
        if x+t.width+28>1050:
            y+=line+3
            x=line=0
        if y+t.height>=6500:raise ValueError(i)
        draw.text((x,y),str(i),fill='yellow')
        im.paste(t.point(lambda z:z*17),(x+24,y))
        x+=t.width+28
        line=max(line,t.height)
    print(name,y+line)
    if line:im.crop((0,0,1050,y+line)).save(root/(name+'.png'))
if __name__=='__main__':
    for name in sys.argv[1:]:sheet(name)
