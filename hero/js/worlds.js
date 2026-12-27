// Worldfall: Solstice calls down another Earth. Break the five anchors that drag it closer, fill up with their light,
// then give everything you have to push it back. The ending plays by itself, as a cutscene.
import {GLTFLoader} from 'loader';import * as film from './film.js';
import {T,V,cl,lerp,rnd,ease,scene,camera,rig,renderer,inVR,lite,seeded,part,block,cyl,ball,hoop,melt,soft,glowM,mergeGeometries,time,UP} from './core.js';
import {HQ,PITCH,MAP,floorAt} from './city.js';import * as fx from './fx.js';import {play} from './audio.js';import * as F from './foes.js';import * as pl from './player.js';import {P,HERO,buzz} from './player.js';
const RAD=1500,TIME=100,W={step:'',t:0,power:0,cores:[],k:0},a=V(),b=V(),c=V(),H={n:V(),p:V()};let X=null;
export const draw=more=>film.draw(more||W.step==='cut');export const resetShare=()=>{share.hz.value=.00016;share.day.value=1;share.lamp.value.set(.5,.25,.75).normalize()};
export const init=x=>{X=x},on=()=>!!W.step,cutting=()=>W.step==='cut',state=W;

export const NOISE='float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}float fb(vec3 p){float s=0.,m=.5;for(int i=0;i<'+(lite?3:4)+';i++){s+=n3(p)*m;m*=.5;p=p*2.03+7.;}return s;}';

/* ---------- the other Earth. Its ground, sea, height and weather are painted by tools/planet.py ---------- */
let world=null;const BLK=46,TOWN=640;export const share={heat:{value:0},hit:{value:V(0,-1,0)},hw:{value:60},hz:{value:.00016},hc:{value:new T.Color(.2,.035,.018)},day:{value:1},t:{value:0},lamp:{value:V(.5,.25,.75).normalize()}};
const HAZE='uniform float hz;uniform vec3 hc;vec3 haze(vec3 c,float d){return mix(c,hc,1.-exp(-d*hz-d*d*hz*hz*2.5));}';
export function planetM(own,pic='planet'){const L=f=>{const t=new T.TextureLoader().load(f);t.wrapS=T.RepeatWrapping;t.anisotropy=8;return t},C=planetM.c??={},map=C[pic]??=L(`./tex/${pic}.jpg`),dat=C[pic+'_d']??=L(`./tex/${pic}_d.jpg`);map.colorSpace=T.SRGBColorSpace;
  return new T.ShaderMaterial({uniforms:{...share,hit:{value:share.hit.value.clone()},map:{value:map},dat:{value:dat},a:{value:own?1:0},crack:{value:0},rc:{value:own?V(.3,.62,1.25):V(1,.42,.22)},town:{value:own?0:1}},transparent:true,
    vertexShader:'varying vec2 u;varying vec3 n,w,o,ax;void main(){u=uv;o=normalize(position);n=normalize(mat3(modelMatrix)*normal);ax=normalize(mat3(modelMatrix)*vec3(0.,1.,0.));vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
    fragmentShader:`uniform sampler2D map,dat;uniform float crack,a,heat,t,hw,day,town;uniform vec3 hit,rc,lamp;varying vec2 u;varying vec3 n,w,o,ax;${HAZE}${NOISE}
    void main(){vec3 v=cameraPosition-w,N=normalize(n);float dist=length(v);v/=dist;vec3 X=normalize(cross(ax,N)+1e-5),Y=cross(N,X);vec3 d=texture2D(dat,u).rgb;vec2 e=vec2(1./2048.,1./1024.);
      vec2 g=vec2(texture2D(dat,u+vec2(e.x,0.)).r-texture2D(dat,u-vec2(e.x,0.)).r,texture2D(dat,u+vec2(0.,e.y)).r-texture2D(dat,u-vec2(0.,e.y)).r);vec3 B=normalize(N-(X*g.x+Y*g.y)*2.6*(1.-d.b));
      vec2 cu=u+vec2(t*.0004,0.);float fine=fb(o*70.),cl=texture2D(dat,cu).g;cl=smoothstep(.12,.95,cl*(.62+.85*fine));vec2 so=vec2(dot(lamp,X),dot(lamp,Y))*.004;float sh=texture2D(dat,cu+so).g;
      vec3 c=texture2D(map,u).rgb*(.8+.4*fine);float sun=dot(B,lamp),term=smoothstep(-.12,.35,dot(N,lamp)),lit=max(0.,sun)*term;vec3 warm=vec3(1.25,1.02,.86);
      vec3 H=normalize(lamp+v);float sp=pow(max(dot(N,H),0.),180.)*2.2+pow(max(dot(N,H),0.),30.)*.07;
      float r=length(o.xz)*${RAD}.,tw=o.y<0.?town*smoothstep(${TOWN+130}.,${TOWN-60}.,r+(n3(o*40.)-.5)*220.):0.;vec2 q=o.xz*${RAD}./${BLK}.;vec2 k=abs(fract(q+.5)-.5)*${BLK}.;float aa=clamp(fwidth(q.x)*${BLK}.,.4,30.),st=max(smoothstep(6.+aa,5.-min(aa,4.),${BLK/2}.-k.x),smoothstep(6.+aa,5.-min(aa,4.),${BLK/2}.-k.y));
      c=mix(c,vec3(.05,.047,.05),tw);cl*=1.-tw;sh*=1.-tw;
      vec3 out_=c*(lit*warm*2.1*day*(1.-.6*sh)+vec3(.035,.05,.08)*(.4+day));out_+=warm*sp*d.b*term*day*(1.-cl)*(1.-tw);
      float cb=.75+.5*(texture2D(dat,cu-so*1.5).g<cl?1.:.4);out_=mix(out_,vec3(.92,.95,1.)*(max(0.,dot(N,lamp)*.85+.15)*term*warm*1.5*day*cb+vec3(.03,.04,.06)*(.4+day)),cl*.92);
      out_+=vec3(1.,.55,.22)*tw*(st*(.5+.9*n3(o*400.))+.02)*mix(.9,.16,smoothstep(700.,2200.,dist));
      float dark=1.-smoothstep(.0,.25,lit*day);out_+=vec3(1.,.62,.28)*dark*(1.-d.b)*(1.-cl)*pow(n3(o*26.),3.)*smoothstep(.55,.9,n3(o*170.))*1.3*(1.-tw);
      float dd=distance(N,hit);vec3 T2=normalize(hit*1.07-N*.999);float cn=max(0.,dot(B,T2))*.8+.2;vec3 base=mix(c,vec3(.85),cl);out_+=base*vec3(2.6,1.35,.62)*heat*cn/(1.+dd*dd*14.)*(day<.9?1.:.35);out_+=vec3(5.,2.6,1.)*heat*exp(-dd*dd*hw*2.2);
      float cr=1.-abs(fb(o*7.+3.)*2.12-1.);out_+=vec3(3.2,.75,.14)*pow(max(cr,0.),26.)*crack*heat*exp(-dd*dd*5.)*(.4+fine)*1.6*(1.-tw);
      float f=1.-max(0.,dot(N,v));out_=mix(out_,rc*(.1+.9*term*day+.8*heat/(1.+dd*dd*5.))*.9,pow(f,3.2)*.85);out_+=rc*pow(f,9.)*.4;
      out_=haze(out_,dist*(1.-.5*pow(f,2.)));gl_FragColor=vec4(out_,a);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`})}
// the air round it, seen against the black
export const airM=rc=>new T.ShaderMaterial({uniforms:{...share,rc:{value:rc},hit:{value:V(0,-1,0)}},side:T.BackSide,transparent:true,depthWrite:false,blending:T.AdditiveBlending,vertexShader:'varying vec3 n,w;void main(){n=normalize(mat3(modelMatrix)*normal);vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
  fragmentShader:'uniform vec3 rc,lamp,hit;uniform float heat,day;varying vec3 n,w;void main(){vec3 N=normalize(n),v=normalize(cameraPosition-w);float g=clamp(-dot(N,v)/.3,0.,1.);float d=distance(N,hit);gl_FragColor=vec4(mix(rc,vec3(1.,.7,.4),.6/(1.+d*d*9.)*heat)*pow(g,3.)*(.12+day*max(0.,dot(N,lamp)+.2)+heat*.9/(1.+d*d*6.)),1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'});
function makeWorld(){const g=new T.Group(),m=planetM(false),s=new T.Mesh(new T.SphereGeometry(RAD,lite?96:192,lite?64:128),m);s.frustumCulled=false;s.renderOrder=-3;g.add(s);
  // its city, hanging upside down over ours: blocks between lit streets, taller towards the middle, stepped like real towers
  const R=seeded(8),r2=(a,b)=>a+R()*(b-a),L=[],o=new T.Object3D(),K=Math.ceil(TOWN/BLK);for(let i=-K;i<K;i++)for(let j=-K;j<K;j++){const x=(i+.5)*BLK,z=(j+.5)*BLK,l=Math.hypot(x,z)/TOWN;if(l>1||R()<.05)continue;const core=Math.exp(-l*l*7),hub=Math.exp(-(((x-210)/110)**2+((z+190)/110)**2)),n=core>.45?1:R()<.5?2:4,u=(BLK-12)/(n>1?2:1),v=(BLK-12)/(n>2?2:1);
      for(let k=0;k<n;k++){const cx=x+(n>1?(k%2-.5)*u:0),cz=z+(n>2?((k>>1)-.5)*v:0);let w=u*r2(.8,.96),d=v*r2(.8,.96),h=r2(14,34)+(core*r2(40,165)+hub*r2(20,110))*(R()<.7?1:.5),y=0;const tiers=h>70?3:h>42?2:1,sd=R();for(let q=0;q<tiers;q++){const hh=q===tiers-1?h-y:h*(tiers===3?[.45,.35][q]:.65);L.push([cx,cz,y,w,hh,d,sd]);y+=hh;w*=r2(.62,.84);d*=r2(.62,.84)}if(h>110&&R()<.6)L.push([cx,cz,y,1.3,r2(16,34),1.3,2])}}
  const box=new T.BoxGeometry(1,1,1);box.translate(0,.5,0);const sd=new Float32Array(L.length);const cm=new T.ShaderMaterial({uniforms:share,
    vertexShader:'attribute float sd;varying vec3 n,w,q,l;varying float s,H;void main(){vec3 k=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));q=position*k;H=k.y;l=normal;s=sd;mat4 M=modelMatrix*instanceMatrix;n=normalize(mat3(M)*(normal/(k*k)));vec4 p=M*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
    fragmentShader:`uniform float heat,hw,t;uniform vec3 hit,lamp;varying vec3 n,w,q,l;varying float s,H;${HAZE}float h(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
    void main(){vec3 N=normalize(n),v=cameraPosition-w;float D=length(v);v/=D;vec3 wall=mix(vec3(.075,.07,.075),vec3(.17,.13,.11),fract(s*7.3));vec3 c=wall*(vec3(.34,.12,.1)*(.55+.45*N.y)+vec3(.9,.36,.22)*max(0.,dot(N,lamp))*.7);
      if(abs(l.y)<.5&&s<1.5){vec2 p=vec2(abs(l.x)>.5?q.z:q.x,q.y),z=p/vec2(2.7,3.7),i=floor(z),f=fract(z);float aa=max(fwidth(z.x),fwidth(z.y)),pane=smoothstep(.14-aa,.14+aa,f.x)*smoothstep(.86+aa,.86-aa,f.x)*smoothstep(.2-aa,.2+aa,f.y)*smoothstep(.84+aa,.84-aa,f.y);float r=h(vec3(i,floor(s*999.)+l.x*3.+l.z*7.)),fl=h(vec3(i.y,floor(s*999.),3.)),on=step(.66-.3*step(.8,fl),r);vec3 lc=mix(vec3(1.,.6,.27),vec3(.85,.92,1.),step(.86,fract(s*31.+fl*.35)))*(.35+1.5*fract(r*17.));
        float far=smoothstep(.35,1.1,aa);vec3 gl=mix(lc*on,vec3(1.,.66,.36)*.36,far)*mix(pane,.42,far);float fr=pow(1.-abs(dot(N,v)),4.);c=mix(c,vec3(.012,.013,.018),mix(pane,.4,far)*.8);c+=gl*.95+vec3(.6,.2,.12)*fr*.25*pane;c*=.72+.28*smoothstep(0.,16.,q.y);}
      if(s>1.5)c+=vec3(2.6,.2,.1)*step(H-1.8,q.y)*(.5+.5*sin(t*2.5+w.x));
      vec3 up=normalize(vec3(w.x,0.,w.z)-vec3(cameraPosition.x*0.,0.,0.)+1e-4);vec3 hp=vec3(glowAt.x,glowAt.y,glowAt.z)-w;float hd=length(hp);c+=(wall+.05)*vec3(3.4,1.7,.75)*heat*(max(0.,dot(N,hp/hd))+.12)*36./(1.+hd*hd*.0034);
      gl_FragColor=vec4(haze(c,D),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`.replace('vec3 up=normalize(vec3(w.x,0.,w.z)-vec3(cameraPosition.x*0.,0.,0.)+1e-4);','').replace('uniform vec3 hit,lamp;','uniform vec3 hit,lamp,glowAt;')});
  share.glowAt={value:V()};cm.uniforms=share;const I=new T.InstancedMesh(box,cm,L.length);L.forEach(([x,z,y,w,h,d,q],i)=>{a.set(x,-Math.sqrt(RAD*RAD-x*x-z*z),z).normalize();o.position.copy(a).multiplyScalar(RAD-1.5+y);o.quaternion.setFromUnitVectors(UP,a);o.scale.set(w,h,d);o.updateMatrix();I.setMatrixAt(i,o.matrix);sd[i]=q});box.setAttribute('sd',new T.InstancedBufferAttribute(sd,1));
  I.frustumCulled=false;I.renderOrder=-2;g.add(I);g.visible=false;scene.add(g);return{g,m,I}}
// a red sky in front of the usual one, with weather in it
const dome=new T.Mesh(new T.SphereGeometry(3600,48,32),new T.ShaderMaterial({uniforms:{k:{value:0},s:{value:0},t:share.t},side:T.BackSide,transparent:true,depthWrite:false,vertexShader:'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec3 p;uniform float k,s,t;${NOISE}float H(vec3 q){return fract(sin(dot(q,vec3(127.1,311.7,74.7)))*43758.5453);}
  void main(){vec3 d=normalize(p);if(s>.5){vec3 q=d*150.,c=floor(q);float r=H(c),e=length(fract(q)-.5-.3*(vec3(H(c+1.),H(c+2.),H(c+3.))-.5)),b=H(c+5.);vec3 o=vec3(.002,.003,.007)+mix(vec3(1.,.75,.5),vec3(.65,.82,1.),H(c+4.))*step(.972,r)*smoothstep(.2,.02,e)*(.12+2.2*b*b*b*b);float m=exp(-pow(dot(d,normalize(vec3(.5,.62,.6)))*3.2,2.));o+=vec3(.03,.026,.036)*m*pow(fb(d*4.),2.)*2.2;gl_FragColor=vec4(o,1.);
    #include <colorspace_fragment>
    return;}
    float h=max(0.,d.y);vec3 c=mix(vec3(.42,.075,.03),vec3(.05,.01,.022),smoothstep(0.,.5,h));${lite?'':'vec2 q=d.xz/(h+.16);float w=fb(vec3(q*.9+t*.01,t*.02)),e=fb(vec3(q*2.1+w*1.6-t*.014,3.));float cl=smoothstep(.36,.72,e);c=mix(c,mix(vec3(.62,.16,.06),vec3(.04,.012,.02),smoothstep(.3,.75,w)),cl*smoothstep(0.,.1,h)*.85);'}gl_FragColor=vec4(c,k*(1.-.12*h));
    #include <colorspace_fragment>
    }`}));dome.renderOrder=-5;dome.frustumCulled=false;dome.visible=false;scene.add(dome);
// fades and the white flash, for the screen and for both eyes
const veil=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{k:{value:0},c:{value:new T.Color(0)}},vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'uniform float k;uniform vec3 c;void main(){gl_FragColor=vec4(c,k);}',transparent:true,depthTest:false,depthWrite:false}));veil.frustumCulled=false;veil.renderOrder=98;veil.visible=false;scene.add(veil);
export const fade=(k,c=0)=>{veil.visible=k>.004;veil.material.uniforms.k.value=cl(k,0,1);veil.material.uniforms.c.value.set(c)};

// Light as weather: a storm of white gold to float inside, and the same light wrapped round whoever makes it
const glowing=(geo,frag,o={})=>{const m=new T.Mesh(geo,new T.ShaderMaterial({uniforms:{k:{value:0},t:{value:0}},vertexShader:'varying vec3 p,n,e;varying vec2 u;void main(){u=uv;p=position;vec4 v=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;e=-v.xyz;gl_Position=projectionMatrix*v;}',fragmentShader:'varying vec3 p,n,e;varying vec2 u;uniform float k,t;'+NOISE+'void main(){'+frag+'}',transparent:true,depthWrite:false,...o}));m.frustumCulled=false;m.visible=false;scene.add(m);return m};
const show=(m,k,t)=>{m.visible=k>.004;m.material.uniforms.k.value=k;m.material.uniforms.t.value=t};
let storm=null,aura,flare,shock,ours=null;
function makeLight(){if(storm)return;
  storm=glowing(new T.SphereGeometry(40,40,28),`vec3 d=normalize(p)*2.1;float a=fb(d+vec3(0.,-t*.32,t*.1)),b=fb(d*1.7+a*2.4+vec3(t*.14,-t*.5,0.)),v=1.-abs(fb(d*2.6+b*1.6-vec3(0.,t*.6,0.))*2.1-1.);float up=normalize(p).y*.5+.5;
    vec3 c=mix(vec3(.62,.16,.04),vec3(1.,.62,.24),smoothstep(.25,.62,b));c=mix(c,vec3(1.,.93,.78),smoothstep(.42,.8,b+.25*up));c=mix(c,vec3(.7,.86,1.),smoothstep(.5,.72,a)*.55);c+=vec3(1.,.85,.6)*pow(max(v,0.),9.)*.9;c*=c*vec3(.95,.86,.76)*.92;gl_FragColor=vec4(c,k);
    #include <colorspace_fragment>`,{side:T.BackSide});storm.renderOrder=-2;
  aura=glowing(new T.SphereGeometry(1,40,28),`float f=abs(dot(normalize(n),normalize(e))),q=fb(p*2.6+vec3(0.,-t*1.5,t*.3)),w=smoothstep(.4,.8,q)*smoothstep(.12,1.,f)*smoothstep(1.,.35,abs(p.y));gl_FragColor=vec4(mix(vec3(1.,.5,.16),vec3(1.,.92,.74),w)*w*k,1.);`,{blending:T.AdditiveBlending,side:T.DoubleSide});aura.renderOrder=5;
  flare=glowing(new T.PlaneGeometry(1,1),`vec2 q=u*2.-1.;float r=length(q),g=exp(-r*r*26.)*1.8+exp(-r*5.)*.7,s=atan(q.y,q.x),y=pow(n3(vec3(cos(s)*5.,sin(s)*5.,t*.5)),3.)*exp(-r*3.2)*1.6;gl_FragColor=vec4((vec3(1.,.72,.42)*(g+y)+vec3(.35,.5,1.)*exp(-r*3.4)*.22)*k*smoothstep(1.,.6,r),1.);`,{blending:T.AdditiveBlending,depthTest:false});flare.renderOrder=6;
  shock=glowing(new T.PlaneGeometry(2,2),`float r=length(p.xy),w=fb(vec3(p.xy*5.,t*.6)),i=smoothstep(.45,.97,r)*smoothstep(1.,.97,r);gl_FragColor=vec4(mix(vec3(1.,.4,.12),vec3(1.,.9,.7),smoothstep(.8,.98,r))*i*(.35+w)*k,1.);`,{blending:T.AdditiveBlending,side:T.DoubleSide});shock.renderOrder=4;
  ours=new T.Mesh(world.g.children[0].geometry,planetM(true));ours.frustumCulled=false;ours.visible=false;ours.renderOrder=-3;scene.add(ours);
  air=[[ours,V(.3,.6,1.2)],[world.g,V(1,.4,.2)]].map(([p,c])=>{const m=new T.Mesh(new T.SphereGeometry(RAD*1.045,96,64),airM(c));m.frustumCulled=false;m.visible=false;m.renderOrder=-4;p.add(m);return m});
  beam=new T.Mesh(beamG,new T.ShaderMaterial({uniforms:{k:{value:1},t:{value:0},len:{value:1},wd:{value:1},hot:{value:1}},vertexShader:'varying vec3 n,e;varying vec2 u;uniform float len,wd;void main(){u=uv;vec3 p=position;p.xz*=mix(.12,1.,smoothstep(0.,min(1.,wd*9./len),uv.y));vec4 v=modelViewMatrix*vec4(p,1.);n=normalMatrix*normal;e=-v.xyz;gl_Position=projectionMatrix*v;}',
    fragmentShader:'varying vec3 n,e;varying vec2 u;uniform float k,t,len,wd,hot;'+NOISE+'void main(){float f=abs(dot(normalize(n),normalize(e))),y=u.y*len/wd;float s=fb(vec3(cos(u.x*6.283)*2.2,sin(u.x*6.283)*2.2,y*.35-t*9.)),w=fb(vec3(cos(u.x*6.283)*1.2,sin(u.x*6.283)*1.2,y*.12-t*4.)+4.);float core=pow(f,26.)*9.*hot+pow(f,7.)*1.6,sl=pow(f,1.7)*smoothstep(.3,.8,s)*1.1+pow(f,3.)*w*.7;gl_FragColor=vec4((vec3(1.,.82,.55)*core+vec3(1.,.42,.12)*sl)*k,1.);}',transparent:true,depthWrite:false,blending:T.AdditiveBlending,side:T.FrontSide}));beam.frustumCulled=false;beam.visible=false;beam.renderOrder=4;scene.add(beam)}
const shine=(p,q,w,k,t,hot=1)=>{a.copy(q).sub(p);const l=a.length()||1,u=beam.material.uniforms;beam.visible=true;beam.position.copy(p);beam.quaternion.setFromUnitVectors(UP,a.divideScalar(l));beam.scale.set(w,l,w);u.k.value=k;u.t.value=t;u.len.value=l;u.wd.value=w;u.hot.value=hot};let air=null;
const dark=()=>{for(const m of[storm,aura,flare,shock,ours,beam,rocks.m,...(air||[])])if(m)m.visible=false;share.hz.value=.00016;share.day.value=1;share.lamp.value.set(.5,.25,.75).normalize();dome.material.uniforms.s.value=0;if(world){const u=world.m.uniforms;u.town.value=1;u.hit.value.set(0,-1,0);u.hw.value=60}};
// far above everything: the two Earths, almost touching, and the light between them
const SKY=V(0,40000,0),AX=V(.34,.94,0).normalize(),mid=V();
function space(u,t){const k=S(u,.3,1),gap=2*RAD+130+k*2300,g=world.g;mid.copy(SKY);ours.visible=g.visible=true;world.I.visible=false;ours.position.copy(mid).addScaledVector(AX,-RAD-65-k*250);g.position.copy(ours.position).addScaledVector(AX,gap);ours.rotation.set(1.75,.4,.9+t*.012);share.day.value=.55;share.hz.value=0;share.lamp.value.set(-.82,.1,-.56).normalize();air[0].visible=air[1].visible=true;air[0].material.uniforms.hit.value.copy(AX);air[1].material.uniforms.hit.value.copy(AX).negate();g.rotation.y=t*.02;const w=world.m.uniforms,o=ours.material.uniforms;w.a.value=1;w.crack.value=.95-.6*k;w.hit.value.copy(AX).negate();o.hit.value.copy(AX);w.hw.value=o.hw.value=14+k*20;share.heat.value=1.15-.5*k;
  dome.visible=true;dome.position.copy(P.head);dome.material.uniforms.s.value=1;world.m.uniforms.town.value=0;show(flare,.5+.3*Math.sin(Math.min(1,u*3.3)*Math.PI)*1-.3*k,t);flare.position.copy(mid);flare.quaternion.copy(camera.getWorldQuaternion(new T.Quaternion()));flare.scale.setScalar(5200);const q=cl((u-.28)/.72,0,1);show(shock,q>0?(1-q)*1.3:0,t);shock.position.copy(mid);shock.quaternion.setFromUnitVectors(a.set(0,0,1),AX);shock.scale.setScalar(300+2500*(1-(1-q)*(1-q)))}

// the beam: a bright thread in a wide burning sleeve, with the light streaming up it
const beamG=new T.CylinderGeometry(1,1,1,28,40,true);beamG.translate(0,.5,0);let beam=null;const impact=V();
const rocks=(()=>{const n=lite?40:110,m=new T.InstancedMesh(new T.DodecahedronGeometry(1,0),new T.MeshStandardMaterial({color:0x3a2c28,roughness:.95,flatShading:true}),n),o=new T.Object3D(),L=[];const g=m.geometry.attributes.position;for(let i=0;i<g.count;i++){const k=.7+.5*Math.abs(Math.sin(g.getX(i)*5+g.getY(i)*9+g.getZ(i)*3));g.setXYZ(i,g.getX(i)*k,g.getY(i)*k,g.getZ(i)*k)}m.geometry.computeVertexNormals();m.frustumCulled=false;m.visible=false;scene.add(m);
  return{m,go(p){const R=seeded(5);L.length=0;for(let i=0;i<n;i++){const w=R()*6.28,d=20+R()*110;L.push({p:V(p.x+Math.cos(w)*d,p.y-R()*30,p.z+Math.sin(w)*d),v:V(Math.cos(w)*(8+R()*26),-R()*14,Math.sin(w)*(8+R()*26)),s:.5+R()*R()*5.5,r:R()*6,q:(R()-.5)*3})}},tick(dt,t){L.forEach((r,i)=>{r.v.y-=7*dt;r.p.addScaledVector(r.v,dt);o.position.copy(r.p);o.rotation.set(r.r+t*r.q,r.r*2+t*r.q*.7,0);o.scale.set(r.s,r.s*.7,r.s*.85);o.updateMatrix();m.setMatrixAt(i,o.matrix)});m.instanceMatrix.needsUpdate=true}}})();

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
export function begin(){X.clear?.();if(W.step)return false;if(!pl.sol()){X.say('Only Solstice is strong enough for that');return false}if(X.G.step!=='rest'){X.say('Finish what you are doing first');return false}
  world??=makeWorld();if(!hero){hero=makeHero();hero.g.visible=false}F.clear();camera.far=9500;camera.updateProjectionMatrix();W.step='fall';W.t=0;W.power=0;W.k=0;W.rocks=[];W.raise=0;W.cores=Array.from({length:5},(_,i)=>anchor(i));F.extra.push(...W.cores);share.heat.value=0;X.G.step='worlds';P.nova=0;P.full=full;X.shout('WORLDFALL');X.say('Another Earth is falling towards yours',5);play('stomp',null,1.2);play('alarm');return true}
export function stop(){if(!W.step)return;const wasCut=W.step==='cut';W.step='';calm();fade(0);if(world)world.g.visible=false;for(const k of W.cores){k.gone=true;scene.remove(k.g);k.tether.hide()}W.cores=[];F.extra.length=0;for(const r of W.rocks||[])scene.remove(r.m);W.rocks=[];dark();P.full=null;P.cut=false;hero&&(hero.g.visible=false);if(fov){camera.fov=fov;fov=0}camera.updateProjectionMatrix();film.free();camera.far=4000;camera.updateProjectionMatrix();document.body.classList.remove('cut');if(wasCut)P.frozen=false}
export const left=()=>W.step==='fall'?Math.max(0,TIME-W.t):0;
const high=()=>P.head.y>HQ.y+45;
function full(){if(W.step!=='fall')return;if(W.power<100){play('tick',null,.5);X.say('Break all five anchors to reach full power',2.5);return}if(!high()){X.say('Fly up above the tower first',2.5);return}cut0()}
const rockG=new T.IcosahedronGeometry(1.6,0);
// called every moment while you play. Gives back what to do and where
export function tick(dt){W.t+=dt;const n=W.cores.filter(c=>!c.gone).length;W.k=cl(W.t/TIME,0,1);const e=W.k*W.k*(3-2*W.k),near=HQ.y+420;P.nova=W.power;
  mood(cl(W.t/6,0,1)*(.45+.55*W.k));put(0,lerp(HQ.y+4300,near,e),lerp(-5200,-260,e),cl(W.t/4,0,1));world.g.rotation.y=W.t*.006;world.m.uniforms.crack.value=.15+W.k;share.t.value=time.value;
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
let hero=null,fov=0;
function makeHero(){const g=new T.Group(),h=HERO.sol,u={gl:{value:0},t:share.t},suit=new T.MeshPhysicalMaterial({color:0xffffff,roughness:.5,metalness:.05,clearcoat:.25,clearcoatRoughness:.4,envMapIntensity:1.5});
  // the suit is drawn from how far along each limb a point is, so the edges stay sharp in every pose
  suit.onBeforeCompile=s=>{Object.assign(s.uniforms,u);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 color;varying vec3 vP,vO;varying vec3 vC;').replace('#include <begin_vertex>','#include <begin_vertex>\nvP=position;vO=normal;vC=color.rgb;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vP,vO,vC;uniform float gl,t;float eM,eG;float ln(float d,float w){return 1.-smoothstep(w,w+.004,abs(d));}')
    .replace('#include <color_fragment>',`vec3 P=vP;float ax=abs(P.x),A=vC.r,G=vC.g,hd=step(.6,P.y)*step(ax,.13)*step(A,.05);vec3 W=vec3(.86,.83,.78),O=vec3(.8,.19,.055),K=vec3(.035,.036,.045),Au=vec3(.95,.56,.2);vec3 c=W;eM=0.;eG=0.;
      float body=(1.-step(.03,A))*(1.-step(.01,G))*(1.-hd),side=smoothstep(.0,.004,ax-(.1+.075*smoothstep(-.05,.42,P.y)-.02*smoothstep(.0,.12,abs(P.y-.02))))*step(P.y,.4);
      side*=smoothstep(-.036,-.034,P.y);c=mix(c,K,body*side);float ab=body*(1.-side)*step(P.y,.27)*step(.04,P.y)*step(0.,P.z);c=mix(c,K*2.4,ab*max(ln(P.y-.1,.0016),max(ln(P.y-.165,.0016),ln(P.x,.0016))));
      float ch=body*step(0.,P.z);float yk=P.y-(.29+ax*.55);c=mix(c,O,body*smoothstep(0.,.003,yk)*step(.2,P.y));c=mix(c,Au,body*ln(yk,.005)*step(.2,P.y));eM=max(eM,body*ln(yk,.005)*step(.2,P.y));
      float be=body*(1.-smoothstep(.022,.025,abs(P.y+.012)));c=mix(c,Au*.8,be);eM=max(eM,be);
      vec2 q=vec2(P.x,P.y-.36);float r=length(q),an=atan(q.x,q.y),ray=step(.5,fract(an/6.28318*12.))*step(.034,r)*step(r,.05);float sun=ch*max(1.-smoothstep(.026,.029,r),ray*(1.-smoothstep(.048,.05,r)));c=mix(c,vec3(1.,.8,.5),sun);eG=sun;
      c=mix(c,O,step(.03,A)*step(A,.2));c=mix(c,Au,ln(A-.2,.006)*step(.03,A));c=mix(c,K,step(.2,A)*step(A,.28));c=mix(c,O,smoothstep(.6,.604,A));c=mix(c,Au,ln(A-.6,.012));eM=max(eM,max(ln(A-.6,.012),ln(A-.2,.006)*step(.03,A)));c=mix(c,K,smoothstep(.83,.835,A)*.75);
      float in_=step(.01,G)*step(G,.6)*smoothstep(.0,.01,.045+G*.09-ax)*step(G,.42);c=mix(c,K*2.,ln(G-.4,.0022));c=mix(c,K,step(.34,G)*step(G,.4)*.92);c=mix(c,O,smoothstep(.6,.604,G));c=mix(c,Au,ln(G-.6,.007)*step(.01,G));eM=max(eM,ln(G-.6,.007)*step(.01,G));
      c=mix(c,K,step(.555,P.y)*step(P.y,.665)*step(ax,.09)*step(A,.05));
      float vz=hd*step(.02,P.z)*smoothstep(.0,.003,.026+.012*smoothstep(0.,.08,ax)-abs(P.y-.775-ax*.12));c=mix(c,O,hd*smoothstep(0.,.003,.017-ax)*step(.8,P.y));c=mix(c,vec3(.5,.2,.04),vz);eM=max(eM,vz);eG=max(eG,vz*.22);
      c*=mix(.28,1.,vC.b*vC.b);diffuseColor.rgb=c;`)
    .replace('#include <roughnessmap_fragment>','float roughnessFactor=roughness;float wv=sin(vP.x*1700.)*sin(vP.y*1700.);roughnessFactor=mix(roughnessFactor+.12*wv,.2,eM);').replace('#include <metalnessmap_fragment>','float metalnessFactor=mix(metalness,.95,eM);')
    .replace('#include <opaque_fragment>',`{vec3 V_=normalize(vViewPosition),U=normalize((viewMatrix*vec4(0.,1.,.25,0.)).xyz);float f=pow(1.-max(0.,dot(normal,V_)),2.6);float fall=smoothstep(-1.3,1.2,vP.y);outgoingLight+=diffuseColor.rgb*vec3(3.,1.75,.85)*gl*max(0.,dot(normal,U)*.7+.3)*fall*fall*vC.b;outgoingLight+=vec3(1.,.58,.24)*f*gl*(.25+.75*fall)*1.1;outgoingLight+=vec3(1.,.55,.2)*eG*(1.4+gl*5.);}
      #include <opaque_fragment>`)};
  const pose={};new GLTFLoader().loadAsync('./maps/solstice.glb').then(q=>q.scene.traverse(o=>{if(!o.isMesh)return;const n=o.name.startsWith('push')||o.parent?.name==='push'?'push':'calm',m=new T.Mesh(o.geometry,suit);m.frustumCulled=false;pose[n]=m;g.add(m)})).catch(e=>console.warn(e));
  // a ring like the sun's edge behind the shoulders, and two long scarves
  const gold=new T.MeshStandardMaterial({color:0xf0a04a,metalness:.9,roughness:.25,emissive:0xff7a2a,emissiveIntensity:.5}),ring=new T.Group();ring.add(new T.Mesh(new T.TorusGeometry(.3,.011,10,72),gold));for(let i=0;i<24;i++){const w=i/24*Math.PI*2,m=new T.Mesh(new T.ConeGeometry(.011,i%2?.05:.1,6),gold);m.position.set(Math.cos(w)*(i%2?.335:.36),Math.sin(w)*(i%2?.335:.36),0);m.rotation.z=w-Math.PI/2;ring.add(m)}ring.position.set(0,.47,-.17);g.add(ring);
  const NX=10,NY=44,tails=[-1,1].map(()=>{const q=new T.PlaneGeometry(1,1,NX,NY),m=new T.Mesh(q,new T.MeshPhysicalMaterial({color:h.trim,roughness:.75,sheen:1,sheenColor:new T.Color(1,.5,.25),sheenRoughness:.4,side:T.DoubleSide}));m.frustumCulled=false;g.add(m);return m});
  const glow=[[-.235,1.2,.13],[.195,1.21,.15]].map(p=>{const m=new T.Mesh(ball(.05,16,12),new T.MeshBasicMaterial({color:new T.Color(7,4.4,2.2),fog:false}));m.position.set(...p);g.add(m);return m});
  scene.add(g);return{g,glow,u,ring,gold,pose(n){for(const k in pose)pose[k].visible=k===n},wave(t,lift=0){tails.forEach((m,k)=>{const s=k?1:-1,p=m.geometry.attributes.position;for(let j=0;j<=NY;j++){const v=j/NY,L=2.5*v,sw=Math.sin(t*2.1-v*5.5+k*1.9)*.26*v+Math.sin(t*4.7-v*12+k)*.06*v,bk=.17+L*(.42+.12*Math.sin(t*1.3+k))-lift*v*.2;for(let i=0;i<=NX;i++){const x=i/NX-.5,fold=Math.sin(x*15+v*5+t*1.2)*.02*(.3+v)+Math.cos(x*Math.PI)*.045;p.setXYZ(j*(NX+1)+i,s*.12+sw+s*v*.3+x*(.12+.12*v)*(1-.35*v*v*v),.47-L*.72+Math.sin(t*3-v*8+k*2)*.09*v+fold*.6,-bk-fold)}}p.needsUpdate=true;m.geometry.computeVertexNormals()})}}}
const seg=[3.6,3.2,3,3.8,5,3.8,5.4],total=seg.reduce((s,v)=>s+v,0),pos=V(),aimAt=V(),was=V(),hp=V();
function cut0(){W.step='cut';W.c=0;W.shot=-1;W.white=0;hero??=makeHero();makeLight();if(!inVR()){fov=camera.fov;camera.fov=50;camera.updateProjectionMatrix()}rocks.live=0;F.clear();F.extra.length=0;for(const r of W.rocks)scene.remove(r.m);W.rocks=[];for(const h of P.hands)pl.drop(h);P.flip=null;P.vel.set(0,0,0);P.frozen=true;P.cut=true;P.full=null;hp.set(PITCH/2,HQ.y+95,PITCH*.5);X.G.goal=X.G.skip='';X.point(null);document.body.classList.add('cut');X.G.msgT=0}
const near=()=>hp.y+430,S=(t,p,q)=>{const k=cl((t-p)/(q-p),0,1);return k*k*(3-2*k)};
function shot(i,u,t){const g=hero.g;switch(i){
  case 0:pos.set(hp.x+2.2-u*.5,hp.y-1.55+u*.2,hp.z+3.7-u*.9);aimAt.set(hp.x-.25,hp.y+.72,hp.z);break;                                                    // close: you, and the world above you
  case 1:pos.set(hp.x+430-u*30,hp.y+48,hp.z+700-u*45);aimAt.set(hp.x-30,hp.y+128,hp.z-60);break;                                                        // far off: the light goes up
  case 2:pos.set(hp.x+190-u*34,near()-215,hp.z+270-u*36);aimAt.set(hp.x-10,near()-62,hp.z);break;                                                          // under the other city, where it hits
  case 3:pos.set(hp.x-1.9+u*.7,hp.y-.5+u*.5,hp.z+3.9-u*1.0);aimAt.set(hp.x+.1,hp.y+.8,hp.z);break;                                                       // inside the light
  case 4:pos.set(SKY.x-1500+u*300,SKY.y+260,SKY.z+2700+u*1300);aimAt.set(SKY.x+120,SKY.y+60+420*u,SKY.z);break;                                                // from space
  case 5:pos.set(PITCH/2,2.4,PITCH*2.3-u*5);aimAt.set(PITCH/2,HQ.y*.8+u*60,PITCH*.4);break;                                                                // from the street
  default:pos.set(hp.x-3.4+u*1.5,hp.y+.7+u*.4,hp.z+4.6+u*2.2);aimAt.set(hp.x+.2,hp.y+.45,hp.z)}}                                                         // and quiet
export function cut(dt){if(W.step!=='cut')return;if(!X.playing())return;P.frozen=true;W.c+=dt;let i=0,s=W.c;while(i<6&&s>seg[i])s-=seg[i++];const u=cl(s/seg[i],0,1),t=W.c,fresh=i!==W.shot;W.shot=i;hero.g.visible=true;hero.wave(t,i===6?1:0);hero.pose(i===6?'calm':'push');hero.u.gl.value=i===0?.1+u*.6:i===3?.6:i===6?.3*(1-u):.8;hero.gold.emissiveIntensity=i===6?.4:.6+hero.u.gl.value*2.2;hero.ring.rotation.z=t*.35;for(const o of hero.glow)o.visible=i!==6;
  shot(i,u,t);if(fresh){pl.place(V(pos.x,0,pos.z),Math.atan2(-(aimAt.x-pos.x),-(aimAt.z-pos.z)));was.copy(pos);rig.updateMatrixWorld(true);camera.getWorldPosition(a);rig.position.y+=pos.y-a.y}
  else{if(inVR())rig.position.add(a.copy(pos).sub(was));else{rig.position.x=pos.x;rig.position.z=pos.z;rig.position.y=pos.y-P.size}was.copy(pos)}
  if(!inVR()){a.copy(aimAt).sub(pos);P.yaw=Math.atan2(-a.x,-a.z);P.pitch=Math.atan2(a.y,Math.hypot(a.x,a.z));rig.position.y=pos.y-P.size}
  const g=hero.g,m=world.m.uniforms;share.t.value=time.value;m.crack.value=.95;g.position.copy(hp);g.rotation.set(0,i===6?.35:i===3?-.5:-.25,0);
  const hands=b.set(-.02,1.27,.15).applyEuler(g.rotation).add(hp).clone(),fire=i>0&&i<6;dark();for(const o of hero.glow)o.scale.setScalar(.7+u*(i?0:1.1)+.12*Math.sin(t*30));
  let push=0;if(i===2)push=u*u*60;if(i===5)push=60+S(u,.05,1)*S(u,.05,1)*5200;const bot=near()-(i===1?u*22:22*(i>1))+push;
  if(i<6){mood(1-(i===5?S(u,.35,1)*.55:0));put(hp.x,bot,hp.z-(i===5?push*.55:0),i===5?1-S(u,.8,1):1);share.heat.value=fire?i===1?S(u,.25,.5)*.9:1:0;share.glowAt.value.set(hp.x,bot-40,world.g.position.z)}
  if(i===0||i===3||i===6){aura.position.set(hp.x,hp.y+.35,hp.z);aura.scale.set(1.15,1.95,1.15).multiplyScalar(1+.05*Math.sin(t*4));show(aura,i===0?.12+u*.6:i===3?.3:.35*(1-u),t)}
  if(i===3){world.g.visible=false;storm.position.copy(P.head);show(storm,1,t);if(Math.random()<dt*50){c.set(rnd(-1,1),rnd(-1,1),rnd(-1,1)).setLength(rnd(1.5,5)).add(hp);fx.trail(c,[1,.85,.55],rnd(.02,.06),.6)}}
  if(i===4)space(u,t);
  if(fire&&i!==4){a.set(hp.x,bot-60,hp.z-(i===5?push*.55:0));if(i===3)a.copy(hands).setY(hands.y+34);if(i===1)a.lerpVectors(hands,a.clone(),S(u,.02,.26));impact.copy(a);shine(hands.clone(),impact,i===3?.42:i===1?7+u*4:i===2?13:10+u*6,(.9+.1*Math.sin(t*41))*(i===3?.8:1),t,i===3?.6:1);P.shake=i===3?.1:.22;
    if(i!==3&&(i>1||u>.26)){show(flare,(i===5?.8*(1-u):.7)+.08*Math.sin(t*27),t);flare.position.copy(impact);flare.quaternion.copy(camera.getWorldQuaternion(new T.Quaternion()));flare.scale.setScalar(i===2?330:420);if(Math.random()<dt*26)fx.sparks(impact,5,[1,.6,.25],90,2.4);if(i===2&&Math.random()<dt*14)fx.smoke(c.copy(impact).add(a.set(rnd(-60,60),rnd(-6,20),rnd(-60,60))),1,26,2.6)}
    if(i===2){if(fresh){rocks.go(impact)}rocks.m.visible=true;rocks.tick(dt,t)}}
  if(i===0){P.shake=.12+u*.2;if(Math.random()<dt*70){c.set(rnd(-1,1),rnd(-1,1),rnd(-1,1)).setLength(rnd(.6,2.6)).add(hands);fx.trail(c,[1,.62,.28],rnd(.015,.05),.4)}if(Math.random()<dt*9)fx.flash(hands,0xffb070,.5+u*1.3,.2)}
  if(fresh){if(i===0){X.shout('FULL POWER');play('sink',null,1);play('alarm',null,.4)}if(i===1){play('nova',null,1.2);buzz(0,1,600);buzz(1,1,600);fx.flash(hands,0xffd9a0,60,.6)}if(i===2){play('boom',null,1.5);play('drop')}if(i===3){play('nova',null,1.2);play('soak');buzz(0,1,900);buzz(1,1,900)}if(i===4){play('drop',null,1);play('sink',null,.7)}if(i===5){play('nova',null,1);play('stomp',null,1)}
    if(i===6){calm();world.g.visible=false;for(const k of W.cores)k.gone=true;play('win');X.shout('TWO WORLDS SAVED');fx.ring(hp,0xffc890,60,1.6)}}
  if(i>0&&i<6&&i!==4&&Math.random()<dt*3){play('boom',null,.5);buzz(0,.6,150);buzz(1,.6,150)}
  // white when the light wins, a blink of black between the other shots
  const e=seg[i]-s;if(i===2&&e<.45)fade(1-e/.45,0xfff0d8);else if(i===3)fade(s<.7?1-s/.7:e<.5?1-e/.5:0,0xfff0d8);else if(i===4&&s<.6)fade(1-s/.6,0xfff0d8);else if(i===5&&e<.7)fade(1-e/.7,0xffffff);else if(i===6)fade(s<1.6?1-s/1.6:e<.5?1-e/.5:0,s<1.6?0xffffff:0);else fade(s<.16&&i!==1?1-s/.16:e<.12?1-e/.12:0);
  if(t>=total)end()}
export function end(){if(W.step!=='cut')return;const p=hp.clone();stop();pl.place(V(p.x,p.y-1.2,p.z),0);P.fly=true;P.ground=false;P.hp=P.max;P.light=100;P.nova=100;fade(0);X.won()}
