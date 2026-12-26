// Worldfall: Solstice calls down another Earth. Break the five anchors that drag it closer, fill up with their light,
// then give everything you have to push it back. The ending plays by itself, as a cutscene.
import {T,V,cl,lerp,rnd,ease,scene,camera,rig,renderer,inVR,lite,seeded,part,block,cyl,ball,hoop,melt,soft,glowM,mergeGeometries,time,UP} from './core.js';
import {HQ,PITCH,MAP,floorAt} from './city.js';import * as fx from './fx.js';import {play} from './audio.js';import * as F from './foes.js';import * as pl from './player.js';import {P,HERO,buzz} from './player.js';
const RAD=1500,TIME=100,W={step:'',t:0,power:0,cores:[],k:0},a=V(),b=V(),c=V(),H={n:V(),p:V()};let X=null;
export const init=x=>{X=x},on=()=>!!W.step,cutting=()=>W.step==='cut',state=W;

/* ---------- the other Earth, painted once with noise: land, sea and cloud, and in the alpha the cracks that open as it comes ---------- */
let world=null;
function noise3(seed){const R=seeded(seed),p=new Uint8Array(512),v=new Float32Array(256);for(let i=0;i<256;i++){p[i]=i;v[i]=R()}for(let i=255;i;i--){const j=Math.floor(R()*(i+1));[p[i],p[j]]=[p[j],p[i]]}for(let i=0;i<256;i++)p[i+256]=p[i];const f=t=>t*t*(3-2*t);
  return(x,y,z)=>{const X=Math.floor(x),Y=Math.floor(y),Z=Math.floor(z),u=f(x-X),w=f(y-Y),q=f(z-Z),A=p[X&255],B=p[X+1&255],g=(o,j,k)=>v[p[p[o+(Y+j&255)&255]+(Z+k&255)&255]];
    return lerp(lerp(lerp(g(A,0,0),g(B,0,0),u),lerp(g(A,1,0),g(B,1,0),u),w),lerp(lerp(g(A,0,1),g(B,0,1),u),lerp(g(A,1,1),g(B,1,1),u),w),q)}}
function paintWorld(){const w=lite?512:1024,h=w/2,D=new Uint8Array(w*h*4),N=noise3(41),fbm=(x,y,z,n)=>{let s=0,m=.5,t=0;for(let i=0;i<n;i++){s+=N(x,y,z)*m;t+=m;m*=.5;x=x*2.03+7;y=y*2.03+3;z=z*2.03+5}return s/t};
  for(let j=0;j<h;j++){const th=(j+.5)/h*Math.PI,y=-Math.cos(th),r=Math.sin(th);for(let i=0;i<w;i++){const ph=i/w*2*Math.PI,x=-Math.cos(ph)*r,z=Math.sin(ph)*r,o=(j*w+i)*4,e=fbm(x*1.7+9,y*1.7+9,z*1.7+9,6)+(y<-.9?(-.9-y)*1.6:0),cloud=cl((fbm(x*3.2+30,y*5+30,z*3.2+30,5)-.53)*6,0,1),dry=N(x*4+60,y*4+60,z*4+60);
      let C=e<.5?[12+e*30,38+e*70,62+e*110]:e<.515?[176,156,116]:[lerp(66,150,dry),lerp(92,112,dry),lerp(56,72,dry)];if(e>.62)C=C.map(v=>lerp(v,118,.6));if(y>.8){const q=cl((y-.84+(dry-.5)*.12)*18,0,1);C=C.map((v,k)=>lerp(v,[226,232,238][k],q))}
      for(let k=0;k<3;k++)D[o+k]=lerp(C[k],236,cloud*.8);const q=1-Math.abs(fbm(x*2.6+80,y*2.6+80,z*2.6+80,4)*2-1);D[o+3]=255*cl((q-.9)*10,0,1)}}
  const t=new T.DataTexture(D,w,h,T.RGBAFormat);t.colorSpace=T.SRGBColorSpace;t.wrapS=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;return t}
function makeWorld(){const g=new T.Group(),m=new T.ShaderMaterial({uniforms:{map:{value:paintWorld()},crack:{value:0},a:{value:0},heat:{value:0},hit:{value:V(0,-1,0)},hw:{value:60},day:{value:1},rc:{value:V(1,.3,.16)},t:{value:0}},transparent:true,
    vertexShader:'varying vec2 u;varying vec3 n,w;void main(){u=uv;n=normalize(mat3(modelMatrix)*normal);vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
    fragmentShader:`uniform sampler2D map;uniform float crack,a,heat,t,hw,day;uniform vec3 hit,rc;varying vec2 u;varying vec3 n,w;void main(){vec4 m=texture2D(map,u);vec3 v=normalize(cameraPosition-w),N=normalize(n);float f=1.-max(0.,dot(N,v)),s=.3+.7*max(0.,dot(N,normalize(vec3(.5,.25,.75))));
      vec3 c=m.rgb*s*vec3(1.05,.82,.76)*day;if(day<1.){float L=max(0.,1.-distance(N,hit)*.62);c+=m.rgb*vec3(2.2,1.25,.7)*L*L*min(1.,heat);}float q=m.a*crack*(.75+.25*sin(t*3.+w.x*.02));c+=vec3(1.7,.36,.07)*q;c+=rc*pow(f,3.)*.9;float d=distance(N,hit);c+=vec3(1.7,.75,.25)*heat*exp(-d*d*hw);gl_FragColor=vec4(c,a);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`});
  const s=new T.Mesh(new T.SphereGeometry(RAD,lite?64:112,lite?40:72),m);s.frustumCulled=false;s.renderOrder=-3;g.add(s);
  // its city, hanging upside down over ours
  const cv=document.createElement('canvas');cv.width=64;cv.height=128;const x=cv.getContext('2d'),R=seeded(8);x.fillStyle='#231a22';x.fillRect(0,0,64,128);for(let i=0;i<8;i++)for(let j=0;j<20;j++){x.fillStyle=R()<.42?['#ffcf8a','#ffb066','#ffe6bd'][Math.floor(R()*3)]:'#3a2d36';x.fillRect(i*8+2,j*6.4+1.5,4.6,3.4)}const ct=new T.CanvasTexture(cv);ct.colorSpace=T.SRGBColorSpace;ct.anisotropy=4;
  const n=lite?260:460,box=new T.BoxGeometry(1,1,1);box.translate(0,.5,0);const cm=new T.MeshBasicMaterial({map:ct,fog:false}),I=new T.InstancedMesh(box,cm,n),o=new T.Object3D(),col=new T.Color();for(let i=0;i<n;){const u=Math.round(rnd(-11,11)),w=Math.round(rnd(-11,11)),l=Math.hypot(u,w)/11;if(l>1)continue;a.set(u*46+rnd(-6,6),-RAD,w*46+rnd(-6,6)).normalize();o.position.copy(a).multiplyScalar(RAD-6);o.quaternion.setFromUnitVectors(UP,a);o.scale.set(rnd(18,34),rnd(24,70)+(1-l)*rnd(20,130),rnd(18,34));o.updateMatrix();I.setMatrixAt(i,o.matrix);I.setColorAt(i,col.setHSL(.04+rnd(.05),.25,rnd(.45,.95)));i++}
  I.frustumCulled=false;g.add(I);g.visible=false;scene.add(g);return{g,m,I}}
// a red sky in front of the usual one
const dome=new T.Mesh(new T.SphereGeometry(3600,32,20),new T.ShaderMaterial({uniforms:{k:{value:0},s:{value:0}},side:T.BackSide,transparent:true,depthWrite:false,vertexShader:'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 p;uniform float k,s;float H(vec3 q){return fract(sin(dot(q,vec3(127.1,311.7,74.7)))*43758.5453);}void main(){if(s>.5){vec3 q=normalize(p)*90.,c=floor(q);float r=H(c),d=length(fract(q)-.5-.3*(vec3(H(c+1.),H(c+2.),H(c+3.))-.5));gl_FragColor=vec4(vec3(.004,.006,.014)+mix(vec3(1.,.8,.6),vec3(.7,.85,1.),H(c+4.))*step(.965,r)*smoothstep(.22,.03,d)*(.3+.9*H(c+5.)),1.);return;}float h=max(0.,p.y);gl_FragColor=vec4(mix(vec3(.55,.1,.05),vec3(.1,.015,.05),smoothstep(0.,.55,h)),k*(1.-.35*h));}'}));dome.renderOrder=-5;dome.frustumCulled=false;dome.visible=false;scene.add(dome);
// fades and the white flash, for the screen and for both eyes
const veil=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{k:{value:0},c:{value:new T.Color(0)}},vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'uniform float k;uniform vec3 c;void main(){gl_FragColor=vec4(c,k);}',transparent:true,depthTest:false,depthWrite:false}));veil.frustumCulled=false;veil.renderOrder=98;veil.visible=false;scene.add(veil);
const fade=(k,c=0)=>{veil.visible=k>.004;veil.material.uniforms.k.value=cl(k,0,1);veil.material.uniforms.c.value.set(c)};

// Light as weather: a storm of white gold to float inside, and the same light wrapped round whoever makes it
const NOISE='float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}float fb(vec3 p){float s=0.,m=.5;for(int i=0;i<'+(lite?3:4)+';i++){s+=n3(p)*m;m*=.5;p=p*2.03+7.;}return s;}';
const glowing=(geo,frag,o={})=>{const m=new T.Mesh(geo,new T.ShaderMaterial({uniforms:{k:{value:0},t:{value:0}},vertexShader:'varying vec3 p,n,e;varying vec2 u;void main(){u=uv;p=position;vec4 v=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;e=-v.xyz;gl_Position=projectionMatrix*v;}',fragmentShader:'varying vec3 p,n,e;varying vec2 u;uniform float k,t;'+NOISE+'void main(){'+frag+'}',transparent:true,depthWrite:false,...o}));m.frustumCulled=false;m.visible=false;scene.add(m);return m};
const show=(m,k,t)=>{m.visible=k>.004;m.material.uniforms.k.value=k;m.material.uniforms.t.value=t};
let storm=null,aura,flare,shock,ours;
function makeLight(){if(storm)return;
  storm=glowing(new T.SphereGeometry(40,40,28),`vec3 d=normalize(p)*2.1;float a=fb(d+vec3(0.,-t*.32,t*.1)),b=fb(d*1.7+a*2.4+vec3(t*.14,-t*.5,0.)),v=1.-abs(fb(d*2.6+b*1.6-vec3(0.,t*.6,0.))*2.1-1.);float up=normalize(p).y*.5+.5;
    vec3 c=mix(vec3(.62,.16,.04),vec3(1.,.62,.24),smoothstep(.25,.62,b));c=mix(c,vec3(1.,.93,.78),smoothstep(.42,.8,b+.25*up));c=mix(c,vec3(.7,.86,1.),smoothstep(.5,.72,a)*.55);c+=vec3(1.,.85,.6)*pow(max(v,0.),9.)*.9;gl_FragColor=vec4(c,k);
    #include <colorspace_fragment>`,{side:T.BackSide});storm.renderOrder=-2;
  aura=glowing(new T.SphereGeometry(1,40,28),`float f=abs(dot(normalize(n),normalize(e))),q=fb(p*2.6+vec3(0.,-t*1.5,t*.3)),w=smoothstep(.38,.78,q)*smoothstep(0.,.55,f);gl_FragColor=vec4(mix(vec3(1.,.5,.16),vec3(1.,.92,.74),w)*w*k,1.);`,{blending:T.AdditiveBlending,side:T.DoubleSide});aura.renderOrder=5;
  flare=glowing(new T.PlaneGeometry(1,1),`vec2 q=u*2.-1.;float r=length(q),g=exp(-r*r*26.)*1.8+exp(-r*5.)*.7,s=atan(q.y,q.x),y=pow(n3(vec3(cos(s)*5.,sin(s)*5.,t*.5)),3.)*exp(-r*3.2)*1.6;gl_FragColor=vec4((vec3(1.,.72,.42)*(g+y)+vec3(.35,.5,1.)*exp(-r*3.4)*.22)*k*smoothstep(1.,.6,r),1.);`,{blending:T.AdditiveBlending,depthTest:false});flare.renderOrder=6;
  shock=glowing(new T.PlaneGeometry(2,2),`float r=length(p.xy),w=fb(vec3(p.xy*5.,t*.6)),i=smoothstep(.45,.97,r)*smoothstep(1.,.97,r);gl_FragColor=vec4(mix(vec3(1.,.4,.12),vec3(1.,.9,.7),smoothstep(.8,.98,r))*i*(.35+w)*k,1.);`,{blending:T.AdditiveBlending,side:T.DoubleSide});shock.renderOrder=4;
  const om=world.m.clone();om.uniforms.map.value=world.m.uniforms.map.value;om.uniforms.rc.value=V(.3,.62,1.25);om.uniforms.a.value=1;om.uniforms.crack.value=0;ours=new T.Mesh(world.g.children[0].geometry,om);ours.frustumCulled=false;ours.visible=false;ours.renderOrder=-3;scene.add(ours)}
const dark=()=>{for(const m of[storm,aura,flare,shock,ours])if(m)m.visible=false;dome.material.uniforms.s.value=0;if(world){const u=world.m.uniforms;u.hit.value.set(0,-1,0);u.hw.value=60;u.day.value=1}};
// far above everything: the two Earths, almost touching, and the light between them
const SKY=V(0,40000,0),AX=V(.34,.94,0).normalize(),mid=V();
function space(u,t){const w0=world.m.uniforms,k=S(u,.3,1),gap=2*RAD+130+k*2300,g=world.g;mid.copy(SKY);ours.visible=g.visible=true;world.I.visible=false;ours.position.copy(mid).addScaledVector(AX,-RAD-65-k*250);g.position.copy(ours.position).addScaledVector(AX,gap);ours.rotation.set(1.75,.4,.9+t*.012);w0.day.value=ours.material.uniforms.day.value=.16;g.rotation.y=t*.02;const w=world.m.uniforms,o=ours.material.uniforms;w.a.value=1;w.crack.value=.95-.6*k;w.hit.value.copy(AX).negate();o.hit.value.copy(AX);w.hw.value=o.hw.value=14+k*20;w.heat.value=o.heat.value=1-.45*k;w.t.value=o.t.value=t;
  dome.visible=true;dome.position.copy(P.head);dome.material.uniforms.s.value=1;show(flare,.75+.35*Math.sin(Math.min(1,u*3.3)*Math.PI)*1-.3*k,t);flare.position.copy(mid);flare.quaternion.copy(camera.getWorldQuaternion(new T.Quaternion()));flare.scale.setScalar(5200);const q=cl((u-.28)/.72,0,1);show(shock,q>0?(1-q)*1.3:0,t);shock.position.copy(mid);shock.quaternion.setFromUnitVectors(a.set(0,0,1),AX);shock.scale.setScalar(300+2500*(1-(1-q)*(1-q)))}

/* ---------- the sky turns, and turns back ---------- */
let old=null;const RED=new T.Color(0x4a130e),SUNR=new T.Color(0xff6a3a),light=()=>scene.children.find(o=>o.isDirectionalLight);
function mood(k){const s=light();old??={bg:scene.backgroundIntensity,env:scene.environmentIntensity,fog:scene.fog.color.clone(),den:scene.fog.density,sun:s.color.clone(),pow:s.intensity};
  scene.backgroundIntensity=old.bg*(1-.65*k);scene.environmentIntensity=old.env*(1-.45*k);scene.fog.color.copy(old.fog).lerp(RED,k);s.color.copy(old.sun).lerp(SUNR,k);s.intensity=old.pow*(1-.4*k);dome.visible=k>.01;dome.material.uniforms.k.value=.8*k;dome.position.copy(P.head)}
function calm(){if(!old)return;const s=light();scene.backgroundIntensity=old.bg;scene.environmentIntensity=old.env;scene.fog.color.copy(old.fog);s.color.copy(old.sun);s.intensity=old.pow;old=null;dome.visible=false}
const put=(x,bottom,z,al=1)=>{const g=world.g;g.visible=al>.01;g.position.set(x,bottom+RAD,z);world.m.uniforms.a.value=al;world.I.visible=al>.95&&bottom<2600;W.bottom=bottom};

/* ---------- the anchors ---------- */
const coreM=glowM(0xff4a2a,1.8),shardM=new T.MeshStandardMaterial({color:0x2a1216,roughness:.3,metalness:.5,flatShading:true});
function anchor(i){const w=i/5*Math.PI*2+.5,r=PITCH*(1.5+(i%2)),g=new T.Group();a.set(Math.sin(w)*r,HQ.y+500,Math.cos(w)*r);const y=Math.max(floorAt(a,H),HQ.y*.35)+16;g.position.set(a.x,y,a.z);
  const heart=new T.Mesh(new T.IcosahedronGeometry(1.7,1),coreM),ring=new T.Group();for(let q=0;q<7;q++){const m=new T.Mesh(new T.OctahedronGeometry(1),shardM),v=q/7*Math.PI*2;m.position.set(Math.cos(v)*3.4,Math.sin(q*2.1)*.7,Math.sin(v)*3.4);m.scale.set(.55,1.7+.5*Math.sin(q*5),.55);m.rotation.set(rnd(-.4,.4),v,rnd(-.4,.4));ring.add(m)}g.add(heart,ring);scene.add(g);
  const k={boss:true,g,ring,heart,p:g.position,r:3,hp:9,mass:1e9,tether:new fx.Rod(0xff5a35,1.1),hit(d){if(k.gone)return;k.hp-=d;k.hurt=1;if(k.hp<=0){k.gone=true;scene.remove(g);k.tether.hide();fx.boom(k.p,2.6);fx.ring(k.p,0xffb27a,60,.9);play('boom',k.p,1.4);play('soak');P.shake=.5;W.power=Math.min(100,W.power+20);P.light=100;const n=W.cores.filter(c=>!c.gone).length;X.add(300,n?`${n} anchors left`:'');buzz(0,.8,120);buzz(1,.8,120);
    // its light flies to you
    for(let q=0;q<16;q++)fx.trail(a.copy(k.p).lerp(P.head,q/16),HERO.sol.glow,1.6,.4+q*.05);if(!n){X.shout('FULL POWER');P.shake=.7;play('nova')}}}};
  for(let q=0;q<2;q++)new F.Foe('gnat',k.p.clone().add(V(q?9:-9,3,6)));return k}

/* ---------- it begins ---------- */
export function begin(){if(W.step)return false;if(!pl.sol()){X.say('Only Solstice is strong enough for that');return false}if(X.G.step!=='rest'){X.say('Finish what you are doing first');return false}
  world??=makeWorld();F.clear();camera.far=9500;camera.updateProjectionMatrix();W.step='fall';W.t=0;W.power=0;W.k=0;W.rocks=[];W.raise=0;W.cores=Array.from({length:5},(_,i)=>anchor(i));F.extra.push(...W.cores);world.m.uniforms.heat.value=0;X.G.step='worlds';P.nova=0;P.full=full;X.shout('WORLDFALL');X.say('Another Earth is falling towards yours',5);play('stomp',null,1.2);play('alarm');return true}
export function stop(){if(!W.step)return;const wasCut=W.step==='cut';W.step='';calm();fade(0);if(world)world.g.visible=false;for(const k of W.cores){k.gone=true;scene.remove(k.g);k.tether.hide()}W.cores=[];F.extra.length=0;for(const r of W.rocks||[])scene.remove(r.m);W.rocks=[];dark();P.full=null;P.cut=false;hero&&(hero.g.visible=false);ray_?.hide();camera.far=4000;camera.updateProjectionMatrix();document.body.classList.remove('cut');if(wasCut)P.frozen=false}
export const left=()=>W.step==='fall'?Math.max(0,TIME-W.t):0;
const high=()=>P.head.y>HQ.y+45;
function full(){if(W.step!=='fall')return;if(W.power<100){play('tick',null,.5);X.say('Break all five anchors to reach full power',2.5);return}if(!high()){X.say('Fly up above the tower first',2.5);return}cut0()}
const rockG=new T.IcosahedronGeometry(1.6,0);
// called every moment while you play. Gives back what to do and where
export function tick(dt){W.t+=dt;const n=W.cores.filter(c=>!c.gone).length;W.k=cl(W.t/TIME,0,1);const e=W.k*W.k*(3-2*W.k),near=HQ.y+420;P.nova=W.power;
  mood(cl(W.t/6,0,1)*(.45+.55*W.k));put(0,lerp(HQ.y+4300,near,e),lerp(-5200,-260,e),cl(W.t/4,0,1));world.g.rotation.y=W.t*.006;world.m.uniforms.crack.value=.15+W.k;world.m.uniforms.t.value=time.value;
  for(const k of W.cores){if(k.gone)continue;k.ring.rotation.y+=dt*1.4;k.heart.rotation.x+=dt;k.hurt=Math.max(0,(k.hurt||0)-dt*4);k.heart.scale.setScalar(1+.12*Math.sin(time.value*6)+k.hurt*.35);b.copy(world.g.position).sub(k.p).normalize();k.tether.set(k.p.clone(),c.copy(b).multiplyScalar(Math.min(3000,world.g.position.distanceTo(k.p)-RAD)).add(k.p).clone(),1+.2*Math.sin(time.value*9))}
  P.shake=Math.max(P.shake,.14+.24*W.k);if(Math.random()<dt*(.25+W.k*.6)){play('stomp',null,.35+.5*W.k);buzz(0,.3,200);buzz(1,.3,200)}
  // pieces of the other world come down
  if(Math.random()<dt*(.35+W.k*1.1)&&W.rocks.length<(lite?3:6)){const m=new T.Mesh(rockG,coreM);m.position.set(P.head.x+rnd(-160,160),P.head.y+rnd(180,300),P.head.z+rnd(-240,40));scene.add(m);W.rocks.push({m,p:m.position,v:V(rnd(-18,18),-rnd(60,90),rnd(-10,26))})}
  for(let i=W.rocks.length;i--;){const r=W.rocks[i];r.p.addScaledVector(r.v,dt);r.m.rotation.x+=dt*5;fx.trail(r.p,[1,.45,.15],3.4,.7);if(r.p.y<floorAt(a.copy(r.p).setY(r.p.y+6),H)+1||r.p.y<-5){fx.boom(r.p,1.5);play('boom',r.p,.8);scene.remove(r.m);W.rocks.splice(i,1)}}
  // you can't fly into it
  const roof=W.bottom-190;if(P.head.y>roof){rig.position.y-=P.head.y-roof;P.vel.y=Math.min(0,P.vel.y)}
  if(W.t>=TIME){lose();return null}
  if(n){const k=W.cores.filter(c=>!c.gone).sort((p,q)=>p.p.distanceToSquared(P.head)-q.p.distanceToSquared(P.head))[0];return{say:`Break the anchors dragging it down. Full power: ${W.power}%`,at:k.p}}
  if(inVR()){const up=P.hands.every(h=>h.p.y>P.head.y+.05*P.scale&&h.grip);W.raise=up&&high()?W.raise+dt:0;if(W.raise>.7){cut0();return null}}
  return{say:high()?inVR()?'Raise both hands and squeeze both grips, or press B. Give it everything':X.touch?'Tap Full. Give it everything':'Press Q. Give it everything':'Full power! Fly up above the tower',at:a.set(0,HQ.y+75,0).clone()}}
function lose(){stop();fade(1,0xffffff);W.white=1;X.shout('WORLDS COLLIDED');X.say('You wake up, and it never happened. Try again when you are ready',6);play('drop');play('boom',null,1.5);pl.place(V(0,HQ.y,6),0);X.rest(12)}
// the last of a white flash, after everything else is over
export function after(dt){if(!W.white||W.step)return;W.white=Math.max(0,W.white-dt*.6);fade(W.white,0xffffff)}

/* ---------- the cutscene ---------- */
let hero=null,ray_=null;
function makeHero(){const g=new T.Group(),h=HERO.sol,s=h.suit,t=h.trim,A=q=>[part(new T.SphereGeometry(.13,14,10),t,{p:[q*.3,.52,0]}),part(new T.CapsuleGeometry(.08,.3,4,10),s,{p:[q*.35,.74,-.02],r:[0,0,q*-.22]}),part(new T.CapsuleGeometry(.07,.28,4,10),s,{p:[q*.37,1.08,-.05],r:[-.1,0,q*.12]}),part(cyl(.088,.074,.2,14),t,{p:[q*.355,1.16,-.06],r:[-.1,0,q*.12]}),part(block(.11,.17,.05,.02),s,{p:[q*.335,1.36,-.08],r:[-.35,0,0]})],
    L=(q,z,r)=>[part(new T.CapsuleGeometry(.105,.36,4,12),s,{p:[q*.125,-.3,z*.5],r:[r,0,0]}),part(new T.CapsuleGeometry(.085,.34,4,12),s,{p:[q*.13,-.76,z*1.3-.02],r:[r+.25,0,0]}),part(cyl(.1,.085,.34,14),t,{p:[q*.13,-.88,z*1.5-.05],r:[r+.25,0,0]}),part(block(.12,.1,.27,.04),t,{p:[q*.13,-1.09,z*1.7-.02],r:[.75,0,0]})];
  g.add(melt([part(new T.CapsuleGeometry(.2,.3,6,16),s,{p:[0,.3,0],s:[1.25,1,.78]}),part(new T.CapsuleGeometry(.16,.1,5,14),s,{p:[0,.0,0],s:[1.15,1,.85]}),part(cyl(.19,.19,.07,20),t,{p:[0,.03,0],s:[1.05,1,.82]}),part(new T.SphereGeometry(.13,16,12),t,{p:[0,.42,.13],s:[1,1,.35]}),part(cyl(.07,.08,.12,12),s,{p:[0,.66,0]}),part(new T.SphereGeometry(.15,20,16),s,{p:[0,.83,.0],s:[.9,1.12,1]}),part(block(.25,.07,.1,.03),t,{p:[0,.86,.11],r:[-.25,0,0]}),...A(1),...A(-1),...L(1,.08,-.15),...L(-1,-.1,.18)],soft));
  const cg=new T.PlaneGeometry(1,1,8,12),cape=new T.Mesh(cg,new T.MeshStandardMaterial({color:t,roughness:.8,side:T.DoubleSide}));cape.frustumCulled=false;g.add(cape);const glow=[-1,1].map(q=>{const m=new T.Mesh(ball(.09,14,10),glowM(0xffc07a,2));m.position.set(q*.335,1.42,-.05);g.add(m);return m});
  g.traverse(o=>{o.frustumCulled=false});scene.add(g);return{g,glow,wave(t){const p=cg.attributes.position;for(let i=0;i<p.count;i++){const u=(i%9)/8-.5,v=Math.floor(i/9)/12;p.setXYZ(i,u*(.55+v*.75),.56-v*1.45,-.17-v*.55-Math.sin(t*5.5-v*5+u*3)*.17*v-Math.abs(u)*.12*(1-v))}p.needsUpdate=true;cg.computeVertexNormals()}}}
const seg=[3.6,3.2,3,3.8,5,3.8,5.4],total=seg.reduce((s,v)=>s+v,0),pos=V(),aimAt=V(),was=V(),hp=V();
function cut0(){W.step='cut';W.c=0;W.shot=-1;W.white=0;hero??=makeHero();makeLight();ray_??=new fx.Rod(0xff9440,2.6);F.clear();F.extra.length=0;for(const r of W.rocks)scene.remove(r.m);W.rocks=[];for(const h of P.hands)pl.drop(h);P.flip=null;P.vel.set(0,0,0);P.frozen=true;P.cut=true;P.full=null;hp.set(PITCH/2,HQ.y+95,PITCH*.5);X.G.goal=X.G.skip='';X.point(null);document.body.classList.add('cut');X.G.msgT=0}
const near=()=>hp.y+430,S=(t,p,q)=>{const k=cl((t-p)/(q-p),0,1);return k*k*(3-2*k)};
function shot(i,u,t){const g=hero.g;switch(i){
  case 0:pos.set(hp.x+2.6-u*.5,hp.y-1.0+u*.25,hp.z+4.3-u*1.1);aimAt.set(hp.x-.2,hp.y+1.5,hp.z);break;                                                    // close: you, and the world above you
  case 1:pos.set(hp.x+165-u*18,hp.y+75,hp.z+215-u*18);aimAt.set(hp.x-10,hp.y+190,hp.z-60);break;                                                        // far off: the light goes up
  case 2:pos.set(hp.x+150-u*30,near()-150,hp.z+190-u*20);aimAt.set(hp.x,near()-25,hp.z);break;                                                          // under the other city, where it hits
  case 3:pos.set(hp.x-1.9+u*.7,hp.y-.5+u*.5,hp.z+3.9-u*1.0);aimAt.set(hp.x+.1,hp.y+.8,hp.z);break;                                                       // inside the light
  case 4:pos.set(SKY.x-1500+u*300,SKY.y+260,SKY.z+2700+u*1300);aimAt.set(SKY.x+120,SKY.y+60+420*u,SKY.z);break;                                                // from space
  case 5:pos.set(PITCH/2,2.4,PITCH*2.3-u*5);aimAt.set(PITCH/2,HQ.y*.8+u*60,PITCH*.4);break;                                                                // from the street
  default:pos.set(hp.x-3.4+u*1.5,hp.y+.7+u*.4,hp.z+4.6+u*2.2);aimAt.set(hp.x+.2,hp.y+.45,hp.z)}}                                                         // and quiet
export function cut(dt){if(W.step!=='cut')return;if(!X.playing())return;P.frozen=true;W.c+=dt;let i=0,s=W.c;while(i<6&&s>seg[i])s-=seg[i++];const u=cl(s/seg[i],0,1),t=W.c,fresh=i!==W.shot;W.shot=i;hero.g.visible=true;hero.wave(t);
  shot(i,u,t);if(fresh){pl.place(V(pos.x,0,pos.z),Math.atan2(-(aimAt.x-pos.x),-(aimAt.z-pos.z)));was.copy(pos);rig.updateMatrixWorld(true);camera.getWorldPosition(a);rig.position.y+=pos.y-a.y}
  else{if(inVR())rig.position.add(a.copy(pos).sub(was));else{rig.position.x=pos.x;rig.position.z=pos.z;rig.position.y=pos.y-P.size}was.copy(pos)}
  if(!inVR()){a.copy(aimAt).sub(pos);P.yaw=Math.atan2(-a.x,-a.z);P.pitch=Math.atan2(a.y,Math.hypot(a.x,a.z));rig.position.y=pos.y-P.size}
  const g=hero.g,m=world.m.uniforms;m.t.value=time.value;m.crack.value=.95;g.position.copy(hp);g.rotation.set(0,i===6?.35:i===3?-.5:-.25,0);
  const hands=b.set(0,1.42,-.05).applyEuler(g.rotation).add(hp).clone(),fire=i>0&&i<6;dark();for(const o of hero.glow)o.scale.setScalar(i===6?.6:1+u*(i?0:2.2)+.25*Math.sin(t*30));
  let push=0;if(i===2)push=u*u*60;if(i===5)push=60+S(u,.05,1)*S(u,.05,1)*5200;const bot=near()-(i===1?u*22:22*(i>1))+push;
  if(i<6){mood(1-(i===5?S(u,.35,1)*.55:0));put(hp.x,bot,hp.z-(i===5?push*.55:0),i===5?1-S(u,.8,1):1);m.heat.value=fire?i===1?S(u,.25,.5)*.8:1:0}
  if(i===0||i===3||i===6){aura.position.set(hp.x,hp.y+.35,hp.z);aura.scale.set(1.15,1.95,1.15).multiplyScalar(1+.05*Math.sin(t*4));show(aura,i===0?.15+u*.75:i===3?.8:.35*(1-u),t)}
  if(i===3){world.g.visible=false;storm.position.copy(P.head);show(storm,1,t);if(Math.random()<dt*50){c.set(rnd(-1,1),rnd(-1,1),rnd(-1,1)).setLength(rnd(1.5,5)).add(hp);fx.trail(c,[1,.85,.55],rnd(.05,.16),.5)}}
  if(i===4)space(u,t);
  if(fire&&i!==4){a.set(hp.x,bot-60,hp.z-(i===5?push*.55:0));if(i===3)a.copy(hands).setY(hands.y+34);if(i===1)a.lerpVectors(hands,a.clone(),S(u,.02,.26));ray_.set(hands.clone(),a.clone(),(i===1?.5+S(u,.2,1):i===3?.12:1.5+(i===5?u*2.2:u*.7))*(1+.08*Math.sin(t*50)));P.shake=i===3?.12:.3;if(Math.random()<dt*22&&i!==3&&(i>1||u>.26)){fx.sparks(a,8,[1,.6,.25],90,5);if(i<3)fx.ring(a,0xffa860,170,.8)}}else ray_.hide();
  if(i===0){P.shake=.12+u*.2;if(Math.random()<dt*70){c.set(rnd(-1,1),rnd(-1,1),rnd(-1,1)).setLength(rnd(1.4,3.2)).add(hands);fx.trail(c,HERO.sol.glow,.22,.35)}if(Math.random()<dt*9)fx.flash(hands,0xffb070,.8+u*2.4,.2)}
  if(fresh){if(i===0){X.shout('FULL POWER');play('sink',null,1);play('alarm',null,.4)}if(i===1){play('nova',null,1.2);buzz(0,1,600);buzz(1,1,600);fx.flash(hands,0xffd9a0,60,.6)}if(i===2){play('boom',null,1.5);play('drop')}if(i===3){play('nova',null,1.2);play('soak');buzz(0,1,900);buzz(1,1,900)}if(i===4){play('drop',null,1);play('sink',null,.7)}if(i===5){play('nova',null,1);play('stomp',null,1)}
    if(i===6){calm();world.g.visible=false;for(const k of W.cores)k.gone=true;play('win');X.shout('TWO WORLDS SAVED');fx.ring(hp,0xffc890,60,1.6)}}
  if(i>0&&i<6&&i!==4&&Math.random()<dt*3){play('boom',null,.5);buzz(0,.6,150);buzz(1,.6,150)}
  // white when the light wins, a blink of black between the other shots
  const e=seg[i]-s;if(i===2&&e<.45)fade(1-e/.45,0xfff0d8);else if(i===3)fade(s<.7?1-s/.7:e<.5?1-e/.5:0,0xfff0d8);else if(i===4&&s<.6)fade(1-s/.6,0xfff0d8);else if(i===5&&e<.7)fade(1-e/.7,0xffffff);else if(i===6)fade(s<1.6?1-s/1.6:e<.5?1-e/.5:0,s<1.6?0xffffff:0);else fade(s<.16&&i!==1?1-s/.16:e<.12?1-e/.12:0);
  if(t>=total)end()}
export function end(){if(W.step!=='cut')return;const p=hp.clone();stop();pl.place(V(p.x,p.y-1.2,p.z),0);P.fly=true;P.ground=false;P.hp=P.max;P.light=100;P.nova=100;fade(0);X.won()}
