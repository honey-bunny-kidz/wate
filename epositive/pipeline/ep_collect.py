# Rebuild a WAV from CVN|key|n|packets|i|b64|END| pieces printed by browser_repl (in-page epEnc2: WebCodecs Opus 24 kHz mono, 60 ms frames, 2-byte LE length per packet).
# In the page: epEnc2=async(key,br)=>{... AudioEncoder({codec:"opus",sampleRate:24000,numberOfChannels:1,bitrate:br,opus:{frameDuration:60000,application:"voip"}}) ...; epB64[key]=btoa(lenprefixed packets)}
# Usage: python3 ep_collect.py SESSION.jsonl KEY out/voice.wav
import json,re,base64,struct,sys,subprocess,os
J=sys.argv[1]; key=sys.argv[2]; out=sys.argv[3]
T=[]
for i in range(256):
    c=i<<24
    for _ in range(8): c=((c<<1)^0x04C11DB7)&0xffffffff if c&0x80000000 else (c<<1)&0xffffffff
    T.append(c)
def crc(d):
    c=0
    for b in d: c=((c<<8)&0xffffffff)^T[((c>>24)^b)&0xff]
    return c
def page(pk,gran,serial,seq,ht):
    segs=[]
    for p in pk:
        n=len(p)
        while n>=255: segs.append(255); n-=255
        segs.append(n)
    h=b'OggS'+bytes([0,ht])+struct.pack('<qIII',gran,serial,seq,0)+bytes([len(segs)])+bytes(segs)
    body=b''.join(pk); c=crc(h+body)
    return h[:22]+struct.pack('<I',c)+h[26:]+body
pieces={}
pat=re.compile(r'CVN\|'+key+r'\|(\d+)\|(\d+)\|(\d+)\|([A-Za-z0-9+/=]+)\|END\|')
for line in open(J):
    for m in pat.finditer(line):
        pieces[int(m.group(3))]=(int(m.group(1)),int(m.group(2)),m.group(4))
n,npk,_=pieces[0]
assert sorted(pieces)==list(range(n)), sorted(pieces)
raw=base64.b64decode(''.join(pieces[i][2] for i in range(n)))
pk=[];q=0
while q<len(raw):
    L=raw[q]|(raw[q+1]<<8); q+=2; pk.append(raw[q:q+L]); q+=L
assert len(pk)==npk,(len(pk),npk)
fd=int(sys.argv[4]) if len(sys.argv)>4 else 2880  # samples @48k per packet
serial=0x45503031
head=b'OpusHead'+bytes([1,1])+struct.pack('<HIhB',312,24000,0,0)
tags=b'OpusTags'+struct.pack('<I',2)+b'ep'+struct.pack('<I',0)
ogg=page([head],0,serial,0,2)+page([tags],0,serial,1,0)
seq=2;gran=312
for i in range(0,len(pk),50):
    grp=pk[i:i+50]; gran+=fd*len(grp)
    ogg+=page(grp,gran,serial,seq,4 if i+50>=len(pk) else 0); seq+=1
open(out+'.opus','wb').write(ogg)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',out+'.opus','-ar','24000','-ac','1',out],check=True)
print(out, subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',out],capture_output=True,text=True).stdout.strip())
