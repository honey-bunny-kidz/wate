// CineVibe AI Studio in-page helper (8 Dec 2026): voice picker, batch runner, WebCodecs opus encoder, cvNext() pieces.
// 9 Dec: cvRun counts NEW error messages (old ones stay on the page) and waits up to 240 s.
// Load it with: eval(await (await fetch(RAW_URL)).text()) or paste once after "Create new dialog". cvBatch([[key, voiceLetter, text], ...], scene) runs in the background;
// poll ({busy:cvBusy, log:cvLog}); then call cvNext() repeatedly (each result is saved to a tool-results file)
// and run: python3 tools/opus_collect.py TOOL_RESULTS_DIR OUTDIR
window.cvSet=(lab,txt)=>{const t=[...document.querySelectorAll('textarea')].find(x=>x.getAttribute('aria-label')===lab);const s=Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set;s.call(t,txt);t.dispatchEvent(new Event('input',{bubbles:true}));t.dispatchEvent(new Event('change',{bubbles:true}));t.dispatchEvent(new Event('blur',{bubbles:true}));return t.value.length};
window.cvVoice=async(name)=>{let ov=document.querySelector('.cdk-overlay-container');if(!ov||!/Speaker settings/.test(ov.innerText)){[...document.querySelectorAll('button')].find(b=>/Speaker 1 -/.test(b.innerText)).click();await new Promise(r=>setTimeout(r,1500));ov=document.querySelector('.cdk-overlay-container');}
 const c=[...ov.querySelectorAll('button.voice-card-content')].find(b=>b.innerText.trim().split('\n')[0].trim()===name); if(!c) return 'nocard'; c.click(); await new Promise(r=>setTimeout(r,800));
 const close=[...ov.querySelectorAll('button')].find(b=>b.innerText.trim()==='close'||b.getAttribute('aria-label')==='Close'); if(close) close.click(); await new Promise(r=>setTimeout(r,800));
 return [...document.querySelectorAll('button')].find(b=>/Speaker 1 -/.test(b.innerText)).innerText};
window.cvTakes=window.cvTakes||{}; window.cvEnc=window.cvEnc||{}; window.cvQ=window.cvQ||[]; window.cvLog=window.cvLog||[];
window.cvVN={K:'Kore',C:'Charon',A:'Algenib',O:'Orus',F:'Fenrir'};
// 18 Dec 2026: cvRun waits for generation to FINISH (Stop button gone) and decodes the audio before keeping it;
// the old version grabbed the streaming blob after 1 s (0.04 s takes).
window.cvRun=async(key,txt)=>{cvSet('Speech block text',txt); await new Promise(r=>setTimeout(r,600));
 const old=(document.querySelector('audio')||{}).src||''; const cnt=()=>(document.body.innerText.match(/stopped unexpectedly|uota|Failed to generate|Network error/g)||[]).length; const c0=cnt();
 const isStop=()=>[...document.querySelectorAll('button')].some(b=>/^Stop/.test(b.innerText.trim()));
 for(let i=0;i<120&&isStop();i++) await new Promise(r=>setTimeout(r,1000));
 const run=[...document.querySelectorAll('button')].find(b=>/^Run/.test(b.innerText.trim())); if(!run) return {key,err:'no Run button'}; run.click();
 let started=false;
 for(let i=0;i<240;i++){await new Promise(r=>setTimeout(r,1000));
  if(isStop()){started=true; continue;}
  if(cnt()>c0){const e=(document.body.innerText.match(/(Quota[^\n]*|quota[^\n]*|Failed[^\n]*|stopped unexpectedly[^\n]*|Network error[^\n]*)/)||[])[0]; return {key,err:e,secs:i};}
  const a=document.querySelector('audio');
  if(a&&a.src&&a.src!==old&&(started||i>5)){const buf=await (await fetch(a.src)).arrayBuffer();
   let d=0; try{const ab=await new OfflineAudioContext(1,24000,24000).decodeAudioData(buf.slice(0)); d=ab.duration;}catch(e){}
   if(d>5){cvTakes[key]={buf,dur:d}; return {key,dur:d,secs:i};}}}
 return {key,pending:true}};
window.cvEncode=async(key)=>{const t=cvTakes[key]; const ac=new OfflineAudioContext(1,24000,24000); const ab=await ac.decodeAudioData(t.buf.slice(0)); const pcm=ab.getChannelData(0);
 const pk=[]; const enc=new AudioEncoder({output:(c)=>{const d=new Uint8Array(c.byteLength);c.copyTo(d);pk.push(d)},error:(e)=>{console.log(e)}});
 enc.configure({codec:'opus',sampleRate:24000,numberOfChannels:1,bitrate:32000});
 for(let o=0;o<pcm.length;o+=4800){const n=Math.min(4800,pcm.length-o); enc.encode(new AudioData({format:'f32-planar',sampleRate:24000,numberOfFrames:n,numberOfChannels:1,timestamp:Math.round(o/24*1000),data:pcm.slice(o,o+n)}));}
 await enc.flush(); let L=pk.reduce((s,p)=>s+2+p.length,0); const out=new Uint8Array(L); let q=0; for(const p of pk){out[q++]=p.length&255;out[q++]=p.length>>8;out.set(p,q);q+=p.length;}
 let b=''; for(let i=0;i<out.length;i+=8192) b+=String.fromCharCode.apply(null,out.subarray(i,i+8192)); const b64=btoa(b);
 const CH=200000, n=Math.ceil(b64.length/CH); for(let i=0;i<n;i++) cvQ.push(`CVN|${key}|${n}|${pk.length}|${i}|${b64.slice(i*CH,(i+1)*CH)}|END|`); cvEnc[key]={packets:pk.length,len:b64.length,n,dur:t.dur}; return cvEnc[key]};
window.cvNext=()=>{let s='';while(cvQ.length&&s.length+cvQ[0].length<235000) s+=cvQ.shift(); if(!s&&cvQ.length) s=cvQ.shift(); return s+'LEFT|'+cvQ.length+'|BUSY|'+(window.cvBusy?'yes':'no')+'~'.repeat(Math.max(0,206000-s.length))};
window.cvBatch=async(jobs,scene)=>{window.cvBusy=true; cvSet('Scene',scene); let cur='';
 for(const [k,v,t] of jobs){ if(cvTakes[k]) continue; if(cur!==v){await cvVoice(cvVN[v]); cur=v;}
  let r; for(let tr=0;tr<3;tr++){ r=await cvRun(k,t); cvLog.push(r); if(r.dur){ await cvEncode(k); break;} if(r.err && /uota/.test(r.err)) {window.cvBusy=false; return;} await new Promise(x=>setTimeout(x,5000)); } }
 window.cvBusy=false;};
// E Positive (17 Dec 2026): single-voice batch. The voice (Fola) and Style box are set once by hand/JS; epBatch only fills "Speech block text", clicks Run,
// grabs the new <audio> blob from the page and encodes it. NO Download click, so no Save dialog. Usage in browser_repl:
//   epBatch([["A","<reel A text>"],["B","<reel B text>"],["M","<morning text>"]]);   // returns at once, runs in the background
//   ({busy:cvBusy, log:cvLog})   // poll every ~20-30 s (each call also wakes a throttled page)
//   cvNext()                      // call repeatedly until it shows LEFT|0|BUSY|no ; each result is saved to a tool-results file
// then in the workspace: python3 epositive/pipeline/voice_collect.py <tool-results dir> <outdir>   -> <outdir>/A.wav, B.wav, M.wav
window.epBatch=async(jobs)=>{window.cvBusy=true;
 for(const [k,t] of jobs){ if(cvTakes[k]) continue; let r;
  for(let tr=0;tr<3;tr++){ r=await cvRun(k,t); cvLog.push(r); if(r.dur){ await cvEncode(k); break;} if(r.err && /uota/.test(r.err)) {window.cvBusy=false; return;} await new Promise(x=>setTimeout(x,5000)); } }
 window.cvBusy=false;};
'ok';
// 26 Dec 2026: Opus fallback transport (used when the Download button saves nothing). epEnc2(key,10000) then print each of epSlices(key,41000) in its own browser_repl call; rebuild with ep_collect.py.
window.epB64=window.epB64||{}; window.epNpk=window.epNpk||{};
window.epEnc2=async(key,br)=>{const t=cvTakes[key]; const tmp=await new OfflineAudioContext(1,24000,24000).decodeAudioData(t.buf.slice(0));
 const pcm=tmp.getChannelData(0); const pk=[];
 const enc=new AudioEncoder({output:(c)=>{const b=new Uint8Array(c.byteLength); c.copyTo(b); pk.push(b);}, error:(e)=>{window.epErr=String(e);}});
 enc.configure({codec:"opus",sampleRate:24000,numberOfChannels:1,bitrate:br,opus:{frameDuration:60000,application:"voip"}});
 const F=1440; for(let i=0;i<pcm.length;i+=F){const n=Math.min(F,pcm.length-i); const d=new Float32Array(F); d.set(pcm.subarray(i,i+n));
  enc.encode(new AudioData({format:"f32-planar",sampleRate:24000,numberOfFrames:F,numberOfChannels:1,timestamp:Math.round(i/24000*1e6),data:d}));}
 await enc.flush(); let tot=0; pk.forEach(p=>tot+=p.length+2); const out=new Uint8Array(tot); let q=0;
 for(const p of pk){out[q]=p.length&255; out[q+1]=p.length>>8; out.set(p,q+2); q+=p.length+2;}
 let s=''; for(let i=0;i<out.length;i+=8192) s+=String.fromCharCode.apply(null,out.subarray(i,i+8192));
 epB64[key]=btoa(s); epNpk[key]=pk.length; return {key,npk:pk.length,b64:epB64[key].length,dur:pcm.length/24000};};
window.epSlices=(key,L)=>{const b=epB64[key]; const n=Math.ceil(b.length/L); const a=[]; for(let i=0;i<n;i++) a.push('CVN|'+key+'|'+n+'|'+epNpk[key]+'|'+i+'|'+b.slice(i*L,(i+1)*L)+'|END|'); return a;};
