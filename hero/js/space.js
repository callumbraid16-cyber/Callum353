// Space: Solstice can fly straight up out of any city, look down on the Earth, and dive back in.
// The station, the satellites, the asteroids and the moon are modelled in Blender by tools/space.py.
import {GLTFLoader} from 'loader';
import {T,V,cl,lerp,rnd,ease,scene,camera,rig,inVR,lite,seeded,glowM,soft,time,UP} from './core.js';
import {HQ,MAP,hideCity} from './city.js';import * as fx from './fx.js';import {play} from './audio.js';import * as F from './foes.js';import * as pl from './player.js';import {P,HERO,buzz} from './player.js';
import {planetM,airM,share,fade,resetShare,NOISE} from './worlds.js';
const O=V(0,20000,0),ER=4500,EC=V(0,-5600,0),SUNW=V(.6,.58,.62).normalize(),MOON=V(-2300,1250,-4300),MR=560,STN=V(330,90,-880),TILT=new T.Euler(.32,-.62,.18),FAR=17000;
const a=V(),b=V(),c=V(),q=new T.Quaternion(),S={on:false,go:null,t:0,sky:0,job:null,wait:18};let X=null,root=null,sky=null,parts=null,load=null;
export const parts_=()=>parts;export const state=S,on=()=>S.on,busy=()=>S.on||!!S.go,init=x=>{X=x};

/* ---------- making it ---------- */
function starsM(){return new T.ShaderMaterial({uniforms:{k:{value:0},all:{value:0},sun:{value:SUNW}},side:T.BackSide,transparent:true,depthWrite:false,vertexShader:'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec3 p;uniform float k,all;uniform vec3 sun;${NOISE}float H(vec3 q){return fract(sin(dot(q,vec3(127.1,311.7,74.7)))*43758.5453);}
  vec3 st(vec3 d,float n,float w){vec3 q=d*n,c=floor(q);float r=H(c),e=length(fract(q)-.5-.3*(vec3(H(c+1.),H(c+2.),H(c+3.))-.5)),b=H(c+5.);return mix(vec3(1.,.72,.48),vec3(.62,.8,1.),H(c+4.))*step(w,r)*smoothstep(.22,.02,e)*(.1+2.4*b*b*b*b*b);}
  void main(){vec3 d=normalize(p),o=vec3(.0015,.002,.005);vec3 ax=normalize(vec3(.45,.6,-.66));float m=dot(d,ax),band=exp(-m*m*16.);o+=st(d,150.,.972)+st(d,95.,.985)*1.3+st(d,260.,.965-.03*band)*(.35+band*.8);
    float f=fb(d*3.1+2.),g=fb(d*9.+f*2.);o+=mix(vec3(.05,.045,.075),vec3(.12,.075,.055),f)*band*pow(g,2.2)*2.6;o*=1.-.75*band*smoothstep(.5,.68,fb(d*5.+9.));o+=vec3(.05,.018,.05)*pow(fb(d*2.+20.),4.)*1.6;
    float s=max(0.,dot(d,sun));o+=vec3(1.,.93,.82)*(smoothstep(.99988,.99994,s)*30.+pow(s,2600.)*2.2+pow(s,180.)*.22+pow(s,14.)*.02)*all;
    gl_FragColor=vec4(o,k*mix(smoothstep(-.12,.45,d.y),1.,all));
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    }`})}
sky=new T.Mesh(new T.SphereGeometry(3000,48,32),starsM());sky.frustumCulled=false;sky.renderOrder=-6;sky.visible=false;scene.add(sky);
const HULL=()=>{const m=new T.MeshStandardMaterial({vertexColors:true,roughness:.55,metalness:.25});return m};
function solarM(){const c=document.createElement('canvas');c.width=128;c.height=128;const g=c.getContext('2d');g.fillStyle='#0c1a44';g.fillRect(0,0,128,128);for(let i=0;i<8;i++)for(let j=0;j<8;j++){g.fillStyle=(i+j)%3?'#14296a':'#1a3380';g.fillRect(i*16+1,j*16+1,14,14);g.fillStyle='#8fa4d0';g.fillRect(i*16+7,j*16,1,16)}const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(1,2);t.anisotropy=8;return new T.MeshStandardMaterial({map:t,roughness:.22,metalness:.65})}
// bowls with raised rims, scattered at any size: x is the height, y how bright the ground is
const CRATER='vec2 crater(vec3 p){vec3 c=floor(p);vec2 o=vec2(0.);for(int i=0;i<8;i++){vec3 g=c+floor(mod(vec3(float(i),float(i/2),float(i/4)),2.))+step(.5,fract(p))-1.;float r=h3(g*1.31+7.);if(r<.35)continue;vec3 q=g+.5+.42*(vec3(h3(g+3.),h3(g+11.),h3(g+19.))-.5);float R=.16+.3*fract(r*7.3),x=length(p-q)/R;if(x>1.7)continue;float b=x<1.?(x*x-1.)*.42+.14:.14*(1.7-x)/.7*(1.7-x)/.7;o.x+=b*R;o.y+=(x<1.?-.35+.5*x*x:.25*(1.7-x))*(.4+r);}return o;}';
function rockM(moon){const m=new T.MeshStandardMaterial({vertexColors:true,roughness:.97,color:moon?0xd8d4cc:0x9a8878});m.onBeforeCompile=s=>{const n=moon?9:2.6;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vR;').replace('#include <begin_vertex>','#include <begin_vertex>\nvR=position;');
    // small bumps and grit the model is too coarse to have
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vR;'+NOISE+CRATER).replace('#include <color_fragment>',`#include <color_fragment>\nfloat gA=fb(vR*${(n*3).toFixed(1)}),gB=fb(vR*${(n*11).toFixed(1)}+5.);diffuseColor.rgb*=.55+.5*gA+.45*gB;${moon?'vec2 c1=crater(vR*5.),c2=crater(vR*13.+3.),c3=crater(vR*37.+7.),c4='+(lite?'vec2(0.)':'crater(vR*110.+1.)')+';float cH=c1.x*.2+c2.x*.077+c3.x*.027+c4.x*.009;diffuseColor.rgb*=1.+.35*c1.y+.3*c2.y+.22*c3.y+.15*c4.y;diffuseColor.rgb*=mix(.58,1.08,smoothstep(.38,.6,fb(vR*1.7+4.)));':''}`)
      .replace('#include <normal_fragment_maps>',`{float h=${moon?'(gA*.6+gB*.35)*.012+cH':'(gA*.6+gB*.35)*.12'};vec3 px=dFdx(-vViewPosition),py=dFdy(-vViewPosition);float sc=length(px)+length(py);float hx=dFdx(h),hy=dFdy(h);vec3 r1=cross(py,normal),r2=cross(normal,px);float de=dot(px,r1);vec3 gr=sign(de)*(hx*r1+hy*r2);normal=normalize(abs(de)*normal-gr*${moon?'560.':'9.'}*${moon?'clamp(1.15-sc*.03,0.,1.)':'clamp(1.2-sc*.12,0.,1.)'});}`)};return m}
function build(){if(load)return load;root=new T.Group();root.position.copy(O);root.visible=false;scene.add(root);
  const e=new T.Mesh(new T.SphereGeometry(1,lite?160:256,lite?100:160),planetM(true,'orbit'));e.scale.setScalar(ER);e.position.copy(EC);{const f=.875*6.2832,h=.4*Math.PI;e.quaternion.setFromUnitVectors(a.set(-Math.cos(f)*Math.sin(h),Math.cos(h),Math.sin(f)*Math.sin(h)),b.set(.12,.9,-.42).normalize())};e.renderOrder=-4;e.frustumCulled=false;const r=new T.Mesh(new T.SphereGeometry(1,128,80),airM(V(.3,.6,1.2)));r.scale.setScalar(ER*1.028);r.position.copy(EC);r.renderOrder=-5;r.frustumCulled=false;e.material.uniforms.hit.value.set(0,-1,0);root.add(e,r);
  const home=new T.Group(),ring=new T.Mesh(new T.TorusGeometry(46,1.1,8,72).rotateX(Math.PI/2),glowM(0xffd27a,1.6)),beam=new T.Mesh(new T.CylinderGeometry(5,16,820,20,1,true),new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,side:T.DoubleSide,vertexShader:'varying vec2 u;varying vec3 n,e;void main(){u=uv;vec4 v=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;e=-v.xyz;gl_Position=projectionMatrix*v;}',fragmentShader:'varying vec2 u;varying vec3 n,e;void main(){gl_FragColor=vec4(vec3(1.,.72,.34)*pow(abs(dot(normalize(n),normalize(e))),2.)*pow(1.-u.y,1.6)*.55,1.);}'}));ring.position.y=-560;beam.position.y=-690;home.add(ring,beam);root.add(home);
  parts={earth:e,home,ring,sats:[],rocks:[],met:[]};
  return load=new GLTFLoader().loadAsync('./maps/space.glb').then(g=>{const M={hull:HULL(),dark:new T.MeshStandardMaterial({vertexColors:true,roughness:.6,metalness:.5}),gold:new T.MeshStandardMaterial({vertexColors:true,color:0xffc070,roughness:.3,metalness:.9,flatShading:true}),solar:solarM(),lit:new T.MeshBasicMaterial({color:new T.Color(2.6,1.9,1.1),vertexColors:true}),red:glowM(0xff3020,2)},get=n=>{let o=null;g.scene.traverse(x=>{if(x.name===n)o=x});return o};parts.M=M;
    const dress=o=>{o.traverse(x=>{if(x.isMesh)x.material=M[x.material.name]||M.hull});return o},st=new T.Group(),wheel=dress(get('wheel')),core=dress(get('core'));st.add(wheel,core);st.position.copy(STN);st.rotation.copy(TILT);root.add(st);parts.st=st;parts.wheel=wheel;
    const geo=n=>{let x=null;get(n).traverse(o=>{if(o.isMesh)x=o.geometry});return x},moon=new T.Mesh(geo('moon'),rockM(true));moon.scale.setScalar(MR);moon.position.copy(MOON);moon.rotation.set(.3,1.1,0);root.add(moon);parts.moon=moon;
    const sat=get('sat');dress(sat);for(const p of[[-190,60,-330],[620,-120,-420],[-520,210,-1150],[120,330,-1500]]){const s=sat.clone();s.position.set(...p);s.rotation.set(rnd(-.5,.5),rnd(6),rnd(-.4,.4));root.add(s);parts.sats.push(s)}
    // the asteroids drift in a long stream from near the station out to the moon
    const R=seeded(21),n=lite?130:240,rm=rockM(false),L=[0,1,2].map(()=>[]);for(let i=0;i<n;i++){const u=R(),t=.12+u*.8,w=(R()+R()-1);a.lerpVectors(STN,MOON,t);a.x+=w*620+260*Math.sin(t*9);a.y+=(R()+R()-1)*330;a.z+=(R()+R()-1)*420;const r=3+R()*R()*R()*46;if(a.distanceTo(STN)<230+r||a.distanceTo(MOON)<MR+120+r)continue;L[i%3].push({p:a.clone(),r,rot:new T.Euler(R()*6,R()*6,R()*6),w:(R()-.5)*.22/(1+r*.06)})}
    parts.inst=L.map((l,k)=>{const m=new T.InstancedMesh(geo('rock'+k),rm,l.length);m.frustumCulled=false;l.forEach((r,i)=>{r.m=m;r.i=i;parts.rocks.push(rockT(r));setRock(r)});root.add(m);return m});
    parts.mk=()=>new T.Mesh(geo('rock1'),new T.MeshStandardMaterial({color:0x7a5a48,roughness:.9,vertexColors:true,emissive:0xff4a18,emissiveIntensity:.35}))}).catch(e=>{load=null;console.warn(e)})}
const o3=new T.Object3D();function setRock(r){o3.position.copy(r.p);o3.rotation.copy(r.rot);o3.scale.setScalar(r.gone?1e-4:r.r);o3.updateMatrix();r.m.setMatrixAt(r.i,o3.matrix);r.m.instanceMatrix.needsUpdate=true}
function rockT(r){r.o=r.p.clone();r.hp=r.hp0=2+r.r*.42;r.boss=true;r.mass=1e9;r.local=r.p;r.p=r.o.clone().add(O);const set=()=>{const w=r.p;r.p=r.local;setRock(r);r.p=w};r.set=set;r.hit=d=>{if(r.gone)return;r.hp-=d;if(r.hp<=0){r.gone=true;set();shatter(r.p,r.r);X.add(20+Math.round(r.r)*2,'')}};return r}
function shatter(p,r){play('boom',p,1.2);fx.flash(p,0xffb27a,r*2.4,.25);fx.sparks(p,lite?16:34,[1,.6,.3],r*1.6,.5);fx.smoke(p,lite?8:16,r*.9,2.6,[.42,.36,.31,.55],r*.35);P.shake=Math.max(P.shake,.3);buzz(0,.6,90);buzz(1,.6,90)}

/* ---------- light and air ---------- */
let old=null;const sunL=()=>scene.children.find(o=>o.isDirectionalLight);
function dusk(k){const s=sunL();old??={bg:scene.backgroundIntensity,env:scene.environmentIntensity,den:scene.fog.density};scene.backgroundIntensity=old.bg*(1-.86*k);sky.visible=k>.02;sky.material.uniforms.k.value=k*.95;sky.material.uniforms.all.value=0;sky.position.copy(P.head)}
function clearDusk(){if(!old||S.on)return;scene.backgroundIntensity=old.bg;scene.environmentIntensity=old.env;scene.fog.density=old.den;old=null;sky.visible=false;S.sky=0}
function enter(){const s=sunL();old??={bg:scene.backgroundIntensity,env:scene.environmentIntensity,den:scene.fog.density};Object.assign(old,{sun:s.color.clone(),pow:s.intensity,pos:s.position.clone(),near:camera.near,far:camera.far,sh:s.castShadow});S.on=true;S.t=0;S.wait=S.seen?35:40;S.seen=true;hideCity(true);root.visible=true;
  s.color.set(0xfff3e2);s.intensity=4.6;s.position.copy(SUNW).multiplyScalar(1000);scene.environmentIntensity=.34;scene.fog.density=0;camera.near=.14;camera.far=FAR;camera.updateProjectionMatrix();share.hz.value=0;share.day.value=1;share.heat.value=0;share.lamp.value.copy(SUNW);const u=sky.material.uniforms;u.k.value=1;u.all.value=1;sky.visible=true;sky.scale.setScalar(5);
  F.clear();for(const h of P.hands)pl.drop(h);for(const r of parts.rocks)if(r.gone){r.gone=false;r.hp=r.hp0;r.set()}F.extra.push(...parts.rocks);
  P.space={k:3.1,max:330,reach:720,bound};X.G.step='space';pl.place(a.copy(O).add(V(0,-40,60)),.32);P.fly=true;P.ground=false;P.vel.set(0,34,0);if(!inVR())P.pitch=.02;X.say('You are in space. Fly anywhere you like',5);X.shout('ORBIT');play('win')}
export function leave(quiet){if(S.go)S.go=null;if(!S.on){clearDusk();fade(0);return}const s=sunL();s.color.copy(old.sun);s.intensity=old.pow;s.position.copy(old.pos);camera.near=old.near;camera.far=old.far;camera.updateProjectionMatrix();resetShare();S.on=false;endJob();hideCity(false);root.visible=false;sky.scale.setScalar(1);F.extra.length=0;P.space=null;P.shake=0;clearDusk();fade(0);if(X.G.step==='space')X.G.step='rest';
  if(!quiet){pl.place(V(HQ.y*.2,MAP.top*.82,HQ.y*.9),.2);P.fly=true;P.ground=false;P.vel.set(0,-46,-20);P.shake=.8;fx.ring(P.head,0xffb070,40,.8);play('boom',null,.8);X.rest(10);X.say('Back in the sky over '+MAP.name,3)}}
// you can fly anywhere out here, but not through things
const sph=(p,r)=>{a.copy(P.head).sub(p);const l=a.length();if(l>=r)return false;a.divideScalar(l||1);b.copy(p).addScaledVector(a,r).sub(P.head);rig.position.add(b);P.head.add(b);const s=P.vel.dot(a);if(s<0){if(s<-60){play('land',null,.9);P.shake=.4;buzz(0,.7,80);buzz(1,.7,80)}P.vel.addScaledVector(a,-s)}return true};
function bound(){c.copy(O).add(MOON);sph(c,MR*1.012+2);for(const r of parts.rocks)if(!r.gone&&Math.abs(r.p.x-P.head.x)<r.r+3&&Math.abs(r.p.y-P.head.y)<r.r+3)sph(r.p,r.r*1.02+1.2);
  if(parts.st){// the station: a wheel (you can fly between the spokes) and the middle part
    const st=parts.st,w=a.copy(P.head);st.updateMatrixWorld();const l=st.worldToLocal(w).clone(),h=Math.hypot(l.x,l.y)||1;let n=null,z=0;
    const rim=c.set(l.x/h*105,l.y/h*105,0),d=l.distanceTo(rim);if(d<11.5){n=l.clone().sub(rim).normalize();z=11.5-d}
    else if(l.z>-122&&l.z<84){const r=l.z>46?(l.z<72?19:10):l.z>-46?15:l.z>-84&&l.z<-56?16.5:8;if(h<r+1.2){n=V(l.x/h,l.y/h,0);z=r+1.2-h}}
    if(n){n.transformDirection(st.matrixWorld);rig.position.addScaledVector(n,z);P.head.addScaledVector(n,z);const s=P.vel.dot(n);if(s<0)P.vel.addScaledVector(n,-s)}}
  a.copy(P.head).sub(O);const l=a.length();if(l>7600){b.copy(a).multiplyScalar(7600/l-1);rig.position.add(b);P.head.add(b);if(P.vel.dot(a)>0)P.vel.multiplyScalar(.9)}P.fly=true;P.ground=false}

/* ---------- the meteor storm ---------- */
function storm(){S.job={n:0,left:10,hp:4,next:1,L:[]};S.wait=1e9;X.shout('METEOR STORM');X.say('Smash the meteors before they hit the station',4);play('alarm')}
function endJob(){if(!S.job)return;for(const m of S.job.L)root.remove(m.m);const i=F.extra.findIndex(t=>t.met);if(i>=0){const k=F.extra.filter(t=>!t.met);F.extra.length=0;F.extra.push(...k)}S.job=null}
function stormTick(dt){const J=S.job;J.next-=dt;if(J.n<10&&J.next<=0&&parts.mk){J.next=lerp(6.5,3.4,J.n/10);J.n++;const m=parts.mk(),r=rnd(7,13);m.scale.setScalar(r);b.copy(MOON).sub(STN).normalize();c.set(rnd(-1,1),rnd(-.6,.6),rnd(-1,1));b.addScaledVector(c,.42).normalize();const t={met:true,boss:true,m,r,hp:2.6+r*.18,mass:1e9,p:V(),l:STN.clone().addScaledVector(b,1150),v:b.clone().multiplyScalar(-rnd(52,68))};m.position.copy(t.l);t.p.copy(t.l).add(O);t.hit=d=>{if(t.gone)return;t.hp-=d;if(t.hp<=0){t.gone=true;shatter(t.p,t.r*1.5);root.remove(m);J.left--;P.nova=Math.min(100,P.nova+20);X.add(150,'')}};root.add(m);J.L.push(t);F.extra.push(t)}
  let near=null,nd=1e9;for(const t of J.L){if(t.gone)continue;t.l.addScaledVector(t.v,dt);t.m.position.copy(t.l);t.p.copy(t.l).add(O);t.m.rotation.x+=dt*1.3;t.m.rotation.y+=dt*.7;if(Math.random()<dt*40)fx.trail(a.copy(t.p).addScaledVector(c.copy(t.v).normalize(),-t.r*.8),[1,.45,.16],t.r*.9,.9);const d=t.l.distanceTo(STN);if(d<112){t.gone=true;J.left--;J.hp--;root.remove(t.m);shatter(t.p,t.r*2);play('hurt');X.say(J.hp>0?`The station was hit! It can take ${J.hp} more`:'',2.5)}else if(d<nd){nd=d;near=t}}
  if(J.hp<=0){endJob();S.wait=30;X.shout('STATION HIT');X.say('The crew got out safely. Another storm will come',5);play('lose');return null}
  if(J.left<=0&&J.n>=10){const k=J.hp;endJob();S.wait=50;X.shout('STATION SAVED');X.add(800+k*200,'');play('win');return null}
  return{say:`Smash the meteors. ${J.left} left. Station ${'●'.repeat(J.hp)}${'○'.repeat(4-J.hp)}`,at:near?near.p:null}}

/* ---------- every moment ---------- */
// in the city: the sky darkens as you climb, and at the very top you break through
export function climb(dt,ok){if(S.go){const g=S.go;g.t+=dt;P.vel.y=Math.max(P.vel.y,60);P.shake=Math.max(P.shake,.45);fade(cl(g.t/.9,0,1),0xe9f3ff);if(g.t>1&&parts){S.go=null;enter();S.white=1}return}
  if(S.white>0){S.white-=dt*.9;fade(Math.max(0,S.white),0xe9f3ff)}if(S.on||P.frozen)return;if(!pl.sol()||X.busy()){if(S.sky>0)clearDusk();S.top=0;return}
  const k=cl((P.feet.y/MAP.top-.6)/.4,0,1);if(k>.4)build();if(k>0||S.sky>0){S.sky=k;if(k>0)dusk(k*k*(3-2*k));else clearDusk()}
  if(P.fly&&P.feet.y>MAP.top-4&&P.up>.6){S.top=(S.top||0)+dt;if(S.top>.35){S.top=0;if(ok)launch();else if(!S.told||time.value-S.told>5){S.told=time.value;X.say('Finish what you are doing, then keep flying up into space',3)}}}else S.top=0}
export function launch(){if(S.on||S.go)return;build();S.go={t:0};play('leap',null,1.2);play('nova',null,.6);X.say('Hold on...',2)}
export async function direct(){await build();if(!S.on){S.go=null;enter();S.white=1}}
export function tick(dt){S.t+=dt;sky.position.copy(P.head);share.t.value=time.value;if(!parts)return null;if(parts.wheel)parts.wheel.rotation.z+=dt*.05;parts.sats.forEach((s,i)=>s.rotation.y+=dt*.05*(i%2?1:-1));parts.ring.scale.setScalar(1+.04*Math.sin(time.value*2));parts.earth.rotation.y+=dt*.0008;if(parts.M)parts.M.red.color.setScalar(Math.sin(time.value*3)>.55?1:.12).multiply(RED);
  // slow tumbling, for the rocks near enough to notice
  if(parts.rocks.length){S.i=((S.i||0)+1)%3;for(let i=S.i;i<parts.rocks.length;i+=3){const r=parts.rocks[i];if(r.gone||a.copy(r.p).sub(P.head).lengthSq()>9e5)continue;r.rot.x+=r.w*dt*3;r.rot.y+=r.w*dt*2;r.set()}}
  // down into the air: it glows, then you are through
  a.copy(O).add(EC);const h=a.distanceTo(P.head)-ER,k=cl(1-(h-90)/420,0,1);if(k>0){P.shake=Math.max(P.shake,k*.5);if(Math.random()<dt*60*k)for(const g of P.hands)fx.trail(g.p,[1,.5,.2],.9,.35);fade(cl((k-.45)/.5,0,1),0xffd9a8);if(h<100){play('drop');leave();S.white=1;return null}}else if(!(S.white>0))fade(0);
  if(S.job)return stormTick(dt);
  if((S.wait-=dt)<0&&parts.st)storm();
  c.copy(O).setY(O.y-560);return{say:P.head.distanceTo(c)<500?'Dive through the gold ring to go home':'Explore space. Dive at the Earth to go home',at:c.clone()}}
const RED=new T.Color(3,.5,.35);
export const crew=()=>S.job?S.job.hp:0;
