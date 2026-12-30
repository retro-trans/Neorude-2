from extract import *
import pac,collections
from PIL import Image,ImageDraw
seen={}
groups={}
tiles=[]
for path in sorted(root.rglob('*.PAC')):
 f=path.read_bytes()
 if f.startswith(b'SUM'):f=f[32:]
 for i,o in enumerate(struct.unpack_from('<%dI'%int.from_bytes(f[:4],'little'),f,4)):
  nm=''.join(chr(c-96 if c>=160 else c-64) for c in f[o-28:o-16] if c>64)
  l,size=struct.unpack_from('<II',f,o-16)
  def raw():
   b=f[o+16:o+16+size]
   return b if l==size else bytes(pac.decompress(b))
  kind=nm.split('.')[-1]
  idx=path.relative_to(root).as_posix()
  counts=groups.setdefault(idx,collections.Counter())
  counts[kind]+=1
  if kind=="NRS":counts["timed"]+=len(re.findall(rb'\x11\x00..\0\0_',raw(),re.S))
  if kind!="TIM":continue
  b=raw()
  assert len(b)>=l,(path,i,l,size,len(b),b[:12])
  mode=struct.unpack_from('<I',b,4)[0]
  p=8+(struct.unpack_from('<I',b,8)[0] if mode&8 else 0)
  w,h=struct.unpack_from('<HH',b,p+8)
  data=b[p+12:p+12+w*h*2]
  key=hashlib.sha256(data).hexdigest()
  if key in seen:continue
  seen[key]=[idx,i,nm,w,h,mode]
  if mode==8:t=Image.frombytes('L',(w*4,h),bytes(z*17 for a in data for z in (a&15,a>>4)))
  elif mode==9:t=Image.frombytes('L',(2*w,h),data)
  elif mode==2:t=Image.frombytes('L',(w,h),bytes((a&31)*8 for a in data[::2]))
  else:print(idx,i,mode);continue
  t.thumbnail((152,64))
  tiles.append((len(seen),t))
dump('docs/archives.json',groups)
dump(root/'textures.json',seen)
print(len(tiles))
for page in range(0,len(tiles),180):
 image=Image.new('L',(1520,1368),72)
 draw=ImageDraw.Draw(image)
 for j,(num,t) in enumerate(tiles[page:page+180]):
  x=j%10*152;y=j//10*76
  draw.text((x,y),str(num),fill=255)
  image.paste(t,(x,y+12))
 image.save(root/('atlas%d.png'%(page//180)))
