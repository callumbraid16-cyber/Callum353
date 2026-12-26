// The things every other file uses: the renderer, the scene, file loading and small helpers.
import * as T from 'three';
import {GLTFLoader} from 'loader';
export {T};
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),cl=(v,a,b)=>Math.min(b,Math.max(a,v)),lerp=(a,b,k)=>a+(b-a)*k,rnd=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a),pick=a=>a[Math.floor(Math.random()*a.length)];
export const $=id=>document.getElementById(id),wrap=a=>((a+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;
// the same random numbers for everyone who starts from the same seed
export const seeded=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
export const quest=/OculusBrowser|Quest|Pico/i.test(navigator.userAgent),touch=matchMedia('(pointer:coarse)').matches&&!quest,lite=quest||touch;
export const UP=V(0,1,0);

export const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(devicePixelRatio,lite?1.5:2));
renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.9;
renderer.xr.enabled=true;renderer.xr.setFoveation(.8);
if(!lite){renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap}
document.body.prepend(renderer.domElement);
export const scene=new T.Scene();scene.fog=new T.FogExp2(0x0b1013,.03);scene.background=new T.Color(0x0b1013);
export const camera=new T.PerspectiveCamera(74,1,.05,260),rig=new T.Group();rig.add(camera);scene.add(rig);
export const resize=()=>{if(renderer.xr.isPresenting)return;renderer.setSize(innerWidth,innerHeight);camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix()};addEventListener('resize',resize);resize();
export const inVR=()=>renderer.xr.isPresenting;

/* layers: 0 everything, 3 only seen through a night vision lens, 4 only seen by the cameras' own picture and mirrors (your own body).
   Never use 1 or 2: in VR three.js shows those to your left and your right eye */
export const L_NIGHT=3,L_SELF=4;

/* light that reaches everything a little (amb), the lamps baked in Blender (uLight), and how much a night vision lens adds (uNV) */
export const U={amb:{value:new T.Color(0x0a0e12)},light:{value:1},nv:{value:0},time:{value:0},gust:{value:.3},beamP:{value:V()},beamD:{value:V(0,0,-1)},beamK:{value:0},noise:{value:null},roof:{value:null},rain:{value:0},flash:{value:0},grime:{value:1},bncP:{value:V()},bncK:{value:new T.Color(0)}};
/* one small picture of random blotches that tiles for ever: dirt, wear, clouds and the moon all come from it */
{const N=256,d=new Uint8Array(N*N*4),r=seeded(5),lay=(f)=>{const g=new Float32Array(f*f).map(()=>r());return(x,y)=>{const a=x/N*f,b=y/N*f,i=a|0,j=b|0;let u=a-i,v=b-j;u=u*u*(3-2*u);v=v*v*(3-2*v);const q=(m,n)=>g[(n%f)*f+m%f];return(q(i,j)*(1-u)+q(i+1,j)*u)*(1-v)+(q(i,j+1)*(1-u)+q(i+1,j+1)*u)*v}},sum=(a,k)=>{const L=a.map(lay);let t=0;for(let i=0;i<L.length;i++)t+=k**i;return(x,y)=>{let s=0;for(let i=0;i<L.length;i++)s+=L[i](x,y)*k**i;return s/t}},A=sum([5,11,23,47,101],.55),B=sum([32,64,128,256],.8),C=sum([9,19,41,83],.6);
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){const i=(y*N+x)*4,w=v=>cl((v-.5)*1.7+.5,0,1)*255;d[i]=w(A(x,y));d[i+1]=w(B(x,y));d[i+2]=w(C(x,y));d[i+3]=255}
 const t=U.noise.value=new T.DataTexture(d,N,N);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=lite?1:4;t.needsUpdate=true;const z=U.roof.value=new T.DataTexture(new Float32Array(1),1,1,T.RedFormat,T.FloatType);z.needsUpdate=true}
export function lit(m,{baked=false,glow=0,near=true,sway=0,wet=false,meet=null}={}){
  if(m.userData.lit)return m;m.userData.lit=true;const own={value:glow};m.userData.glow=own;
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,{uAmb:U.amb,uBp:U.bncP,uBk:U.bncK,uLight:U.light,uNV:U.nv,uGlow:own});if(baked)Object.assign(s.uniforms,{uNz:U.noise,uRoof:U.roof,uRain:U.rain,uFl:U.flash,uT:U.time,uGr:U.grime});
    if(baked)s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec3 _light;varying vec3 vL;').replace('#include <begin_vertex>','#include <begin_vertex>\nvL=_light*_light*6.;');
    // trees lean in the wind, and their leaves shiver
    if(sway){s.uniforms.uT=U.time;s.uniforms.uGust=U.gust;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform float uT,uGust;').replace('#include <begin_vertex>',`#include <begin_vertex>
      #ifdef USE_INSTANCING
      float wp=instanceMatrix[3].x*.21+instanceMatrix[3].z*.17,wh=min(transformed.y*transformed.y,400.)*.00022*(.4+1.6*uGust);transformed.x+=wh*sin(uT*.9+wp);transformed.z+=wh*cos(uT*.7+wp*1.3);
      ${sway>1?'transformed+=(.012+.05*uGust)*vec3(sin(uT*2.3+position.y*2.1+wp),sin(uT*3.1+position.x*2.7)*.6,cos(uT*2.7+position.z*2.3));':''}
      #endif`)}
    // where grass meets rock: each one shows a little of the other near the edge, in blotches, so there is no straight line
    if(meet){s.uniforms.uOther={value:meet.map};s.uniforms.uSide={value:meet.side};s.uniforms.uTint={value:meet.tint};s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float edge;varying float vE;').replace('#include <begin_vertex>','#include <begin_vertex>\nvE=edge;');
      s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 uTint;uniform sampler2D uOther;uniform float uSide;varying float vE;').replace('#include <map_fragment>',`#include <map_fragment>
        vec3 eN=abs(cross(dFdx(vW),dFdy(vW)));vec2 eU=(eN.y>max(eN.x,eN.z)?vW.xz:(eN.x>eN.z?vW.zy:vW.xy))*.3;vec3 eC=texture2D(uOther,eU).rgb;float eK=texture2D(uNz,vW.xz*.19+vW.y*.13).b*.6+texture2D(uNz,vW.xz*.9+vW.y*.5).g*.4;
        eK=smoothstep(.36,.64,vE+uSide*(eK-.5)*2.6*vE);diffuseColor.rgb=diffuse*mix(sampledDiffuseColor.rgb,eC*uTint/max(vColor.rgb,.04),eK);`)}
    // puddles: dark, flat and shiny, on anything that faces up
    if(baked)s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW;').replace('#include <project_vertex>','vW=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 uAmb,uBp,uBk;uniform float uLight,uNV,uGlow;'+(baked?'varying vec3 vL,vW;uniform sampler2D uNz,uRoof;uniform float uRain,uFl,uT,uGr;':''))
      .replace('#include <lights_fragment_end>',baked?'#include <lights_fragment_end>':'#include <lights_fragment_end>\nfloat nearK='+(near?'mix(.035,1.,smoothstep(.45,1.7,length(vViewPosition)))':'mix(.1,1.,smoothstep(.3,3.2,length(vViewPosition)))')+';reflectedLight.directDiffuse*=nearK;reflectedLight.directSpecular*=nearK;')
      .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
        vec3 upV=normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz);float hemiK=.6+.4*dot(normal,upV);
        // your torch lights the wall, and the wall lights the room
        vec3 bnV=(viewMatrix*vec4(uBp,1.)).xyz+vViewPosition;float bnD=dot(bnV,bnV);vec3 bnc=uBk*(.35+.65*max(0.,dot(normal,bnV/sqrt(bnD+.001))))/(1.+bnD*.55);
        totalEmissiveRadiance+=diffuseColor.rgb*(uAmb*hemiK${baked?'':'*2.6'}+uGlow+bnc+uNV*(.35+.65*max(0.,normal.z))${baked?'+vL*uLight':''});`);
    if(baked){
      // nothing real is one even colour: big stains, streaks down walls, grit up close, and rain where there is no roof
      const M_='#include <normal_fragment_maps>',O_='#include <opaque_fragment>';
      s.fragmentShader=s.fragmentShader.replace(M_,M_+`
        vec3 gN=inverseTransformDirection(nonPerturbedNormal,viewMatrix),aN=abs(gN);vec2 gU=aN.y>.6?vW.xz:(aN.x>aN.z?vW.zy:vW.xy);
        vec3 g1=texture2D(uNz,gU*.071).rgb,g2=${lite?'g1.gbr':'texture2D(uNz,gU*.43).rgb'};float wallK=1.-smoothstep(.3,.7,aN.y);
        diffuseColor.rgb*=.62+.5*g1.r+.27*g2.b;roughnessFactor=clamp(roughnessFactor*(.72+.55*g2.r),.09,1.);
        float open_=uRain*smoothstep(-.5,-.12,vW.y-texture2D(uRoof,vW.xz/128.+.5).r),soak=open_*(1.-wallK*.75);
        diffuseColor.rgb*=1.-.24*soak;roughnessFactor=mix(roughnessFactor,max(.1,roughnessFactor*.42),soak);
        ${lite?'':`float run=texture2D(uNz,vec2(gU.x*.47,gU.y*.03)).g;diffuseColor.rgb*=1.-wallK*.42*smoothstep(.5,.78,run)*(.4+g1.b)*uGr;
        float dn=1.-smoothstep(1.2,5.5,length(vViewPosition));if(dn>0.){float gr=texture2D(uNz,gU*3.1).g*.65+texture2D(uNz,gU*9.7).g*.35;diffuseColor.rgb*=1.+(gr-.5)*.5*dn;
          vec3 px=dFdx(-vViewPosition),py=dFdy(-vViewPosition),R1=cross(py,normal),R2=cross(normal,px);float dt_=dot(px,R1);vec3 gd=sign(dt_)*(dFdx(gr)*R1+dFdy(gr)*R2);normal=normalize(abs(dt_)*normal-gd*.0045*dn);}`}
        ${wet&&!lite?`if(pool*open_>.01){vec3 rp=vec3(0.);for(int i=0;i<2;i++){vec2 rq=vW.xz*(3.1+float(i)*1.7)+float(i)*5.3,rc=floor(rq);float ra=fract(uT*1.3+wh_(rc)*7.),rn=floor(uT*1.3+wh_(rc)*7.);vec2 ro=rq-rc-.3-.4*vec2(wh_(rc+rn),wh_(rc+rn+9.));float rl=length(ro),rw=rl-ra*.42;rp.xz+=ro/max(rl,.01)*sin(rw*48.)*smoothstep(.075,.0,abs(rw))*(1.-ra);}normal=normalize(normal+(viewMatrix*vec4(rp*.42*pool*open_,0.)).xyz);}`:''}`)
      .replace(O_,`{${lite?'':'vec3 gR=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);'}float fr=pow(1.-max(0.,dot(normal,normalize(vViewPosition))),4.),gls=1.-roughnessFactor;outgoingLight+=(vL*uLight*${lite?'.24':'(.1+.34*texture2D(uNz,gR.xz/(abs(gR.y)+.25)*.09).r)'}+uAmb*1.2+vec3(.12,.14,.18)*uFl*step(.001,uRain))*(.04+fr)*gls*gls*mix(vec3(1.),diffuseColor.rgb,metalnessFactor);}\n`+O_)}
    if(wet)s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
      float wh_(vec2 p){p=fract(p*vec2(.1031,.1137));p+=dot(p,p.yx+33.3);return fract((p.x+p.y)*p.x);}float wn_(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(wh_(i),wh_(i+vec2(1,0)),f.x),mix(wh_(i+vec2(0,1)),wh_(i+1.),f.x),f.y);}`)
      .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
      float flatK=smoothstep(.93,.99,dot(nonPerturbedNormal,normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz))),wetN=wn_(vW.xz*.42)*.72+wn_(vW.xz*1.9)*.28,damp=flatK*smoothstep(.44,.6,wetN),pool=flatK*smoothstep(.6,.655,wetN);
      normal=normalize(mix(normal,nonPerturbedNormal,pool));roughnessFactor=mix(mix(roughnessFactor,roughnessFactor*.6,damp),.13,pool);diffuseColor.rgb*=1.-.25*damp-.3*pool;`);
    if(wet&&baked)s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`outgoingLight+=vL*uLight*pool*${(.12*wet).toFixed(3)}*pow(1.-max(0.,dot(normal,normalize(vViewPosition))),3.);\n#include <opaque_fragment>`)};
  m.customProgramCacheKey=()=>'lit'+baked+near+sway+wet+!!meet;return m}

const loader=new GLTFLoader(),files=new Map();export const load=f=>{if(!files.has(f))files.set(f,loader.loadAsync(f));return files.get(f)};
export const forget=f=>files.delete(f);

// a flat picture you can draw on: screens, boards and signs
export function screen(w,h,px=512,{bright=1}={}){const c=document.createElement('canvas');c.width=px;c.height=Math.round(px*h/w);const g=c.getContext('2d'),t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;
  const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,color:new T.Color(bright,bright,bright),toneMapped:false,fog:false}));return{c,g,t,m,w:c.width,h:c.height,draw(f){f(g,c.width,c.height);t.needsUpdate=true}}}
export const place=(o,s,y=0)=>{o.position.set(s.p[0],s.p[1]+y,s.p[2]);o.rotation.set(0,s.a+Math.PI,0);return o};
const dot=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),r=g.createRadialGradient(32,32,0,32,32,32);r.addColorStop(0,'#fff');r.addColorStop(.25,'rgba(255,255,255,.5)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,64,64);return new T.CanvasTexture(c)})();
export const glowDot=(col,s)=>{const m=new T.Sprite(new T.SpriteMaterial({map:dot,color:col,transparent:true,blending:T.AdditiveBlending,depthWrite:false,fog:false}));m.scale.setScalar(s);return m};
export {dot};
