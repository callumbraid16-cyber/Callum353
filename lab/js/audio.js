// Every sound is made here from nothing, except your friends' voices.
import {V,rnd,camera} from './core.js';
let ac=null,out=null,wet=null;const B={},ears=new Map();export const A={mic:null,muted:false};
const make=(n,sec,f)=>{const b=ac.createBuffer(1,sec*ac.sampleRate|0,ac.sampleRate),d=b.getChannelData(0);f(d,ac.sampleRate);let m=0;for(const v of d)m=Math.max(m,Math.abs(v));for(let i=0;i<d.length;i++)d[i]/=m||1;B[n]=b};
const N=()=>Math.random()*2-1,TAU=Math.PI*2;
export function start(){if(ac){ac.resume();return}ac=new(window.AudioContext||window.webkitAudioContext)();out=ac.createDynamicsCompressor();out.connect(ac.destination);
  {const c=ac.createConvolver(),b=ac.createBuffer(2,ac.sampleRate*2.2,ac.sampleRate);for(let k=0;k<2;k++){const d=b.getChannelData(k);let l=0;for(let i=0;i<d.length;i++){l+=(N()-l)*.35;d[i]=l*Math.exp(-i/ac.sampleRate*2.6)}}c.buffer=b;const g=ac.createGain();g.gain.value=.5;c.connect(g).connect(out);wet=c}
  const thump=(n,f0,dec,noise)=>make(n,.35,(d,r)=>{let l=0,p=0;for(let i=0;i<d.length;i++){const t=i/r;l+=(N()-l)*noise;p+=TAU*f0*Math.exp(-t*9)/r;d[i]=(Math.sin(p)*.8+l*1.2)*Math.exp(-t*dec)}});
  thump('step',120,24,.25);thump('metal',310,17,.5);thump('stomp',62,9,.1);thump('key',900,70,.9);
  make('hum',4,(d,r)=>{let l=0;for(let i=0;i<d.length;i++){const t=i/r;l+=(N()-l)*.012;d[i]=Math.sin(TAU*50*t)*.3+Math.sin(TAU*100*t)*.12+Math.sin(TAU*150*t)*.04+l*3}});
  make('drone',6,(d,r)=>{for(let i=0;i<d.length;i++){const t=i/r;let s=0;for(const[f,k]of[[55,1],[58.3,.8],[82.5,.5],[116.5,.35],[233,.12]])s+=Math.sin(TAU*f*t+Math.sin(TAU*t/3)*2)*k*(.7+.3*Math.sin(TAU*t*2*k));d[i]=s}});
  make('scream',1.7,(d,r)=>{let p=0,q=0,l=0;for(let i=0;i<d.length;i++){const t=i/r,f=(620+500*Math.sin(Math.min(1,t*2.4)*1.6)+90*Math.sin(TAU*31*t))*(1-t*.18);p+=TAU*f/r;q+=TAU*f*1.507/r;l+=(N()-l)*.6;d[i]=Math.tanh((Math.sin(p)+Math.sin(q)*.7+l*1.3)*2.4)*Math.min(1,t*45)*Math.exp(-t*1.5)}});
  make('growl',1.9,(d,r)=>{let p=0,l=0;for(let i=0;i<d.length;i++){const t=i/r;p+=TAU*(47+13*Math.sin(t*5))/r;l+=(N()-l)*.12;d[i]=Math.tanh((((p/TAU)%1-.5)*1.4+l*2)*2)*Math.sin(Math.PI*t/1.9)*(.6+.4*Math.sin(TAU*23*t))}});
  make('laugh',2,(d,r)=>{let p=0;for(let i=0;i<d.length;i++){const t=i/r,k=Math.floor(t/.21),u=t/.21-k;p+=TAU*(470-k*26)*(1-u*.35)/r;d[i]=(Math.sin(p)+.5*Math.sin(p*2)+.3*Math.sin(p*3.02)+N()*.12)*Math.exp(-u*3.4)*Math.min(1,u*14)*Math.exp(-t*.7)}});
  // Gutcrawler's joints, Ribmaw's open lungs, and all of The Choir's mouths at once
  make('rattle',1.3,(d,r)=>{let n=0,a=0,f=900;for(let i=0;i<d.length;i++){if(i>=n){n=i+r*(.012+Math.random()*.07);a=.4+Math.random()*.6;f=600+Math.random()*1500}a*=.9965;d[i]=(Math.sin(TAU*f*i/r)*.5+N())*a*Math.min(1,(d.length-i)/r*4)}});
  make('gurgle',2.2,(d,r)=>{let p=0,q=0,l=0,b=0;for(let i=0;i<d.length;i++){const t=i/r;if(Math.random()<14/r)b=1;b*=.9993;p+=TAU*(58+16*Math.sin(t*7))/r;q+=TAU*(170+420*(1-b))/r;l+=(N()-l)*.2;d[i]=(Math.tanh(((p/TAU)%1-.5)*2+l*2.5)*.6+Math.sin(q)*b*.9)*Math.sin(Math.PI*t/2.2)}});
  make('wail',2.8,(d,r)=>{const F=[[196,1,5.1],[233,.8,4.3],[277,.8,6.2],[415,.6,5.6],[98,.9,3.1]],p=[0,0,0,0,0];let l=0;for(let i=0;i<d.length;i++){const t=i/r;let s=0;l+=(N()-l)*.5;F.forEach(([f,g,v],k)=>{const u=Math.max(0,t-k*.13);p[k]+=TAU*f*(1+.35*Math.min(1,u*1.6)-.22*Math.max(0,u-1.4)+.025*Math.sin(TAU*v*t))/r;s+=(Math.sin(p[k])+.6*Math.sin(p[k]*2)+.45*Math.sin(p[k]*3.01))*g*Math.min(1,u*7)});d[i]=Math.tanh(s*.55+l*.5)*Math.min(1,(2.8-t)*1.6)}});
  make('scrape',.6,(d,r)=>{let l=0,b=0;for(let i=0;i<d.length;i++){const t=i/r;l+=(N()-l)*.22;b+=(l-b)*.04;d[i]=(l-b)*(.5+.5*Math.sin(TAU*39*t))*Math.sin(Math.PI*t/.6)}});
  make('pick',.5,(d,r)=>{for(let i=0;i<d.length;i++){const t=i/r;d[i]=(Math.sin(TAU*(t<.09?740:1110)*t)+.4*Math.sin(TAU*2220*t))*Math.exp(-t*8)}});
  make('coins',.9,(d,r)=>{for(let i=0;i<d.length;i++){const t=i/r;let s=0;for(let k=0;k<7;k++){const u=t-k*.075;if(u>0)s+=Math.sin(6.283*(1900+((k*577)%900))*u)*Math.exp(-u*26)}d[i]=s}});
  make('plug',1.1,(d,r)=>{for(let i=0;i<d.length;i++){const t=i/r;d[i]=Math.tanh((Math.sin(TAU*100*t)+N()*.6*(Math.random()<.4))*2)*Math.exp(-t*6)+.35*Math.sin(TAU*(60+170*Math.min(1,t*2))*t)*Math.exp(-t*2.6)}});
  make('siren',2,(d,r)=>{let p=0;for(let i=0;i<d.length;i++){const t=i/r;p+=TAU*(t%1<.5?440:349)/r;d[i]=Math.tanh(Math.sin(p)*2.2)*.7}});
  make('beat',.9,(d,r)=>{for(let i=0;i<d.length;i++){const t=i/r,q=t>.24?t-.24:9;d[i]=Math.sin(TAU*52*t)*Math.exp(-t*17)+.7*Math.sin(TAU*46*q)*Math.exp(-q*17)}});
  play('hum',{g:.05,loop:true})}
const panner=(p,ref=3)=>{const q=ac.createPanner();q.panningModel='HRTF';q.refDistance=ref;q.rolloffFactor=1.3;q.positionX.value=p.x;q.positionY.value=p.y;q.positionZ.value=p.z;return q};
export function play(n,{p=null,g=1,r=1,ref=3,loop=false}={}){if(!ac||!B[n])return null;const s=ac.createBufferSource(),v=ac.createGain();s.buffer=B[n];s.loop=loop;s.playbackRate.value=loop?r:r*rnd(.95,1.05);v.gain.value=g;s.connect(v);let q=null;if(p){q=panner(p,ref);v.connect(q);q.connect(out);q.connect(wet);s.onended=()=>q.disconnect()}else{v.connect(out);if(!loop)v.connect(wet)}s.start();return{gain:x=>v.gain.setTargetAtTime(x,ac.currentTime,.15),stop(){v.gain.setTargetAtTime(0,ac.currentTime,.2);s.stop(ac.currentTime+1)}}}
/* your microphone, and friends' voices from where they stand */
export async function mic(){if(A.mic)return true;start();try{A.mic=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true}});mute(A.muted);{const n=ac.createAnalyser();n.fftSize=512;ac.createMediaStreamSource(A.mic).connect(n);ear=[n,new Float32Array(512)]}return true}catch(e){return false}}
export const mute=(v=!A.muted)=>{A.muted=v;for(const t of A.mic?.getAudioTracks()||[])t.enabled=!v};
// how loud you are talking, from 0 up. The monsters hear it too
let ear=null,loud=0;export function talk(dt){if(!ear||A.muted)return loud=0;ear[0].getFloatTimeDomainData(ear[1]);let s=0;for(const v of ear[1])s+=v*v;return loud=Math.max(Math.sqrt(s/512),loud*Math.exp(-dt*5))}
let silent=null;export const stream=()=>A.mic||(ac?(silent??=ac.createMediaStreamDestination()).stream:null);
export function voice(u,s){hush(u);if(!ac)return;const el=new Audio();el.srcObject=s;el.muted=true;el.play().catch(()=>{});const src=ac.createMediaStreamSource(s),q=panner(V(),2.4),g=ac.createGain();g.gain.value=1.3;src.connect(g).connect(q);q.connect(out);q.connect(wet);ears.set(u,{src,q,el})}
export function hush(u){const e=ears.get(u);if(e){e.src.disconnect();e.q.disconnect();ears.delete(u)}}
export function voiceAt(u,p){const e=ears.get(u);if(e){e.q.positionX.value=p.x;e.q.positionY.value=p.y;e.q.positionZ.value=p.z}}
const d=V(),w=V();export function tick(){if(!ac)return;const l=ac.listener;camera.getWorldPosition(w);camera.getWorldDirection(d);if(l.positionX){l.positionX.value=w.x;l.positionY.value=w.y;l.positionZ.value=w.z;l.forwardX.value=d.x;l.forwardY.value=d.y;l.forwardZ.value=d.z}else{l.setPosition(w.x,w.y,w.z);l.setOrientation(d.x,d.y,d.z,0,1,0)}}
