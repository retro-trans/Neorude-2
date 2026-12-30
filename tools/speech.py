"""Local XA speech screening. No audio is exported or mixed into the patch."""
from extract import *
import subprocess,numpy as np
from faster_whisper.vad import get_speech_timestamps
def tracks():
    with src.open('rb') as f:
        for name,(l,n) in sorted(files(f).items(),key=lambda x:('BGM' in x[0],x[0])):
            if not name.endswith(('.STR','.XDM')):continue
            f.seek(l*2352)
            raw=f.read(n//2048*2352)
            ch={}
            for p in range(0,len(raw),2352):
                if raw[p+18]&4:
                    ch.setdefault(raw[p+17],bytearray()).extend(raw[p:p+2352])
            for c,data in ch.items():
                pcm=subprocess.run(['ffmpeg','-v','quiet','-f','psxstr','-i','pipe:0','-vn','-ac','1','-ar','16000','-f','f32le','pipe:1'],input=data,stdout=subprocess.PIPE,check=True).stdout
                a=np.frombuffer(pcm,dtype='<f4')
                assert a.size>0
                yield name+'#'+str(c),a
if __name__=='__main__':
    report={}
    for k,a in tracks():
        parts=get_speech_timestamps(a,threshold=0.35,min_speech_duration_ms=180,min_silence_duration_ms=350,speech_pad_ms=100)
        cues=[[round(v['start']/16000,3),round(v['end']/16000,3)] for v in parts]
        report[k]=dict(seconds=round(a.size/16000,2),candidates=cues)
        print(k,round(a.size/16000),len(parts),flush=True)
        dump(root/'speech.json',report)
    if '--write' in sys.argv:dump('docs/speech.json',report)
