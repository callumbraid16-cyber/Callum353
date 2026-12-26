// What is over your head: clouds, a moon, rain that knows where the roofs are, and lightning.
import {T,V,rnd,scene,camera,lite,U} from './core.js';
import {world,ray,gust} from './world.js';import {play,bedGain} from './audio.js';
const _c=V(),_o=V(),DOWN=V(0,-1,0);
const NOISE='float h1(vec2 p){p=fract(p*vec2(.1031,.1137));p+=dot(p,p.yx+33.3);return fract((p.x+p.y)*p.x);}';

/* ---------- the sky ---------- */
const dome=new T.Mesh(new T.SphereGeometry(200,32,16),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{nz:U.noise,t:U.time,fl:U.flash,rain:U.rain,fogC:{value:new T.Color()},top:{value:new T.Color(0x05080d)},glow:{value:new T.Color(0)},moon:{value:V(.45,.62,-.5).normalize()}},
  vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position.z=gl_Position.w*.99999;}',
  fragmentShader:NOISE+`varying vec3 d;uniform sampler2D nz;uniform float t,fl,rain;uniform vec3 fogC,top,glow,moon;
  void main(){vec3 v=normalize(d);float up=max(v.y,0.);vec2 q=v.xz/(up+.16);
    float c=texture2D(nz,q*.045+t*.0011).r*.55+texture2D(nz,q*.13-t*.0017).r*${lite?'.45':'.3+texture2D(nz,q*.41+t*.002).g*.15'};
    float cover=smoothstep(mix(.47,.3,rain),mix(.66,.56,rain),c),m=max(0.,dot(v,moon));
    vec3 s=mix(fogC,top,smoothstep(.02,.55,up));
    vec2 sp=v.xz/(up+.4)*230.,st=floor(sp);float tw=h1(st),sz=h1(st+7.);s+=(1.-cover)*(1.-rain)*step(.9955,tw)*smoothstep(.1,.45,up)*smoothstep(.34,.0,length(sp-st-.5))*(.12+.5*sz*sz*sz)*vec3(.8,.9,1.);
    float disc=smoothstep(.99935,.9996,m)*(.75+.5*texture2D(nz,v.xy*3.).r);
    s+=vec3(.95,.97,1.)*disc*(1.-cover*.93)*.9+vec3(.16,.2,.26)*(pow(m,260.)*1.1+pow(m,24.)*.22)*(1.-.35*cover);
    float edge=smoothstep(.3,.62,c)-smoothstep(.55,.95,c);
    vec3 cloud=mix(fogC*1.35,vec3(.02,.026,.034),c*.8)+vec3(.12,.15,.19)*edge*(.12+pow(m,7.));
    s=mix(s,cloud,cover*smoothstep(.0,.2,up)*.92);
    s+=glow*pow(1.-up,7.)*(.6+.6*c)+vec3(.5,.6,.85)*fl*(.05+.3*c*c*smoothstep(0.,.3,up));
    s=mix(fogC+glow*.35+vec3(.05,.06,.085)*fl,s,smoothstep(-.01,.13,v.y));
    s+=(h1(gl_FragCoord.xy)-.5)*.004;
    gl_FragColor=vec4(s,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`}));dome.frustumCulled=false;dome.renderOrder=-10;dome.visible=false;scene.add(dome);

/* ---------- rain. A picture of how high everything is, seen from above, stops it at the first roof ---------- */
const N=192,W=128,tops=new Float32Array(N*N);U.roof.value=new T.DataTexture(tops,N,N,T.RedFormat,T.FloatType);
function survey(){const k=W/N,h=(world.map.top||30)+30;for(let j=0;j<N;j++)for(let i=0;i<N;i++){const a=ray(_o.set((i+.5)*k-W/2,h,(j+.5)*k-W/2),DOWN,h+40);tops[j*N+i]=a?a.point.y:-50}U.roof.value.needsUpdate=true}
export const under=p=>{const i=Math.floor((p.x+W/2)/W*N),j=Math.floor((p.z+W/2)/W*N);return i>=0&&j>=0&&i<N&&j<N&&p.y<tops[j*N+i]-.05};
const quads=n=>{const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array([-1,0,0,1,0,0,1,1,0,-1,1,0]),3));g.setIndex([0,1,2,0,2,3]);const a=new Float32Array(n*4);for(let i=0;i<n*4;i++)a[i]=Math.random();g.setAttribute('r',new T.InstancedBufferAttribute(a,4));g.instanceCount=n;return g};
const wet={roof:U.roof,t:U.time,rain:U.rain,fl:U.flash,bP:U.beamP,bD:U.beamD,bK:U.beamK,c:{value:V()},w:{value:V()},amb:U.amb},LIT=`uniform sampler2D roof;uniform vec3 bP,bD,c,w,amb;uniform float bK,t,rain,fl;attribute vec4 r;varying vec3 col;varying vec2 q;
  float roofAt(vec2 p){return texture2D(roof,p/128.+.5).r;}
  vec3 lightAt(vec3 p){vec3 b=p-bP;float l=length(b);return amb*1.6+vec3(.5,.56,.7)*fl+vec3(1.,.92,.78)*bK*1.5*smoothstep(.87,.965,dot(b/max(l,.01),bD))/(1.+l*l*.05);}`;
const mat=(v,f)=>new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,side:T.DoubleSide,uniforms:wet,vertexShader:LIT+v,fragmentShader:`varying vec3 col;varying vec2 q;void main(){${f}\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}`});
const drops=new T.Mesh(quads(lite?700:2200),mat(`void main(){vec3 B=vec3(18.,13.,18.),vel=vec3(w.x,-9.-2.*r.w,w.z),p=mod(r.xyz*B+vel*t-c+B*.5,B)-B*.5+c;float d=distance(p,cameraPosition);
  vec3 dir=normalize(vel),s=normalize(cross(dir,cameraPosition-p));float len=.22+.3*r.w;
  vec3 z=p+s*position.x*(.0011+.0009*d)-dir*len*position.y;float on=step(roofAt(p.xz),p.y)*step(r.w*.96+.02,rain)*smoothstep(.35,1.,d);
  col=lightAt(p)*on;q=vec2(position.x,position.y);gl_Position=projectionMatrix*viewMatrix*vec4(z,1.);if(on<=0.)gl_Position=vec4(2.,2.,2.,1.);}`,'gl_FragColor=vec4(col*.3*(1.-abs(q.x))*q.y*(1.-q.y)*3.,1.);'));
const splash=new T.Mesh(quads(lite?160:520),mat(`${NOISE}void main(){float k=t*3.4+r.w*9.,n=floor(k),a=fract(k);vec2 o=(vec2(h1(r.xy*91.+n),h1(r.yz*77.+n*1.7))-.5)*14.+c.xz;float y=roofAt(o);vec3 p=vec3(o.x,y+.01,o.y);float d=distance(p,cameraPosition),on=step(abs(y-c.y),7.)*step(r.x,rain);
  vec3 s=normalize(cross(vec3(0.,1.,0.),cameraPosition-p));float z=(.012+.035*a)*(.6+.8*r.z);col=lightAt(p)*on*(1.-a);q=position.xy;gl_Position=projectionMatrix*viewMatrix*vec4(p+s*position.x*z+vec3(0.,1.,0.)*position.y*z*1.1,1.);if(on<=0.)gl_Position=vec4(2.,2.,2.,1.);}`,'float e=length(vec2(q.x,(q.y-.05)*1.1));gl_FragColor=vec4(col*.3*smoothstep(.1,.8,e)*smoothstep(1.,.7,e)*(1.-q.y),1.);'));
for(const m of[drops,splash]){m.frustumCulled=false;m.renderOrder=6;m.visible=false;scene.add(m)}

/* ---------- which night it is, and the storm ---------- */
let storm=0,next=40,fl=0,again=0,soaked=0;const base=new T.Color(),fog0=new T.Color();
/* for a headset or phone that is falling behind: the rain gets thinner and the splashes stop */
export function calm(){splash.geometry.instanceCount=0;drops.geometry.instanceCount=lite?260:900}
export const air={wet:0};          // how much rain is landing on you
export function begin(name,seed=0){const M=world.map,o=!!M.outside;dome.visible=o;U.grime.value=name==='hub'?.4:.85;base.copy(U.amb.value);fog0.copy(scene.fog.color);
  storm=!o?0:name==='fort'?.75:[.0,.45,.9][Math.abs(seed|0)%3];U.rain.value=storm;fl=again=0;U.flash.value=0;next=rnd(25,60);if(o)survey();const u=dome.material.uniforms;u.fogC.value.copy(fog0);u.glow.value.setHex(name==='fort'?0x1c1008:0);drops.visible=splash.visible=storm>0}
export function strike(){fl=1;again=Math.random()<.7?rnd(.09,.2):0;const d=rnd(.7,3.4);setTimeout(()=>play('thunder',{g:1.25-.22*d,r:rnd(.75,1.1),echo:true}),d*1000)}
export function tick(dt,p){if(!world.map?.outside)return;camera.getWorldPosition(_c);dome.position.copy(_c);wet.c.value.copy(_c);
  wet.w.value.x+=((.6+gust.k*2.6)-wet.w.value.x)*Math.min(1,dt);wet.w.value.z=wet.w.value.x*.55;wet.w.value.x=Math.min(wet.w.value.x,3);
  if(storm>.6&&(next-=dt)<0){next=rnd(35,90);strike()}if(again>0&&(again-=dt)<=0)fl=.8;fl=Math.max(0,fl-dt*(fl>.35?4.2:.9));const k=U.flash.value=fl*fl;
  U.amb.value.copy(base);if(k>0){U.amb.value.r+=k*.085;U.amb.value.g+=k*.1;U.amb.value.b+=k*.15}scene.fog.color.copy(fog0);if(k>0){scene.fog.color.r+=k*.05;scene.fog.color.g+=k*.06;scene.fog.color.b+=k*.085}
  const dry=under(p);soaked+=((dry?0:storm)-soaked)*Math.min(1,dt*2.5);air.wet=soaked;bedGain('rain',storm?(dry?.32:.85)*storm:0)}
