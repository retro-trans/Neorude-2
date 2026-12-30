from dialogue import *
import unicorn as u
from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_RA, UC_MIPS_REG_V0
dst=0x80180000
source=0x80190000
end=0x801f0000
def verify_effects(cpu):
    """Run the installed palette and tile routines to their GPU boundaries."""
    from unicorn.mips_const import UC_MIPS_REG_SP, UC_MIPS_REG_A2, UC_MIPS_REG_PC
    from fusion import line_mask,dialogue_glyph
    def run(start,stop,arg):
        cpu.reg_write(UC_MIPS_REG_SP,0x801ff000)
        cpu.reg_write(UC_MIPS_REG_A0,dst)
        cpu.reg_write(UC_MIPS_REG_A1,dst+64)
        cpu.reg_write(UC_MIPS_REG_A2,arg)
        cpu.emu_start(start,stop,count=30000)
        assert cpu.reg_read(UC_MIPS_REG_PC)==stop
    buf=dst&0x1fffff
    for ink,shadow in [(0x421,0x4210),(0x7fff,0x4210),(0x421,0x1234),(31,0x421)]:
        for i,color in enumerate([ink,shadow]):
            cpu.mem_write(buf+i*64,bytes(((color>>k)&31)<<3 for k in (0,5,10)))
        run(0x80071b1c,0x80017010,dst+128)
        clut=struct.unpack('<16H',cpu.mem_read(0xadc6c,32))
        assert not any(clut[::2])
        expected=(0x4ab8,0x10c9,0xca8,0xc86,0x865,0x443,0x422,0x421)
        if (ink,shadow)!=(0x421,0x4210):expected=(shadow,)+(ink,)*7
        assert clut[1::2]==expected,clut
    for text in ['Ow','fi','Me','WW','av','it']:
        mask=line_mask(text,dialogue_glyph)
        cpu.mem_write(buf,bytes(vwf.line(text))+bytes(16))
        for bold in (0,1):
            run(0x80071bfc,0x800172d4,bold)
            packed=cpu.mem_read(0xadc8c,128)
            def lit(x,y):
                return 0<=x<mask.width and 2<=y<13 and mask.getpixel((x,y-2))>0
            for i in range(256):
                x,y=i%16,i//16
                pixel=(packed[i//2]>>(4*(i%2)))&15
                want=15 if bold else max(3,min(15,2*y-1))
                if not lit(x,y):want=int(not bold and lit(x-1,y-1))
                assert pixel==want,(text,bold,x,y,pixel,want)
    print('Four palettes and 3072 field/card texels verified')

def verify():
    build=json.loads(Path('docs/build.json').read_text('utf8'))
    with Path('work/output/Neorude2-'+build['version']+'.bin').open('rb') as f:
        fs=files(f)
        exe=read(f,*fs['/SLPS_011.12'])
        cpu=u.Uc(u.UC_ARCH_MIPS,u.UC_MODE_MIPS32|u.UC_MODE_LITTLE_ENDIAN)
        cpu.mem_map(0,0x200000)
        cpu.mem_write(0x10000,exe[2048:])
        cpu.reg_write(UC_MIPS_REG_RA,end)
        from unicorn.mips_const import UC_MIPS_REG_PC, UC_MIPS_REG_SP
        cpu.reg_write(UC_MIPS_REG_SP,0x801ff000)
        samples=[(layout('Til and friends')[1]+b'\n'+layout('have failed.')[1],8),
                 (b'i000'+layout(' spent.')[1],6),(b'\x81\x40',1)]
        samples.extend((bytes([16+i,144]),1) for i,c in enumerate(vwf.letters) if c!='~')
        for raw,width in samples:
            cpu.mem_write(source&0x1fffff,raw+b'\0')
            cpu.reg_write(UC_MIPS_REG_A0,source)
            cpu.emu_start(0x80059694,end,count=3000)
            assert cpu.reg_read(UC_MIPS_REG_PC)==end,raw
            assert cpu.reg_read(UC_MIPS_REG_V0)==width,raw
        print('System width cases verified',len(samples))
        count=0
        for path in sorted(Path('work/translation/en').glob('area*.en.json')):
            k='/OVR/'+path.stem.split('.')[0].upper()+'.OVR'
            t=read(f,*fs[k])
            for rid,r in json.loads(path.read_text('utf8')).items():
                if rid not in build['dialogue']:continue
                meta=build['dialogue'][rid]
                p=meta['offset']
                assert all(struct.unpack_from('<I',t,q)[0]==BASE+p for q in meta['refs'])
                h,raw=layout(r['en'])
                assert t[p:p+2]==h and h[1]<=4,(rid,h,r['en'])
                cpu.mem_write(source&0x1fffff,t[p+2:t.index(0,p+2)+1])
                cpu.mem_write(dst&0x1fffff,b'\xff'*260)
                cpu.reg_write(UC_MIPS_REG_A0,dst)
                cpu.reg_write(UC_MIPS_REG_A1,source)
                cpu.emu_start(0x80016aac,end,count=6000)
                assert cpu.mem_read(dst&0x1fffff,len(raw)+2)==raw+b'\0\xff',rid
                count+=1
        assert count==len(build['dialogue'])
        print('MIPS decoder verified',count)
        # Alternate records have no event dispatch pointers. Run each slot
        # through the installed decoder, or verify its native literal body.
        extras=json.loads(Path('work/translation/en/alternates.en.json').read_text('utf8'))
        areas={k:read(f,*fs[k]) for k in build['inventory']}
        for k,meta in build['alternates'].items():
            b=areas['/OVR/'+k.split(':')[0]]
            p=meta['offset']
            h,raw=layout(extras.pop(k)['en'])
            assert b[p-2:p]==h
            data=b[p:b.index(0,p)+1]
            if data[0]!=254:
                assert data==raw+b'\0'
                continue
            cpu.mem_write(source&0x1fffff,data)
            cpu.mem_write(dst&0x1fffff,b'\xff'*260)
            cpu.reg_write(UC_MIPS_REG_A0,dst)
            cpu.reg_write(UC_MIPS_REG_A1,source)
            cpu.emu_start(0x80016aac,end,count=6000)
            assert cpu.mem_read(dst&0x1fffff,len(raw)+2)==raw+b'\0\xff',k
        assert not extras
        print('Alternate records verified',len(build['alternates']))
        # Rasterize sequential cells with the installed MIPS renderer. The
        # reference mask comes directly from the widened Fusion strikes.
        from fusion import dialogue_glyph, line_mask
        chars=vwf.alphabet.replace('♪','')
        tests=[chars[i:i+12] for i in range(0,len(chars),12)]
        tests+=['WWWWW', 'iWiWiW', 'WiiiiWWWW', 'ill... WWW', 'Hey,',
                "you can't just say sky pirate", 'and expect everyone to know',
                'what you mean. Care to explain?']
        assert exe[vwf.LUT:vwf.LUT+len(vwf.pack_font()[1])]==vwf.pack_font()[1]
        for text in tests:
            raw=bytes(vwf.line(text))
            mask=line_mask(text,dialogue_glyph)
            cpu.mem_write(dst&0x1fffff,raw+bytes(64))
            for pos in range(0,len(raw),2):
                cpu.reg_write(UC_MIPS_REG_A0,dst+pos)
                cpu.emu_start(vwf.BASE+vwf.CODE,end,count=15000)
                assert cpu.reg_read(UC_MIPS_REG_PC)==end
                a=cpu.reg_read(UC_MIPS_REG_V0)&0x1fffff
                tile=cpu.mem_read(a+4,22)
                for y in range(11):
                    expected=sum((mask.getpixel((x,y))>0)<<(15-x%16)
                                 for x in range(pos*8,min(pos*8+16,mask.width)))
                    value=int.from_bytes(tile[y*2:y*2+2],'big')
                    assert value==expected,(text,pos,y,hex(value),hex(expected))
            assert mask.getbbox()[2]<=len(raw)*8
        print('Fusion Pixel raster runs verified',len(tests))
        # Card heading fragments draw at x=140 and x=188.
        suffix,*prefixes=Path('work/translation/en/card.txt').read_text('utf8').splitlines()[13:16]
        left=line_mask(suffix,dialogue_glyph).getbbox()[0]
        for prefix in prefixes:
            gap=48+left-line_mask(prefix,dialogue_glyph).getbbox()[2]
            assert 4<=gap<=8,(prefix,suffix,gap)
        print('Card heading gap verified',gap)
        verify_effects(cpu)
if __name__=='__main__':verify()

