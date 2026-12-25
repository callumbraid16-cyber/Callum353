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
export const U={amb:{value:new T.Color(0x0a0e12)},light:{value:1},nv:{value:0},time:{value:0},gust:{value:.3},beamP:{value:V()},beamD:{value:V(0,0,-1)},beamK:{value:0}};
export function lit(m,{baked=false,glow=0,near=true,sway=0,wet=false}={}){
  if(m.userData.lit)return m;m.userData.lit=true;const own={value:glow};m.userData.glow=own;
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,{uAmb:U.amb,uLight:U.light,uNV:U.nv,uGlow:own});
    if(baked)s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec3 _light;varying vec3 vL;').replace('#include <begin_vertex>','#include <begin_vertex>\nvL=_light*_light*6.;');
    // trees lean in the wind, and their leaves shiver
    if(sway){s.uniforms.uT=U.time;s.uniforms.uGust=U.gust;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform float uT,uGust;').replace('#include <begin_vertex>',`#include <begin_vertex>
      #ifdef USE_INSTANCING
      float wp=instanceMatrix[3].x*.21+instanceMatrix[3].z*.17,wh=min(transformed.y*transformed.y,400.)*.00022*(.4+1.6*uGust);transformed.x+=wh*sin(uT*.9+wp);transformed.z+=wh*cos(uT*.7+wp*1.3);
      ${sway>1?'transformed+=(.012+.05*uGust)*vec3(sin(uT*2.3+position.y*2.1+wp),sin(uT*3.1+position.x*2.7)*.6,cos(uT*2.7+position.z*2.3));':''}
      #endif`)}
    // puddles: dark, flat and shiny, on anything that faces up
    if(wet)s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW;').replace('#include <project_vertex>','vW=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 uAmb;uniform float uLight,uNV,uGlow;'+(baked?'varying vec3 vL;':''))
      .replace('#include <lights_fragment_end>',baked?'#include <lights_fragment_end>':'#include <lights_fragment_end>\nfloat nearK='+(near?'mix(.035,1.,smoothstep(.45,1.7,length(vViewPosition)))':'mix(.1,1.,smoothstep(.3,3.2,length(vViewPosition)))')+';reflectedLight.directDiffuse*=nearK;reflectedLight.directSpecular*=nearK;')
      .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
        vec3 upV=normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz);float hemiK=.6+.4*dot(normal,upV);
        totalEmissiveRadiance+=diffuseColor.rgb*(uAmb*hemiK${baked?'':'*2.6'}+uGlow+uNV*(.35+.65*max(0.,normal.z))${baked?'+vL*uLight':''});`);
    if(wet)s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
      varying vec3 vW;float wh_(vec2 p){p=fract(p*vec2(.1031,.1137));p+=dot(p,p.yx+33.3);return fract((p.x+p.y)*p.x);}float wn_(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(wh_(i),wh_(i+vec2(1,0)),f.x),mix(wh_(i+vec2(0,1)),wh_(i+1.),f.x),f.y);}`)
      .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
      float flatK=smoothstep(.93,.99,dot(nonPerturbedNormal,normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz))),wetN=wn_(vW.xz*.42)*.72+wn_(vW.xz*1.9)*.28,damp=flatK*smoothstep(.44,.6,wetN),pool=flatK*smoothstep(.6,.655,wetN);
      normal=normalize(mix(normal,nonPerturbedNormal,pool));roughnessFactor=mix(mix(roughnessFactor,roughnessFactor*.6,damp),.13,pool);diffuseColor.rgb*=1.-.3*damp-.25*pool;`);
    if(wet&&baked)s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`outgoingLight+=vL*uLight*pool*${(.3*wet).toFixed(3)}*pow(1.-max(0.,dot(normal,normalize(vViewPosition))),3.);\n#include <opaque_fragment>`)};
  m.customProgramCacheKey=()=>'lit'+baked+near+sway+wet;return m}

const loader=new GLTFLoader(),files=new Map();export const load=f=>{if(!files.has(f))files.set(f,loader.loadAsync(f));return files.get(f)};
export const forget=f=>files.delete(f);

// a flat picture you can draw on: screens, boards and signs
export function screen(w,h,px=512,{bright=1}={}){const c=document.createElement('canvas');c.width=px;c.height=Math.round(px*h/w);const g=c.getContext('2d'),t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;
  const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,color:new T.Color(bright,bright,bright),toneMapped:false,fog:false}));return{c,g,t,m,w:c.width,h:c.height,draw(f){f(g,c.width,c.height);t.needsUpdate=true}}}
export const place=(o,s,y=0)=>{o.position.set(s.p[0],s.p[1]+y,s.p[2]);o.rotation.set(0,s.a+Math.PI,0);return o};
const dot=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),r=g.createRadialGradient(32,32,0,32,32,32);r.addColorStop(0,'#fff');r.addColorStop(.25,'rgba(255,255,255,.5)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,64,64);return new T.CanvasTexture(c)})();
export const glowDot=(col,s)=>{const m=new T.Sprite(new T.SpriteMaterial({map:dot,color:col,transparent:true,blending:T.AdditiveBlending,depthWrite:false,fog:false}));m.scale.setScalar(s);return m};
export {dot};
