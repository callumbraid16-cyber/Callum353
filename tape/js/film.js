// Filming. A camera draws what it sees into a small picture; while it records, those pictures are kept on the graphics chip
// (204 of them to a tape) and every fifth of a second the shot is judged. At the van the best bits are cut out and uploaded.
import {T,V,cl,renderer,scene,camera,lite,U,L_NIGHT,L_SELF,inVR,rnd} from './core.js';
import {world,blocked,camLight,torch,flares} from './world.js';import {items,ST,record,pop,tell} from './items.js';import {P} from './player.js';import {G,net,ui} from './state.js';import {A,loud,play} from './audio.js';import * as Gore from './gore.js';
Gore.near.push((p,n)=>{for(const i of items.values())if(i.type==='cam'&&i.p.distanceTo(p)<2.6)i.blood=Math.min(1,(i.blood||0)+n/70)});
const W=lite?192:256,H=W*3/4,TW=160,TH=120,COLS=12,ROWS=17,FRAMES=COLS*ROWS,AW=1920,AH=2040;
const eye=new T.PerspectiveCamera(46,4/3,.1,120);eye.layers.enable(L_SELF);scene.add(eye);
const ortho=new T.OrthographicCamera(-1,1,1,-1,0,1),flat=new T.Mesh(new T.PlaneGeometry(2,2)),flatS=new T.Scene();flatS.add(flat);flat.frustumCulled=false;
const hud=(()=>{const c=document.createElement('canvas');c.width=256;c.height=192;const t=new T.CanvasTexture(c);return{c,g:c.getContext('2d'),t}})();
// the look of old tape. The same for the flip-out screen and for what is kept
const look=(over)=>new T.ShaderMaterial({uniforms:{tL:{value:null},tH:{value:over?hud.t:null},uT:U.time,uN:{value:0},uS:{value:0},uO:{value:1},uB:{value:0},tB:{value:Gore.art.t}},depthTest:over,depthWrite:over,vertexShader:'varying vec2 vU;void main(){vU=uv;gl_Position='+(over?'projectionMatrix*modelViewMatrix*vec4(position,1.)':'vec4(position.xy,0.,1.)')+';}',
  fragmentShader:`uniform sampler2D tL,tH,tB;uniform float uT,uN,uS,uO,uB;varying vec2 vU;float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}
  void main(){vec2 u=vU;u.x+=(h(vec2(floor(u.y*90.),floor(uT*24.)))-.5)*(.003+uS*.06);u.x+=.012*uS*sin(u.y*30.+uT*9.);vec3 c=vec3(texture2D(tL,u+vec2(.003,0.)).r,texture2D(tL,u).g,texture2D(tL,u-vec2(.003,0.)).b)*2.1;
   if(uN>.5){float l=dot(c,vec3(.35,.5,.15))*1.6;c=vec3(l*.16,l,l*.32)+vec3(0.,.012,.004);}
   c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1./2.2));float n=h(u*vec2(311.,173.)+fract(uT)*7.);c+=(n-.5)*(.07+uS*.8);c*=.93+.07*sin(vU.y*380.);vec2 q=vU-.5;c*=1.-dot(q,q)*.7;c=mix(c,vec3(n*.6),uS*.6);
   if(uB>.01){float bl=max(texture2D(tB,vec2(.5,.5)+fract(vU*.8+vec2(.35,.3))*.5).a,texture2D(tB,vec2(.0,.5)+clamp((vU-vec2(-.25,.45))*1.1,0.,1.)*.5).a);c=mix(c,vec3(.2,.01,.005)*(.6+n*.5),smoothstep(1.-uB,1.15-uB*.6,bl)*.88);}
   ${over?'vec4 t=texture2D(tH,vU);c=mix(c,t.rgb,t.a*uO);':''}gl_FragColor=vec4(c,1.);}`});
const keepM=look(false),geo=new T.PlaneGeometry(.15,.114);
const reels=new Map();         // camera id -> what is on its tape
export const tape=it=>{let r=reels.get(it.id);if(!r){const o={depthBuffer:true,type:T.HalfFloatType};r={live:new T.WebGLRenderTarget(W,H,o),atlas:null,n:0,time:0,marks:[],clips:[],clip:null,seen:{},t:0,ev:0,cool:{},m:null};r.live.texture.colorSpace=T.NoColorSpace;const m=look(true);m.uniforms.tL.value=r.live.texture;m.toneMapped=false;r.m=new T.Mesh(geo,m);r.m.position.set(-.155,.085,.0105);it.m.add(r.m);reels.set(it.id,r)}return r};
export function wipe(it){it.blood=0;const r=reels.get(it.id);if(r){r.n=r.time=0;r.marks=[];r.clips=[];r.clip=null;r.seen={};r.cool={}}}
export function forgetAll(){for(const r of reels.values()){r.live.dispose();r.atlas?.dispose()}reels.clear()}
const LENS=V(0,.07,-.36),_p=V(),_q=V(),_d=V(),_n=V(),_l=new T.Vector3();
const seconds=()=>60*(1+G.crew.tape*.5);         // how much tape there is
let turnN=0,live=0,hudT=0;export const shot={cam:null,rate:0,say:'',night:false};
const mineCams=()=>[...items.values()].filter(i=>i.type==='cam'&&i.own===net.id()&&(i.st===ST.LEFT||i.st===ST.RIGHT||i.d.rec));
function aim(it){eye.position.copy(LENS).applyQuaternion(it.q).add(it.p);eye.quaternion.copy(it.q);eye.updateMatrixWorld(true)}
function snap(it,r){const xr=renderer.xr.enabled,sh=renderer.shadowMap.autoUpdate,old=renderer.getRenderTarget(),tone=renderer.toneMapping;renderer.xr.enabled=false;renderer.shadowMap.autoUpdate=false;renderer.toneMapping=T.NoToneMapping;const nv=G.crew.lens&&P.night;
  if(nv){eye.layers.enable(L_NIGHT);U.nv.value=.55}else eye.layers.disable(L_NIGHT);it.m.visible=false;aim(it);renderer.setRenderTarget(r.live);renderer.clear();renderer.render(scene,eye);it.m.visible=true;U.nv.value=0;
  if(it.d.rec&&r.n<FRAMES&&r.time>=r.n*seconds()/FRAMES){if(!r.atlas){r.atlas=new T.WebGLRenderTarget(AW,AH,{depthBuffer:false});r.atlas.texture.colorSpace=T.NoColorSpace;renderer.setRenderTarget(r.atlas);renderer.clear()}
    const x=r.n%COLS*TW,y=Math.floor(r.n/COLS)*TH;keepM.uniforms.tL.value=r.live.texture;keepM.uniforms.uN.value=nv?1:0;keepM.uniforms.uB.value=it.blood||0;keepM.uniforms.uS.value=r.m.material.uniforms.uS.value;flat.material=keepM;r.atlas.viewport.set(x,y,TW,TH);r.atlas.scissor.set(x,y,TW,TH);r.atlas.scissorTest=true;const ac=renderer.autoClear;renderer.autoClear=false;renderer.setRenderTarget(r.atlas);renderer.render(flatS,ortho);renderer.autoClear=ac;r.marks[r.n]=shotRate(r);r.n++}
  renderer.setRenderTarget(old);renderer.xr.enabled=xr;renderer.shadowMap.autoUpdate=sh;renderer.toneMapping=tone}
const shotRate=r=>r.rate||0;

/* ---------- how good is the shot? ---------- */
export let subjects=()=>[],near_=()=>null;export const setSubjects=(f,g)=>{subjects=f;near_=g};
const bonus=(r,key,label,v,cool=1e9)=>{if((r.cool[key]||-1e9)>r.time-cool)return;r.cool[key]=r.time;const k=r.clip;k.views+=v;k.tags[label]=(k.tags[label]||0)+v;r.rate=(r.rate||0)+v;ui.pop('+'+v.toLocaleString('en-GB'),label)};
function judge(it,r,dt){aim(it);const night=G.crew.lens&&P.night,k=r.clip;let rate=0,say='';const wild=it.st!==ST.MOUNT&&it.own===net.id()&&!inVR()&&P.run?.55:1;
  for(const s of subjects()){if(s.hidden&&!night)continue;_p.copy(s.p);const d=_p.distanceTo(eye.position);if(d>34)continue;_n.copy(_p).project(eye);if(_n.z>1||Math.abs(_n.x)>1||Math.abs(_n.y)>1)continue;if(blocked(eye.position,_p)&&blocked(eye.position,_q.copy(_p).setY(_p.y+s.h*.35)))continue;
    // can the tape see it: its own lamp, a flashlight, a flare, or night vision
    _d.copy(_p).sub(eye.position).normalize();const lampOn=d<17,flare=flares.some(f=>f.intensity>2&&f.position.distanceTo(_p)<14)||pop.t>0,clear=night||lampOn||flare||world.name==='hub'?1:.35;
    const mid=1+1.2*(1-Math.min(1,Math.hypot(_n.x,_n.y))),close=cl(2.3-d/8,.35,2.2),worn=1/(1+(r.seen[s.id]||0)/11);r.seen[s.id]=(r.seen[s.id]||0)+dt;const v=s.base*mid*close*clear*worn*wild;rate+=v;k.tags[s.name]=(k.tags[s.name]||0)+v*dt;if(!say)say=s.name;
    if(s.chasing)bonus(r,'chase'+s.id+s.chasing,s.chasing===net.id()?'Running for your life':'Teammate chased',s.chasing===net.id()?400:700,14);if(s.dragging)bonus(r,'drag'+s.dragging,'Dragged into the dark',1500);if(s.freed)bonus(r,'free'+s.freed,'Saved by a flare',1300)}
  const foe=near_(it.p);if(foe){const d=foe.p.distanceTo(it.p);// somebody screaming close to a monster
    let v=A.level;for(const m of net.mates())if(m.p.distanceTo(it.p)<14)v=Math.max(v,loud(m.u));if(d<20&&v>.62)bonus(r,'panic','Panic audio',300,9);
    const mic=[...items.values()].find(b=>b.type==='boom'&&(b.st===ST.LEFT||b.st===ST.RIGHT||b.st===ST.LOOSE)&&_q.set(0,0,-2.1).applyQuaternion(b.q).add(b.p).distanceTo(foe.p)<3.4);if(mic){rate+=45;k.tags['Crisp audio']=(k.tags['Crisp audio']||0)+45*dt;say=say||'Crisp audio'}}
  k.views+=rate*dt;r.rate=rate;shot.rate=rate;shot.say=say}
export const total=r=>r?r.clips.reduce((a,c)=>a+c.views,0)+(r.clip?.views||0):0;
const endClip=r=>{if(r.clip){r.clip.to=r.n;if(r.clip.to-r.clip.from>2)r.clips.push(r.clip);r.clip=null}};

export function tick(dt){const L=mineCams();const first=L.find(i=>i.st===ST.LEFT||i.st===ST.RIGHT)||L[0];shot.cam=first||null;if(!first?.d.rec){shot.rate=0;shot.say=''}
  for(const it of items.values())if(it.type==='cam'){it.lens.visible=!!G.crew.lens;if(it.own!==net.id()&&reels.has(it.id)&&reels.get(it.id).clip)endClip(reels.get(it.id))}
  for(const it of L){const r=tape(it);if(it.d.rec){if(!r.clip)r.time=Math.max(r.time,it.d.tape*seconds());r.clip??={from:r.n,views:0,tags:{}};r.time+=dt;it.d.tape=Math.min(1,r.time/seconds());it.d.bat=Math.max(0,it.d.bat-dt/(170*(1+G.crew.tape*.35))*(P.night&&G.crew.lens?1.5:1)*(it.drain||1));if((r.ev+=dt)>.2){judge(it,r,r.ev);r.ev=0}if(it.d.bat<=0||it.d.tape>=1){record(it,false);ui.say(it.d.bat<=0?'Battery flat.':'Tape full. Get it to the van!',3)}}else endClip(r);const u=r.m.material.uniforms;u.uB.value=it.blood||0;u.uN.value=G.crew.lens&&P.night?1:0;u.uS.value+=((it.static||0)-u.uS.value)*Math.min(1,dt*5)}
  if((live-=dt)<0&&L.length){live=lite?1/12:1/20;const it=L[turnN++%L.length];snap(it,tape(it))}
  // the lamp on the camera you hold or left filming
  const on=first&&first.d.rec&&first.d.bat>0;camLight.intensity=on&&!(G.crew.lens&&P.night)?15:0;if(on){camLight.position.set(0,.18,-.25).applyQuaternion(first.q).add(first.p);camLight.target.position.set(0,0,-6).applyQuaternion(first.q).add(first.p)}
  if(first&&(hudT-=dt)<0){hudT=.25;drawHud(first)}}
function drawHud(it){const{g,c,t}=hud,r=tape(it);g.clearRect(0,0,256,192);g.font='700 20px "Barlow Condensed",sans-serif';g.textBaseline='middle';const s=Math.floor(r.time);g.fillStyle='#fff';if(it.d.rec){if(U.time.value%1<.6){g.fillStyle='#ff2d20';g.beginPath();g.arc(20,20,7,0,7);g.fill()}g.fillStyle='#fff';g.fillText('REC',34,21)}else{g.fillText('STANDBY',14,21)}
  g.textAlign='right';g.fillText(`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')} / ${Math.floor(seconds()/60)}:${String(Math.round(seconds()%60)).padStart(2,'0')}`,244,21);g.textAlign='left';
  g.strokeStyle='#fff';g.lineWidth=2;g.strokeRect(14,164,34,15);g.fillRect(48,168,3,7);g.fillStyle=it.d.bat<.2?'#ff2d20':'#fff';g.fillRect(17,167,28*it.d.bat,9);g.fillStyle='#fff';const v=Math.round(total(r));if(v){g.textAlign='right';g.fillText(v.toLocaleString('en-GB')+' views',244,172);g.textAlign='left'}
  if(it.d.rec&&shot.rate>10){g.strokeStyle='#ffd23c';const w=30;for(const[x,y,a,b]of[[88,62,1,1],[168,62,-1,1],[88,130,1,-1],[168,130,-1,-1]]){g.beginPath();g.moveTo(x+a*14,y);g.lineTo(x,y);g.lineTo(x,y+b*14);g.stroke()}g.fillStyle='#ffd23c';g.textAlign='center';g.fillText(shot.say,128,148);g.textAlign='left'}
  t.needsUpdate=true}

/* ---------- at the van: cut the best bits out ---------- */
export const has=it=>{const r=reels.get(it.id);return!!r&&total(r)>0};
export function develop(it){const r=reels.get(it.id);if(!r)return null;endClip(r);const c=document.createElement('canvas');c.width=TW;c.height=TH;const g=c.getContext('2d'),im=g.createImageData(TW,TH),px=new Uint8Array(TW*TH*4),pic=i=>{renderer.readRenderTargetPixels(r.atlas,i%COLS*TW,Math.floor(i/COLS)*TH,TW,TH,px);for(let y=0;y<TH;y++)im.data.set(px.subarray((TH-1-y)*TW*4,(TH-y)*TW*4),y*TW*4);g.putImageData(im,0,0);return c.toDataURL('image/jpeg',.6)};
  const all=Math.round(total(r)),clips=r.clips.sort((a,b)=>b.views-a.views).slice(0,4).map(k=>{const len=Math.min(14,k.to-k.from);let best=k.from,bv=-1;for(let s=k.from;s+len<=k.to;s++){let v=0;for(let i=s;i<s+len;i++)v+=r.marks[i]||0;if(v>bv){bv=v;best=s}}const tags=Object.entries(k.tags).sort((a,b)=>b[1]-a[1]).slice(0,3).map(([n,v])=>[n,Math.round(v)]);return{v:Math.round(k.views),tags,f:r.atlas?Array.from({length:len},(_,i)=>pic(best+i)):[]}});wipe(it);return{all,clips}}
