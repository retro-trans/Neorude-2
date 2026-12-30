import struct,functools
BASE=0x8000f800
from fusion import dialogue_glyph
from keystone import Ks,KS_ARCH_MIPS,KS_MODE_MIPS32,KS_MODE_LITTLE_ENDIAN
# Preserve the event interpreter's command bytes as holes.
alphabet=" abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.,!?'-1234567890"+'"♪'
letters=''
for ch in alphabet:
    while len(letters)+16 in (0x42,0x49,0x52,0x53,0x57,0x5c):
        letters+='~'
    letters+=ch
CODE=0x712c
FONT=0xb88
BUF=0x731c
LUT=0x90a74
letters+='~'  # 0x5c is reserved
PAD=len(letters)
letters+='~'
@functools.cache
def pack_font():
    data=bytearray()
    patterns={0:0}
    for c in letters:
        if c=='~':
            data.extend(bytes(12))
            continue
        if c=='♪':
            rows=[x<<8 for x in (8,12,10,10,8,8,56,120,112,0,0)]
            advance=8
        else:
            ink,advance=dialogue_glyph(c)
            rows=[sum((ink.getpixel((x,y))>0)<<(15-x) for x in range(ink.width)) for y in range(11)]
        data.append(advance)
        data.extend(patterns.setdefault(row,len(patterns)) for row in rows)
    return data,struct.pack('<%dH'%len(patterns),*patterns)

def font():
    return pack_font()[0]

def line(text):
    # One previous pair can still contribute pixels to the current cell.
    # Delay a wide letter if it would extend into the cell after that.
    b=bytearray()
    x=0
    for c in text:
        i=letters.index(c)
        step=font()[12*i]
        assert step
        while x+step-1>16*(len(b)//2+2):
            b.append(PAD+16)
        b.append(i+16)
        x+=step
    if len(b)%2:b.append(PAD+16)
    while x-1>len(b)*8:b.extend([PAD+16]*2)
    if b:b[1]|=128
    return b

def asm(source,offset):
    k=Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN)
    return bytes(k.asm('.set noreorder\n'+source,BASE+offset)[0])
# Neorude Kizamareta Monshou's parchment palette, in PS1 BGR555.
PARCHMENT=(0x4ab8,0x10c9,0x0ca8,0x0c86,0x0865,0x0443,0x0422,0x0421)

@functools.cache
def effects():
    """Keep the row dictionary and aligned field-only helpers together."""
    pool=bytearray(pack_font()[1])
    pool.extend(bytes(-len(pool)%4))
    def add(src):
        offset=LUT+len(pool)
        pool.extend(asm(src,offset))
        return BASE+offset

    # Only suppress the bold duplicate for proportional card text. The
    # native font path retains its original positive bold flag.
    card=add(f"""
        ori $t0,$t0,{(BASE+BUF)&65535}
        bne $t0,$v0,native
        nop
        subu $s1,$zero,$s1
    native:
        j 0x80071c38
        nop
    """)
    # Each 4-pixel group resets its foreground selector. All ink indices
    # are odd so OR-ing a diagonal shadow (1) cannot recolor a stroke.
    shade=add("""
        bltz $s1,card
        addiu $a2,$zero,15
        bnez $s1,done
        sltiu $v0,$t8,9
        beqz $v0,done
        sltiu $v0,$t8,2
        bnez $v0,done
        addiu $a2,$zero,3
        sll $a2,$t8,1
        j 0x80071ca0
        addiu $a2,$a2,-1
    card:
        move $t7,$zero
    done:
        j 0x80071ca0
        nop
    """)
    # s0 points at the last CLUT entry. Keep non-parchment colors flat
    # and tail-call the existing DrawSync with its original argument.
    palette=add("""
        lhu $t0,0($s0)
        ori $t1,$zero,0x421
        bne $t0,$t1,flat
        ori $t1,$zero,0x4210
        bne $a2,$t1,flat
        nop
    """ + ''.join(f'ori $t1,$zero,{color}\nsh $t1,{i*4-28}($s0)\n'
                  for i,color in enumerate(PARCHMENT[:-1])) + """
        j 0x80017010
        nop
    flat:
    """ + ''.join(f'sh $t0,{i*4-28}($s0)\n' for i in range(1,7)) + """
        j 0x80017010
        nop
    """)
    return bytes(pool),card,shade,palette

def renderer(out,table):
    # Incoming a0 points at the head of the two-byte typewriter queue.
    # Keep the original BIOS call for regular SJIS cells.
    addr=BASE+BUF
    code=asm(f"""
    lbu $t0,0($a0)
    lbu $t1,1($a0)
    sltiu $t2,$t0,0x60
    bnez $t2,english
    sll $v0,$t0,8
    j 0x80044078
    or $a0,$v0,$t1
english:
    lui $v0,{addr>>16}
    ori $v0,$v0,{addr&65535}
    lh $t3,32($v0)
    andi $t2,$t1,128
    beqz $t2,clear
    move $t4,$zero
    move $t3,$zero
clear:
    addu $t5,$t4,$v0
    sw $zero,0($t5)
    addiu $t4,$t4,4
    sltiu $t5,$t4,32
    bnez $t5,clear
    move $t9,$a0
    blez $t3,current
    nop
    lh $t3,36($v0)
    addiu $a0,$v0,34
    b pair
    addiu $t3,$t3,-16
current:
    lbu $t0,0($t9)
    lbu $t1,1($t9)
    sb $t0,34($v0)
    sb $t1,35($v0)
    sh $t3,36($v0)
pair:
    addiu $t8,$a0,2
glyph:
    lbu $t0,0($a0)
    addiu $a0,$a0,1
    andi $t0,$t0,127
    addiu $t0,$t0,-16
    sltiu $t1,$t0,{len(letters)}
    beqz $t1,done
    sll $t1,$t0,1
    addu $t0,$t0,$t1
    sll $t0,$t0,2
    addu $t0,$t0,$v0
    addiu $t0,$t0,{FONT-BUF}
    addiu $t6,$t3,16
    sltiu $t1,$t6,32
    beqz $t1,advance
    move $t4,$zero
row:
    sll $t5,$t4,1
    addu $t5,$t5,$v0
    addu $t1,$t0,$t4
    lbu $t2,1($t1)
    lhu $t7,4($t5)
    sll $t2,$t2,1
    lui $t1,{(BASE+LUT)>>16}
    addu $t2,$t2,$t1
    lhu $t2,{(BASE+LUT)&65535}($t2)
    addiu $t4,$t4,1
    sll $t2,$t2,16
    srlv $t2,$t2,$t6
    srl $t1,$t2,8
    andi $t1,$t1,255
    sll $t2,$t2,8
    or $t2,$t2,$t1
    or $t2,$t2,$t7
    sh $t2,4($t5)
    sltiu $t1,$t4,11
    bnez $t1,row
    nop
advance:
    lbu $t1,0($t0)
    subu $t2,$a0,$t9
    bne $a0,$t8,glyph
    addu $t3,$t3,$t1
    addiu $t1,$v0,36
    bne $a0,$t1,regular
    addiu $t1,$t2,-2
    b current
    move $a0,$t9
regular:
    bnez $t1,more
    addiu $t2,$t3,-16
    sh $t2,32($v0)
more:
    slti $t1,$t3,16
    beqz $t1,done
    lb $t2,1($a0)
    lbu $t1,0($a0)
    bltz $t2,done
    addiu $t1,$t1,-16
    sltiu $t1,$t1,{len(letters)}
    bnez $t1,pair
    nop
done:
    jr $ra
    nop
""",CODE)
    assert CODE+len(code)<=0x72a4 and len(font())<=0x3ac,(len(code),len(font()))
    def patch(pc,src,n):
        i=pc-0xf800
        b=asm(src,i)
        assert len(b)<=n,(hex(pc),len(b),n)
        out[i:i+n]=b.ljust(n,b'\0')
    # Retire the two SDK print-environment helpers. Keep normal rendering intact.
    for pc in (0x16924,0x16aa4):patch(pc,'jr $ra\nnop',8)
    out[CODE:CODE+len(code)]=code
    out[BUF:BUF+40]=bytes(40)
    # Redirect SDK diagnostic string arguments to a static empty string.
    for pc in range(0x16380,0x1ab00,4):
        i=pc-0xf800
        op=struct.unpack_from('<I',out,i)[0]
        if 0x24840388<=op<0x24840388+len(font()) and not 0x16924<=pc<0x16b50:
            assert out[i-4:i]==bytes.fromhex('0180043c')
            struct.pack_into('<H',out,i,0x692b)
    for addr in (0x980e0,0x992c8):struct.pack_into("<I",out,addr-0xf800,0x8001692b)
    out[FONT:FONT+len(font())]=font()
    assert out[0x712b]==0
    # Three callers have the same ABI, including register load delays.
    for pc in (0x71c1c,0x8d0d8):
        patch(pc,f'lh $s2,0($a1)\nlh $s3,2($a1)\njal {BASE+CODE}\nnop',28)
    patch(0x4387c,f'move $a0,$s0\njal {BASE+CODE}\nnop',28)
    _,card,shade,palette=effects()
    assert out[0x71c98-0xf800:0x71ca0-0xf800]==bytes.fromhex('0f00063421500000')
    assert out[0x71bcc-0xf800:0x71bd4-0xf800]==bytes.fromhex('045c000c21200000')
    assert out[0x71cdc-0xf800:0x71ce0-0xf800]==bytes.fromhex('06002012')
    patch(0x71c2c,f'j {card}\nlui $t0,0x8001',12)
    patch(0x71c98,f'j {shade}',4)
    out[0x71cdf-0xf800]=0x1a  # beqz -> blez, preserving displacement
    patch(0x71bcc,f'jal {palette}',4)
    # Replace 120 absolute dispatch pointers by 256 byte offsets from 0x80070400.
    t=0x12ffc-0xf800
    jumps=list(struct.unpack_from('<120I',out,t))
    packed=bytes([0x24]*10+[(p-0x80070400)//4 for p in jumps]+[0x24]*126)
    assert all(0x80070400+packed[i+10]*4==p for i,p in enumerate(jumps))
    out[t:t+256]=packed
    assert len(table)<=224
    out[t+256:t+480]=table.ljust(224,b'\0')
    patch(0x70408,"""lui $v1,0x8001
    addu $v1,$v1,$v0
    lbu $v0,0x2ffc($v1)
    lui $v1,0x8007
    sll $v0,$v0,2
    addu $v0,$v0,$v1
    addiu $v0,$v0,0x400
    jr $v0
    nop""",40)
    # System text width scanner. Its two unknown-byte branches used to
    # retry the same address forever on paired English. Count one cell
    # and advance two bytes. Keep newline, icon and SJIS cases intact.
    for pc in (0x59708,0x59724):
        assert out[pc-0xf800:pc-0xf800+4]==bytes.fromhex('d3650108')
        patch(pc,'j 0x800596d4',4)
    # Marker FE selects English. Code 1 escapes a high-bit row start.
    patch(0x54224,'jal 0x80016aac',4)
    patch(0x16aac,"""lbu $t0,0($a1)
    ori $t1,$zero,254
    beq $t0,$t1,loop
    lui $t3,0x8001
    j 0x800154b8
    nop
loop:
    lbu $t0,1($a1)
    addiu $a1,$a1,1
    sltiu $t1,$t0,144
    beqz $t1,pair
    ori $t2,$zero,1
    bne $t0,$t2,emit
    nop
    lbu $t0,1($a1)
    addiu $a1,$a1,1
emit:
    sb $t0,0($a0)
    bnez $t0,loop
    addiu $a0,$a0,1
    jr $ra
    nop
pair:
    sll $t1,$t0,1
    addu $t1,$t1,$t3
    lbu $t2,0x2fdc($t1)
    lbu $t0,0x2fdd($t1)
    sb $t2,0($a0)
    b emit
    addiu $a0,$a0,1""",BUF-0x72ac)




