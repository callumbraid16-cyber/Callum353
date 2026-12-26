// Every sound is made here, live. There are no sound files.
import {camera,V,cl} from './core.js';
let A=null,out,noise,wind,windG,beamG,beamO,musG;export const S={on:true,music:true};
export function start(){if(A){A.resume();return}A=new(window.AudioContext||window.webkitAudioContext)();const c=A.createDynamicsCompressor();out=A.createGain();out.gain.value=.8;out.connect(c);c.connect(A.destination);
  noise=A.createBuffer(1,A.sampleRate*2,A.sampleRate);const d=noise.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
  const w=A.createBufferSource();w.buffer=noise;w.loop=true;wind=A.createBiquadFilter();wind.type='bandpass';wind.frequency.value=300;wind.Q.value=.6;windG=A.createGain();windG.gain.value=0;w.connect(wind);wind.connect(windG);windG.connect(out);w.start();
  beamG=A.createGain();beamG.gain.value=0;beamG.connect(out);beamO=[110,165.5,331].map((f,i)=>{const o=A.createOscillator(),g=A.createGain();o.type=i?'sawtooth':'square';o.frequency.value=f;g.gain.value=[.5,.3,.15][i];o.connect(g);g.connect(beamG);o.start();return o});
  musG=A.createGain();musG.gain.value=.16;musG.connect(out);next=A.currentTime+.2;setInterval(score,120)}
export const mute=v=>{S.on=!v;if(out)out.gain.value=v?0:.8};export const music=v=>{S.music=v;if(musG)musG.gain.value=v?.16:0};
export function hum(speed,beam){if(!A)return;const t=A.currentTime;windG.gain.setTargetAtTime(cl((speed-4)/70,0,1)*.42,t,.12);wind.frequency.setTargetAtTime(260+speed*13,t,.15);beamG.gain.setTargetAtTime(beam?.07:0,t,.04)}
const E=V(),F=V();
function bus(p,g){const G=A.createGain();G.gain.value=g;if(p){camera.getWorldPosition(E);const d=E.distanceTo(p);G.gain.value=g/(1+d*d/900);const s=A.createStereoPanner();F.copy(p).sub(E).normalize();const m=camera.matrixWorld.elements;s.pan.value=cl(F.x*m[0]+F.y*m[1]+F.z*m[2],-1,1)*.7;G.connect(s);s.connect(out)}else G.connect(out);return G}
function hiss(to,{f=800,f2=f,q=.8,t=.3,g=1,type='bandpass',a=.004,at=0}){const n=A.createBufferSource(),b=A.createBiquadFilter(),e=A.createGain(),s=A.currentTime+at;n.buffer=noise;b.type=type;b.Q.value=q;b.frequency.setValueAtTime(f,s);b.frequency.exponentialRampToValueAtTime(Math.max(20,f2),s+t);e.gain.setValueAtTime(0,s);e.gain.linearRampToValueAtTime(g,s+a);e.gain.exponentialRampToValueAtTime(.0008,s+t);n.connect(b);b.connect(e);e.connect(to);n.start(s,Math.random());n.stop(s+t)}
function tone(to,{f=440,f2=f,t=.2,g=.5,type='sine',at=0,a=.005}){const o=A.createOscillator(),e=A.createGain(),s=A.currentTime+at;o.type=type;o.frequency.setValueAtTime(f,s);o.frequency.exponentialRampToValueAtTime(Math.max(20,f2),s+t);e.gain.setValueAtTime(0,s);e.gain.linearRampToValueAtTime(g,s+a);e.gain.exponentialRampToValueAtTime(.0008,s+t);o.connect(e);e.connect(to);o.start(s);o.stop(s+t)}
const N={
  punch(b,k){tone(b,{f:150,f2:42,t:.24,g:1});hiss(b,{f:1500,f2:300,t:.13,g:.8});tone(b,{f:620*k,f2:210,t:.09,g:.22,type:'square'})},
  swish(b){hiss(b,{f:500,f2:1500,t:.17,g:.35,a:.05})},boom(b){hiss(b,{f:900,f2:50,t:1.5,g:1.6,type:'lowpass'});tone(b,{f:75,f2:24,t:.9,g:1.1})},
  line(b){hiss(b,{f:3200,f2:900,t:.16,g:.5});tone(b,{f:520,f2:1250,t:.13,g:.2,type:'triangle'})},twang(b){tone(b,{f:330,f2:180,t:.25,g:.25,type:'triangle'})},
  leap(b){hiss(b,{f:250,f2:1100,t:.4,g:.6,a:.05})},land(b,k){tone(b,{f:85,f2:36,t:.25,g:k});hiss(b,{f:300,f2:90,t:.2,g:k*.7})},zap(b){tone(b,{f:900,f2:240,t:.16,g:.25,type:'sawtooth'})},
  hurt(b){tone(b,{f:190,f2:70,t:.25,g:.6,type:'square'});hiss(b,{f:700,f2:200,t:.2,g:.5})},soak(b){tone(b,{f:440,f2:990,t:.22,g:.3})},ping(b){for(const i of[0,1])tone(b,{f:1500,f2:1300,t:.16,g:.25,at:i*.09,type:'triangle'})},
  nova(b){tone(b,{f:60,f2:900,t:.35,g:.4,type:'sawtooth'});hiss(b,{f:1600,f2:40,t:2,g:1.8,type:'lowpass',at:.3});tone(b,{f:110,f2:28,t:1.4,g:1,at:.3})},
  blast(b,k){tone(b,{f:230*k,f2:70*k,t:.28,g:.7,type:'sawtooth'});hiss(b,{f:1900,f2:260,t:.26,g:.9});tone(b,{f:95,f2:40,t:.3,g:.9})},sink(b){tone(b,{f:300,f2:55,t:.5,g:.4,type:'triangle'});tone(b,{f:150,f2:38,t:.6,g:.6})},
  drop(b){tone(b,{f:130,f2:26,t:1.5,g:1.5});tone(b,{f:65,f2:30,t:1.2,g:.5,type:'sawtooth'});hiss(b,{f:1200,f2:40,t:1.2,g:1.2,type:'lowpass'})},
  ok(b){[523,659,784].forEach((f,i)=>tone(b,{f,t:.22,g:.25,at:i*.08,type:'triangle'}))},win(b){[392,523,659,784,1047].forEach((f,i)=>tone(b,{f,t:i>3?.8:.28,g:.3,at:i*.13,type:'triangle'}))},lose(b){[330,277,220].forEach((f,i)=>tone(b,{f,t:.4,g:.3,at:i*.2,type:'triangle'}))},
  alarm(b){for(let i=0;i<3;i++){tone(b,{f:740,t:.16,g:.2,at:i*.36,type:'square'});tone(b,{f:560,t:.16,g:.2,at:i*.36+.18,type:'square'})}},tick(b){tone(b,{f:1100,t:.06,g:.25,type:'square'})},step(b){hiss(b,{f:420,f2:160,t:.09,g:.25})},stomp(b){tone(b,{f:55,f2:22,t:.8,g:1.5});hiss(b,{f:220,f2:50,t:.6,g:1,type:'lowpass'})}};
const last={};export function play(n,p=null,g=1,k=1){if(!A||!S.on)return;const t=A.currentTime;if(t-(last[n]||0)<.03)return;last[n]=t;N[n](bus(p,g),k)}
/* the music: slow chords while it is quiet, drums and a bass when there is trouble. Original, and different every time */
let next=0,beat=0;export const mood={v:0};const CH=[[110,[0,7,12,16]],[87.3,[0,7,12,16]],[130.8,[0,7,12,16]],[98,[0,7,12,14]]],semi=(f,s)=>f*2**(s/12);
function score(){if(!S.on||!S.music||A.state!=='running'){next=Math.max(next,A.currentTime+.1);return}const st=60/112/2;while(next<A.currentTime+.3){const at=Math.max(0,next-A.currentTime),[r,c]=CH[Math.floor(beat/16)%4],b=beat%16;
    if(b===0)for(const s of c)tone(musG,{f:semi(r*2,s),t:4.2,g:.13,at,type:'triangle',a:.9});
    if(mood.v>0){if(b%4===0)tone(musG,{f:120,f2:40,t:.18,g:.9,at});if(b%8===4)hiss(musG,{f:1800,f2:900,t:.15,g:.6,at});if(b%2)hiss(musG,{f:7500,t:.04,g:.16,at,type:'highpass'});if([0,3,6,8,11,14].includes(b))tone(musG,{f:semi(r/2,b===11?7:0),t:.2,g:.5,at,type:'sawtooth'})}
    if(Math.random()<(mood.v?.4:.16))tone(musG,{f:semi(r*4,c[Math.floor(Math.random()*4)]),t:.6,g:.12,at,type:'triangle'});beat++;next+=st}}
