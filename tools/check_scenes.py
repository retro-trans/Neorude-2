"""Replay the shipped scene pointer advance, including the final name cell."""
from verify import *
from unicorn.mips_const import UC_MIPS_REG_SP, UC_MIPS_REG_S0, UC_MIPS_REG_PC
import pac,nrs
def test():
    meta=json.loads(Path('docs/build.json').read_text('utf8'))
    cpu=u.Uc(u.UC_ARCH_MIPS,u.UC_MODE_MIPS32|u.UC_MODE_LITTLE_ENDIAN)
    cpu.mem_map(0,0x200000)
    # BIOS A0 function 25 uppercases ASCII command names.
    cpu.mem_write(0xa0,vwf.asm('jr $ra\nandi $v0,$a0,0xdf',0))
    def word(a):return struct.unpack('<I',cpu.mem_read(a&0x1fffff,4))[0]
    def put(a,x):cpu.mem_write(a&0x1fffff,struct.pack('<I',x))
    def step(a,target=end):
        cpu.reg_write(UC_MIPS_REG_SP,0x801ef000)
        cpu.reg_write(UC_MIPS_REG_A0,dst)
        cpu.reg_write(UC_MIPS_REG_S0,dst)
        cpu.reg_write(UC_MIPS_REG_RA,end)
        cpu.emu_start(BASE+a,target,count=6 if target!=end else 300)
        assert target!=end or cpu.reg_read(UC_MIPS_REG_PC)==target,(hex(cpu.reg_read(UC_MIPS_REG_PC)),hex(target),pos)
    with Path('work/output/Neorude2-'+meta['version']+'.bin').open('rb') as f:
        fs=files(f)
        cpu.mem_write(0x10000,read(f,*fs['/SLPS_011.12'])[2048:])
        cpu.mem_write(BASE&0x1fffff,read(f,*fs['/OVR/SCENE.OVR']))
        count=0
        for k in sorted(fs):
            if not k.startswith('/SCENE/SCN_'):continue
            b=read(f,*fs[k])
            for o in struct.unpack_from('<%dI'%struct.unpack_from('<I',b)[0],b,4):
                if b[o+8]!=2:continue
                n=struct.unpack_from('<I',b,o-12)[0]
                r=pac.decompress(b[o+16:o+16+n])
                for m in re.finditer(rb'\x11\0..\0\0(_[^\0]+)\0',r,re.S):
                    line=bytes(m[1])
                    cpu.mem_write(source&0x1fffff,line+b'\0\0')
                    put(dst+8,source)
                    pos=0
                    while pos<len(line):
                        if line[pos]==95:
                            cmd=chr(line[pos+1]).lower()
                            if cmd=='a':
                                step(0x5b50,BASE+0x5b68)
                                pos+=4
                            else:pos+={'i':2,'s':3,'w':4,'r':2}[cmd]
                        else:
                            assert 16<=line[pos]<16+len(vwf.letters)
                            pos+=2
                        step(0x5890)
                        assert word(dst+8)==source+pos,(k,hex(m.start()),pos)
                    assert pos==len(line)
                    count+=1
        assert count==59
        print('Scene advances verified',count)
if __name__=='__main__':test()
