// Every sound is made here from nothing, except voices.
import {V,cl,camera,rnd,pick} from './core.js';
export let ac=null,out=null;let B={},bed=[];const _f=V(),_u=V(),_p=V();
export const A={mic:null,level:0,muted:false,clips:[],state:'off',tape:true};
const N=()=>Math.random()*2-1,saw=x=>2*(x%1)-1,TAU=Math.PI*2;
const make=(s,f)=>{const r=ac.sampleRate,n=s*r|0,b=ac.createBuffer(1,n,r),d=b.getChannelData(0);let m=1e-6;for(let i=0;i<n;i++){d[i]=f(i/r,i/n);m=Math.max(m,Math.abs(d[i]))}for(let i=0;i<n;i++)d[i]*=.9/m;return b};
export function start(){if(ac){ac.resume();return}ac=new(window.AudioContext||window.webkitAudioContext)();out=ac.createDynamicsCompressor();const g=ac.createGain();g.gain.value=.9;out.connect(g).connect(ac.destination);tapeEar();
  let a=0,b=0,l=0,h=0;const sr=ac.sampleRate,low=(c)=>{l+=(N()-l)*c;return l},ph=(f)=>{a+=f/sr;return a};
  const T=(n,s,f)=>{a=b=l=h=0;B[n]=make(s,f)};
  T('ground',.16,(s,k)=>low(.12)*Math.exp(-s*34));T('wood',.18,(s)=>(Math.sin(s*TAU*150)*.7+low(.3))*Math.exp(-s*30));T('metal',.5,s=>(Math.sin(s*TAU*412)+.6*Math.sin(s*TAU*873)+.4*Math.sin(s*TAU*1391)+low(.5)*Math.exp(-s*60))*Math.exp(-s*11));T('stone',.12,s=>low(.45)*Math.exp(-s*52));
  T('click',.05,s=>N()*Math.exp(-s*260));T('rec',.3,(s,k)=>Math.sin(s*TAU*(k<.45?880:1320))*(k%.5<.3?1:0)*.6);T('stop',.3,(s,k)=>Math.sin(s*TAU*(k<.45?1320:760))*(k%.5<.3?1:0)*.6);
  T('flies',2.2,(s,k)=>{const f=s*TAU*(172+14*Math.sin(s*9)+9*Math.sin(s*31));return(Math.sin(f)+.6*Math.sin(f*2.02)+.35*Math.sin(f*3.01))*.3*Math.sin(k*Math.PI)*(.6+.4*Math.sin(s*13))});T('key',.12,(s,k)=>(N()*.5+Math.sin(s*TAU*1250)*.4)*Math.exp(-s*26));T('roger',.42,(s,k)=>k<.35?Math.sin(s*TAU*1480)*.55:N()*.6*Math.exp(-(k-.35)*7));T('ping',.3,s=>(Math.sin(s*TAU*1175)+.6*Math.sin(s*TAU*1760))*Math.exp(-s*16));
  T('grab',.09,s=>low(.6)*Math.exp(-s*55));T('no',.22,s=>saw(s*140)*Math.exp(-s*8));T('buy',.5,(s,k)=>(Math.sin(s*TAU*1046)+Math.sin(s*TAU*(k>.2?1568:1318)))*Math.exp(-s*7));
  T('flash',.35,s=>N()*Math.exp(-s*40)+.3*Math.sin(s*TAU*(3000-s*4000))*Math.exp(-s*14));T('charge',2.4,(s,k)=>Math.sin(ph(900+k*5200)*TAU)*.4*Math.sin(k*3.14));
  T('ignite',1.1,(s,k)=>{l+=(N()-l)*.7;return l*(Math.exp(-s*3)+.2)*(1-k)});T('hiss',2,()=>{l+=(N()-l)*.8;return(N()-l)*.6});
  T('bang',.5,s=>Math.tanh((N()*Math.exp(-s*45)*3+low(.25)*Math.exp(-s*13)*4)));T('spring',.8,(s,k)=>{a+=(170+330*k+60*Math.sin(s*70))/sr;return Math.sin(a*TAU)*Math.exp(-s*5)});T('horn',1.1,(s,k)=>{a+=437/sr;b+=553/sr;return Math.tanh((saw(a)+saw(b)+.25*N())*2.2)*Math.min(1,s*60)*Math.min(1,(1-k)*9)});
  T('beep',.14,s=>Math.sin(s*TAU*1900)*Math.exp(-s*12));
  T('scream',2,(s,k)=>{h+=(N()-h)*.02;const f=(480+860*Math.sin(Math.min(1,k*3)*1.57)-360*k*k)*(1+h*1.7+.05*Math.sin(s*190));a+=f/sr;b+=f*1.507/sr;return Math.tanh((saw(a)*.5+saw(b)*.4+N()*.5)*2.4*(.7+.3*Math.sin(s*430)))*Math.min(1,s*40)*Math.pow(1-k,.7)});
  T('growl',2.6,(s,k)=>{low(.05);a+=(44+9*Math.sin(s*2.1)+l*30)/sr;b+=59/sr;return Math.tanh((saw(a)+.6*saw(b)+l*3)*1.8)*(.55+.45*Math.sin(s*68))*Math.sin(k*3.14)});
  T('snap',.5,(s)=>{const x=[0,.05,.11,.2,.24].reduce((q,t)=>q+(s>t?Math.exp(-(s-t)*170)*N():0),0);return x});       // the Stalker arriving: joints
  // meat and bone
  T('tear',1.1,(s,k)=>{l+=(N()-l)*(.25+.5*Math.random());const g=((s*(34+30*k))%1<.45?1:.25);return Math.tanh(l*2.4)*g*Math.sin(Math.min(1,k*1.15)*3.14)});
  T('crunch',.7,s=>{let x=0;for(const t of[0,.07,.11,.19,.3,.34,.47])if(s>t){const e=Math.exp(-(s-t)*75);x+=e*(N()*.8+Math.sin((s-t)*TAU*170)*.9)}return Math.tanh(x*1.7)+low(.2)*Math.exp(-s*5)*.8});
  T('squelch',.5,(s,k)=>{a+=(90+240*Math.abs(Math.sin(s*31))*(1-k)+70*N())/sr;low(.2);return(Math.sin(a*TAU)*.7+l)*Math.sin(k*3.14)*(.35+.65*Math.abs(Math.sin(s*43)))});
  T('gurgle',2.4,(s,k)=>{const q=Math.sin(s*TAU*(9+5*Math.sin(s*3)));a+=(88+30*q+26*N())/sr;low(.12);return Math.tanh((saw(a)*.6+l*2)*(q>0?1.6:.25))*Math.sin(k*3.14)});
  T('breath',2.8,(s,k)=>{l+=(N()-l)*(k<.45?.32:.16);const e=k<.42?Math.sin(k/.42*3.14):.8*Math.sin((k-.46)/.54*3.14);a+=(58+10*N())/sr;return e>0?(l+.35*saw(a)*(k>.46?1:.2))*e:0});
  T('whisper',2.6,(s,k)=>{h=(Math.sin(s*7.3)+Math.sin(s*12.1+1)+Math.sin(s*4.4+2))/3;l+=(N()-l)*(.35+.3*h);b+=(l-b)*.12;return(l-b)*Math.max(0,.35+h)*Math.sin(k*3.14)});
  T('shriek',1.9,(s,k)=>{h+=(N()-h)*.03;const f=(1150+900*Math.sin(Math.min(1,k*5)*1.57)-500*k)*(1+h*2.6);a+=f/sr;b+=f*.4975/sr;l+=(N()-l)*.7;return Math.tanh((saw(a)*.55+saw(b)*.7+saw(a*1.334)*.4+l*1.1)*2.8*(.55+.45*Math.sin(s*TAU*37)))*Math.min(1,s*90)*Math.pow(1-k,.5)});
  T('sob',2.2,(s,k)=>{const u=(s*1.75)%1,e=Math.sin(Math.min(1,u*1.5)*3.14)*(1-k*.6);a+=(520-150*u+14*Math.sin(s*39)-60*k)/sr;l+=(N()-l)*.35;return Math.tanh((Math.sin(a*TAU)*.8+.35*saw(a)*.5+l*(u>.66?1.1:.35))*1.1)*Math.max(e,u>.66?.35*(1-k):0)*.7});
  T('chitter',.9,(s,k)=>{const q=s*(26+14*Math.sin(s*11));return(q%1<.16?N()+Math.sin(s*TAU*1500):0)*(1-k)});
  T('dread',6,(s,k)=>{let x=0;for(const[i,f]of[41,43.6,58,61.7,87].entries())x+=Math.sin(s*TAU*f+2*Math.sin(s*(1.1+i*.37)))*(1+.3*i*k);low(.03);return Math.tanh((x*.3+l*1.6))*Math.min(1,s*1.2)*(k>.85?(1-k)/.15:1)});
  T('creak',1.6,(s,k)=>{a+=(70+60*Math.sin(k*5)+24*N())/sr;const p=a%1;return(p<.08?1:0)*N()*.5+Math.sin(s*TAU*(310+90*Math.sin(k*4)))*(p<.2?.5:0)*Math.sin(k*3.14)});
  T('thunder',6,(s,k)=>{low(.018+.03*Math.exp(-s*2));h+=(l-h)*.25;return(h*3+(N()*.25*Math.exp(-s*16)))*Math.min(1,s*14)*Math.exp(-s*.62)*(.55+.45*Math.sin(s*3.1+Math.sin(s*5.7)*2))*(1-k)});T('wetstep',.22,(s,k)=>{l+=(N()-l)*.5;return(N()-l)*Math.exp(-s*24)*(.5+.5*Math.sin(s*90))+Math.sin(s*TAU*(500+1900*s))*.16*Math.exp(-s*20)});
  T('can',.4,s=>[1870,2710,3390,4480].reduce((q,f,i)=>q+Math.sin(s*TAU*f)*Math.exp(-s*(17+i*6)),0)*.4+N()*Math.exp(-s*70)*.6);T('glass',.5,s=>[2310,3920,5630].reduce((q,f,i)=>q+Math.sin(s*TAU*f)*Math.exp(-s*(12+i*7))/(1+i),0)+N()*.4*Math.exp(-s*120));
  T('drip',.25,s=>Math.sin(s*TAU*(900+2600*s))*Math.exp(-s*22));T('hiss2',1.2,(s,k)=>{l+=(N()-l)*.5;return(N()-l)*Math.sin(k*3.14)*(.6+.4*Math.sin(s*170))});
  T('skitter',.7,(s,k)=>((s*21)%1<.12?N():0)*(1-k));T('drop',.8,(s,k)=>low(.08)*k);
  T('sting',1.6,(s,k)=>{let x=0;for(const[i,f]of[1,1.059,1.414,1.498,2.12].entries())x+=saw(s*620*f*(1+.004*Math.sin(s*38+i)));return Math.tanh(x*.6)*Math.min(1,s*70)*Math.pow(1-k,2.4)});
  T('static',1.5,(s,k)=>{l+=(N()-l)*.9;return l*(.5+.5*Math.sin(s*31)*Math.sin(s*7))});T('cold',3,(s,k)=>(Math.sin(s*TAU*1730)+Math.sin(s*TAU*1737.5)+.4*Math.sin(s*TAU*2603))*Math.sin(k*3.14)*.5);
  T('engine',4,(s,k)=>{const f=34+(k<.25?k*60:0);a+=f/sr;low(.06);return Math.tanh((saw(a)*.5+Math.sin(a*TAU*2)*.6+l*2)*1.4)*Math.min(1,s*3)*(k>.8?(1-k)*5:1)});T('door',.9,s=>(s<.06?N():0)+(s>.5?low(.1)*Math.exp(-(s-.5)*18)*2:0)+Math.sin(s*TAU*90)*Math.exp(-s*16));
  T('beat',.8,s=>Math.sin(s*TAU*52)*Math.exp(-s*20)+.7*(s>.24?Math.sin((s-.24)*TAU*46)*Math.exp(-(s-.24)*18):0));T('crowd',2.5,(s,k)=>{l+=(N()-l)*.25;return l*Math.sin(k*3.14)*(.7+.3*Math.sin(s*44+3*Math.sin(s*9)))});
  // what the Mimic says when it has heard nobody yet: an ape calling, almost right
  for(let i=0;i<3;i++)T('call'+i,1.5,(s,k)=>{const n=3-i%2,u=k*n%1,f=(190+i*34)*(1+.55*Math.sin(u*3.14)+.03*Math.sin(s*47));a+=f/sr;const v=saw(a);l+=(v-l)*(.1+.16*Math.sin(u*3.14));return(l+.08*N())*Math.pow(Math.sin(u*3.14),.7)*(1-k*.3)});
  T('pant',.95,(s,k)=>{l+=(N()-l)*(k<.42?.5:.24);const e=k<.38?Math.sin(k/.38*3.14):.85*Math.sin(Math.max(0,k-.44)/.56*3.14);return(N()*.12+l)*e*e});
  T('owl',2.3,(s,k)=>{const e=[[.0,.28],[.42,.16],[.62,.16],[.95,.75]].reduce((q,[t,d])=>q+(s>t&&s<t+d?Math.sin((s-t)/d*3.14):0),0);a+=(355+22*e+3*Math.sin(s*32))/sr;return(Math.sin(a*TAU)+.18*Math.sin(a*TAU*2)+.03*N())*e});
  T('rustle',1.3,(s,k)=>{l+=(N()-l)*.65;return(N()-l)*Math.sin(k*3.14)*(.25+.75*Math.abs(Math.sin(s*17)*Math.sin(s*29+1)))});T('crack',.6,s=>[0,.035,.3].reduce((q,t,i)=>q+(s>t?Math.exp(-(s-t)*(90-i*15))*(N()+.6*Math.sin((s-t)*TAU*620))*(1-i*.3):0),0));
  T('groan',3.4,(s,k)=>{a+=(62+16*Math.sin(s*1.7)+7*Math.sin(s*5.1))/sr;b+=(143+20*Math.sin(s*1.1))/sr;low(.04);return(Math.sin(a*TAU+1.6*Math.sin(b*TAU))+.4*Math.sin(b*TAU*2.7)+l*2)*Math.sin(k*3.14)**1.5});
  T('clang',1.8,s=>[211,347,589,822,1307].reduce((q,f,i)=>q+Math.sin(s*TAU*f)*Math.exp(-s*(2.4+i*1.3))/(1+i*.4),0)+N()*Math.exp(-s*70));T('land',.35,s=>low(.05)*Math.exp(-s*16)*3+Math.sin(s*TAU*(74-60*s))*Math.exp(-s*17));
  // echoes: a small hard room, and a big far one
  wet=ac.createGain();rooms=[[.55,.2],[quiet?1.7:2.6,.55]].map(([len,dark])=>{const c=ac.createConvolver(),g=ac.createGain(),n=len*sr|0,i=ac.createBuffer(2,n,sr);for(const q of[0,1]){const d=i.getChannelData(q);let z=0;for(let x=0;x<n;x++){const k=x/n;z+=(N()-z)*(1-dark-.3*k);d[x]=z*Math.exp(-k*6.2)*(x<sr*.004?x/(sr*.004):1)}for(let e=0;e<7;e++)d[(.006+Math.random()*.05*len)*sr|0]+=(Math.random()-.5)*1.6}c.buffer=i;g.gain.value=0;wet.connect(c).connect(g).connect(out);return g});
  // beds: wind, and a low room hum
  T('rain',5,(s,k)=>{l+=(N()-l)*.42;b+=(l-b)*.05;h=Math.random()<.0016?1:h*.93;return(l-b)*.34*(1+.12*Math.sin(k*TAU*3))+h*N()*.55});T('wind',7,(s,k)=>{l+=(N()-l)*(.012+.01*Math.sin(k*TAU));h+=(l-h)*.3;return h});T('hum',4,(s)=>Math.sin(s*TAU*50)+.5*Math.sin(s*TAU*100)+.25*Math.sin(s*TAU*150)+.2*low(.02))}
/* what the room does to sound: size is how far off the walls are, open is how much sky there is */
let wet=null,rooms=[];const quiet=/OculusBrowser|Quest|Pico|Mobi|Android|iPhone/i.test(navigator.userAgent);
export function room(size,open){if(!rooms.length)return;const t=ac.currentTime,big=cl((size-2.2)/6,0,1),shut=1-open;rooms[0].gain.setTargetAtTime((.5-.3*big)*shut*shut,t,.35);rooms[1].gain.setTargetAtTime(.05+.5*big*shut,t,.35)}
/* what is between you and a sound: a wall takes the top off it, and distance does a little too */
const live=new Set();let li=0;
const muffle=(e,now)=>{const p=e.pos,d=p.distanceTo(_p),w=A.wall?.(p),t=ac.currentTime,f=Math.min(20000,w?e.min+2600/(1+d*.35):22000*Math.exp(-d/30)),g=w?.72:1;if(now){e.lp.frequency.value=f;e.lp.gain_.gain.value=g}else{e.lp.frequency.setTargetAtTime(f,t,.09);e.lp.gain_.gain.setTargetAtTime(g,t,.09)}};
const lowpass=()=>{const f=ac.createBiquadFilter();f.type='lowpass';f.Q.value=.3;f.gain_=ac.createGain();f.connect(f.gain_);return f};
export function hear(){if(!ac)return;const L=[...live];for(let i=0;i<Math.min(2,L.length);i++)muffle(L[li++%L.length])}
export const bedGain=(n,k)=>{for(const b of bed)if(b.n===n&&Math.abs(k-(b.k??1))>.02){b.k=k;b.g.gain.setTargetAtTime(b.v*k,ac.currentTime,.5)}};
export function beds(list){for(const b of bed){b.g.gain.setTargetAtTime(0,ac.currentTime,.6);b.s.stop(ac.currentTime+3)}bed=[];if(!ac)return;for(const[n,v,r=1]of list){const s=ac.createBufferSource(),g=ac.createGain();s.buffer=B[n];s.loop=true;s.playbackRate.value=r;g.gain.value=0;g.gain.setTargetAtTime(v,ac.currentTime,1.5);s.connect(g).connect(out);s.start();bed.push({s,g,n,v})}}
const panner=(p,ref=3)=>{const q=ac.createPanner();q.panningModel='HRTF';q.refDistance=ref;q.rolloffFactor=1.25;q.positionX.value=p.x;q.positionY.value=p.y;q.positionZ.value=p.z;return q};
export function play(n,{p=null,g=1,r=1,ref=3,loop=false,buf=null,echo=false,exact=false}={}){if(!ac||!(buf||B[n]))return null;const s=ac.createBufferSource(),v=ac.createGain();s.buffer=buf||B[n];s.loop=loop;s.playbackRate.value=exact?r:r*rnd(.96,1.04);v.gain.value=g;s.connect(v);let q=null;let e=null;if(p){q=panner(p,ref);const lp=lowpass();e={pos:V(p.x,p.y,p.z),lp,min:420};muffle(e,true);live.add(e);s.onended=()=>{live.delete(e);q.disconnect()};v.connect(lp);lp.gain_.connect(q);q.connect(out);if(wet)q.connect(wet)}else{v.connect(out);if(echo&&wet)v.connect(wet)}s.start();return{s,v,q,stop(t=.1){v.gain.setTargetAtTime(0,ac.currentTime,t);s.stop(ac.currentTime+t*5)},at(p){if(q){e.pos.copy(p);q.positionX.value=p.x;q.positionY.value=p.y;q.positionZ.value=p.z}}}}
export function ears(){if(!ac)return;const l=ac.listener;camera.getWorldPosition(_p);camera.getWorldDirection(_f);_u.set(0,1,0).transformDirection(camera.matrixWorld);if(l.positionX){const t=ac.currentTime+.02;for(const[k,v]of[['positionX',_p.x],['positionY',_p.y],['positionZ',_p.z],['forwardX',_f.x],['forwardY',_f.y],['forwardZ',_f.z],['upX',_u.x],['upY',_u.y],['upZ',_u.z]])l[k].linearRampToValueAtTime(v,t)}else{l.setPosition(_p.x,_p.y,_p.z);l.setOrientation(_f.x,_f.y,_f.z,_u.x,_u.y,_u.z)}}

/* ---------- your microphone. How loud you are is what monsters hear. Short bits of loud talk are kept in memory, on this
   device only, for the Mimic to play back, and they are gone when the page closes ---------- */
const listen=(stream,who)=>{const src=ac.createMediaStreamSource(stream),an=ac.createAnalyser();an.fftSize=512;src.connect(an);const buf=new Float32Array(512),w={who,src,level:0,busy:false,stream,quiet:0};w.tick=()=>{an.getFloatTimeDomainData(buf);let e=0;for(const x of buf)e+=x*x;const v=cl(Math.sqrt(e/512)*7,0,1);w.level+=(v-w.level)*(v>w.level?.5:.12);if(w.level>.3&&!w.busy&&A.keep&&performance.now()-w.quiet>4000)cut(w)};return w};
function cut(w){if(!window.MediaRecorder)return;let r;try{r=new MediaRecorder(w.stream)}catch(e){return}w.busy=true;const d=[];r.ondataavailable=e=>d.push(e.data);r.onstop=async()=>{w.busy=false;w.quiet=performance.now();try{const b=await ac.decodeAudioData(await new Blob(d,{type:r.mimeType}).arrayBuffer());A.clips.push({who:w.who,b});if(A.clips.length>14)A.clips.shift()}catch(e){}};r.start();setTimeout(()=>{if(r.state!=='inactive')r.stop()},rnd(1300,2400))}
export const ears_=new Map(),silenced=new Set();let me=null;
export async function mic(){if(A.mic)return true;start();try{A.mic=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:false}});me=listen(A.mic,'me');if(ear)me.src.connect(ear.mic);A.state='on';return true}catch(e){A.state='blocked';return false}}
const open_=()=>{if(A.mic)for(const t of A.mic.getAudioTracks())t.enabled=!A.muted||!!A.ptt};export function mute(v=!A.muted){A.muted=v;open_()}export const ptt=v=>{if(A.ptt!==v){A.ptt=v;open_()}};
/* a friend's voice, from where they stand */
export function voice(u,stream){hush(u);if(!ac)return;const el=new Audio();el.srcObject=stream;el.muted=true;el.play().catch(()=>{});const w=listen(stream,u),q=panner(V(),2.4),g=ac.createGain(),lp=lowpass(),e={pos:V(),lp,min:1300};w.src.connect(g).connect(lp);lp.gain_.connect(q);q.connect(out);if(wet)q.connect(wet);live.add(e);ears_.set(u,{w,q,g,el,e})}
export function hush(u){const v=ears_.get(u);if(v){live.delete(v.e);v.w.src.disconnect();v.q.disconnect();if(v.r){v.r.n.stop();v.r.q.disconnect()}ears_.delete(u)}}
export const voiceAt=(u,p,on)=>{const v=ears_.get(u);if(v){v.e.pos.copy(p);v.q.positionX.value=p.x;v.q.positionY.value=p.y;v.q.positionZ.value=p.z;v.g.gain.value=on&&!silenced.has(u)?1.3:0}},loud=u=>ears_.get(u)?.w.level||0;
/* the same voice again, out of a walkie-talkie: thin, crushed and full of hiss. bad (0 to 1) is how much is in the way */
let crush=null;function set(){const f=ac.createBiquadFilter(),l=ac.createBiquadFilter(),s=ac.createWaveShaper(),o=ac.createGain(),h=ac.createGain(),n=ac.createBufferSource(),q=panner(V(),1.6);f.type='highpass';f.frequency.value=520;l.type='lowpass';l.frequency.value=2700;if(!crush){crush=new Float32Array(257);for(let i=0;i<257;i++)crush[i]=Math.tanh((i/128-1)*7)*.8}s.curve=crush;n.buffer=B.static;n.loop=true;o.gain.value=h.gain.value=0;f.connect(l).connect(s).connect(o).connect(q);n.connect(h).connect(q);q.connect(out);n.start();return{f,o,h,n,q}}
export function radioVoice(u,on,p,bad=0){const v=ears_.get(u);if(!v)return;if(!v.r){if(!on)return;v.r=set();v.w.src.connect(v.r.f)}const r=v.r,t=ac.currentTime;if(p){r.q.positionX.value=p.x;r.q.positionY.value=p.y;r.q.positionZ.value=p.z}const go=on&&!silenced.has(u),cut_=Math.random()<bad*.5?.08:1;r.o.gain.setTargetAtTime(go?1.1*(1-bad*.45)*cut_:0,t,.02);r.h.gain.setTargetAtTime(go?.035+.3*bad*(.5+Math.random()):0,t,.03)}
/* something else on the channel */
export function radioClip(p,buf){if(!ac)return;const r=set(),s=ac.createBufferSource(),d=(buf||B.call1).duration/.82;s.buffer=buf||B.call1;s.playbackRate.value=.82;r.q.positionX.value=p.x;r.q.positionY.value=p.y;r.q.positionZ.value=p.z;r.o.gain.value=.9;r.h.gain.value=.16;s.connect(r.f);s.start(ac.currentTime+.5);setTimeout(()=>{r.n.stop();r.q.disconnect()},(d+1.1)*1000);return d+1.1}
export function tickMic(){if(me){me.tick();A.level=A.muted&&!A.ptt?0:me.level}for(const v of ears_.values())v.w.tick()}
/* ---------- the sound on the tape: your voice, friends as you hear them, and whatever else is out there. Kept as one byte a
   sample (the old telephone way), because every browser can read that back ---------- */
const RATE=12000,LONG=6*RATE;let ear=null;
function tapeEar(){const bus=ac.createBiquadFilter(),mic=ac.createGain(),room=ac.createGain();bus.type='lowpass';bus.frequency.value=5000;mic.gain.value=1.5;room.gain.value=.5;mic.connect(bus);out.connect(room).connect(bus);ear={mic,on:false,got:0,L:[]};
  ac.audioWorklet?.addModule(new URL('./ears.js',import.meta.url).href).then(()=>{const n=new AudioWorkletNode(ac,'ears',{outputChannelCount:[1]});n.port.onmessage=e=>{const E=ear;E.L.push(e.data);E.got+=e.data.length;if(E.L.length>LONG*1.4/512)E.L.shift()};bus.connect(n).connect(ac.destination);ear.n=n;if(ear.on)n.port.postMessage(true)}).catch(()=>{})}
export function tapeOn(v){v=v&&A.tape;if(ear&&ear.on!==v){ear.on=v;ear.n?.port.postMessage(v)}}
export const heardAt=()=>ear?ear.got:0;
export function heard(from,secs){if(!ear?.L.length||!A.tape)return null;const n=Math.min(LONG,ear.got-from,Math.round(secs*RATE));if(n<RATE*.2)return null;const o=new Float32Array(n);let p=ear.got-ear.L.length*512;if(from<p)return null;for(const c of ear.L){const i=p-from;if(i>-512&&i<n)for(let k=Math.max(0,-i);k<512&&i+k<n;k++)o[i+k]=c[k];p+=512}return o}
export function pack(f){let m=.02;for(const x of f)m=Math.max(m,Math.abs(x));const g=Math.min(4,.92/m),n=f.length;let s='';for(let i=0;i<n;i++){const x=cl(f[i]*g*Math.min(1,i/120,(n-1-i)/120),-1,1),y=Math.log1p(255*Math.abs(x))/Math.log(256);s+=String.fromCharCode(Math.round(127.5+(x<0?-y:y)*127.5))}return btoa(s)}
export function unpack(t){if(!ac||typeof t!=='string'||t.length>LONG*4/3+8||!/^[A-Za-z0-9+/]+=*$/.test(t))return null;let s;try{s=atob(t)}catch(e){return null}const b=ac.createBuffer(1,s.length,RATE),d=b.getChannelData(0);for(let i=0;i<s.length;i++){const y=(s.charCodeAt(i)-127.5)/127.5;d[i]=Math.sign(y)*(Math.pow(256,Math.abs(y))-1)/255}return b}
export const mimicVoice=()=>A.clips.length?pick(A.clips).b:null;
