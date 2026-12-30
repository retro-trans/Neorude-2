from pathlib import Path
import struct
def decompress(b):
    p=0
    out=bytearray()
    def byte():
        nonlocal p
        p+=1
        return b[p-1]
    def word():return byte()+256*byte()
    bits=word()|65536
    def bit():
        nonlocal bits
        x=bits&1
        bits>>=1
        if bits==1:bits=word()|65536
        return x
    while p<len(b):
        if bit():out.append(byte());continue
        if not bit():
            n=bit()*2+bit()+2
            k=byte()
        else:
            v=word()
            k=(v&255)+((v>>3)&0xff00)
            n=((v>>8)&7)+2
            if n==2:n=byte()+1
        if n==1:return out
        if k>len(out):raise ValueError((p,k,n,len(out),out[:30].hex()))
        if not k:return out
        for j in range(n):out.append(out[-k])
    return out
def entries(f):
    b=Path('work/source/'+f).read_bytes()
    if b.startswith(b'SUM'):b=b[32:]
    n=struct.unpack_from('<I',b)[0]
    for i in struct.unpack_from('<%dI'%n,b,4):
        size=struct.unpack_from('<I',b,i-12)[0]
        yield b[i+16:i+16+size]

def compress(raw,optimal=False):
    b=bytearray(2)
    offset=count=0
    def flag(x):
        nonlocal offset,count
        b[offset+count//8]|=x<<(count%8)
        count+=1
        if count==16:
            offset=len(b)
            b.extend([0,0])
            count=0
    if optimal:
        costs=[0]*(len(raw)+1)
        choices={}
        for pos in range(len(raw)-1,-1,-1):
            best=(9+costs[pos+1],1,0)
            for length in range(2,min(256,len(raw)-pos)+1):
                j=raw.rfind(raw[pos:pos+length],max(0,pos-8191),pos+length-1)
                if j<0:break
                dist=pos-j
                if length<=5 and dist<=255:cost=12
                elif length<3:continue
                else:cost=18 if length<=9 else 26
                best=min(best,(cost+costs[pos+length],length,dist))
            costs[pos]=best[0]
            choices[pos]=best[1:]
    i=0
    while i<len(raw):
        if optimal:n,k=choices[i]
        else:
            n=1
            while n<min(256,len(raw)-i):
                j=raw.rfind(raw[i:i+n+1],max(0,i-8191),i+n)
                if j<0:break
                k=i-j
                n+=1
        if n==1 or (n==2 and k>255):
            flag(1)
            b.append(raw[i])
            n=1
        elif n<=5 and k<=255:
            flag(0);flag(0);flag((n-2)//2);flag((n-2)%2)
            b.append(k)
        else:
            flag(0);flag(1)
            b.extend([k&255,(k>>8)*8+(n-2 if n<=9 else 0)])
            if n>9:b.append(n-1)
        i+=n
    flag(0);flag(1)
    b.extend([0,240,0])
    assert decompress(b)==raw
    return b
