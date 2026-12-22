import json,sys,subprocess,re
js,wav=sys.argv[1],sys.argv[2]
parts=json.load(open(js))["voice"].split(" ... ")
dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",wav]))
out=subprocess.run(["ffmpeg","-i",wav,"-af","silencedetect=n=-35dB:d=0.25","-f","null","-"],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r"silence_start: ([0-9.]+)",out)];en=[float(x) for x in re.findall(r"silence_end: ([0-9.]+)",out)]
sil=list(zip(st,en))
speech_start=sil[0][1] if sil and sil[0][0]<0.1 else 0
L=[len(p) for p in parts];T=sum(L);c=0;res=[]
for l in L[:-1]:
    c+=l;est=speech_start+(dur-speech_start-0.4)*c/T
    best=min(sil,key=lambda s:abs((s[0]+s[1])/2-est))
    res.append((round(est,2),round((best[0]+best[1])/2,2),round(best[1]-best[0],2)))
print(dur,res)
print(",".join(str(r[1]) for r in res))
