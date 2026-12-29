// The things every other file uses: the renderer, the scene, file loading and small helpers.
import * as T from 'three';import {GLTFLoader} from 'loader';
export {T};
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),cl=(v,a,b)=>Math.min(b,Math.max(a,v)),lerp=(a,b,k)=>a+(b-a)*k,rnd=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a),pick=a=>a[Math.floor(Math.random()*a.length)];
export const $=id=>document.getElementById(id),wrap=a=>((a+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;
export const quest=/OculusBrowser|Quest|Pico/i.test(navigator.userAgent),touch=matchMedia('(pointer:coarse)').matches&&!quest,lite=quest||touch;
export const UP=V(0,1,0),L_SELF=4;

export const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(devicePixelRatio,lite?1.5:2));renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.25;
renderer.xr.enabled=true;renderer.xr.setFoveation(.8);document.body.prepend(renderer.domElement);
export const scene=new T.Scene();scene.fog=new T.FogExp2(0x05070a,.017);scene.background=new T.Color(0x05070a);
export const camera=new T.PerspectiveCamera(78,1,.04,120),rig=new T.Group();rig.add(camera);scene.add(rig);
export const resize=()=>{if(renderer.xr.isPresenting)return;renderer.setSize(innerWidth,innerHeight);camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix()};addEventListener('resize',resize);resize();
export const inVR=()=>renderer.xr.isPresenting;

/* the lamps baked in Blender. tint is what flickers, dims and turns red */
export const U={tint:{value:new T.Color(1,1,1)},range:6,hall:{value:1},pool:{value:[new T.Vector4(),new T.Vector4()]}};
/* things that move are lit by whatever light falls on the floor under them: m.userData.amb, filled in by lightAt() in world.js */
export function lit(m,{glow=0}={}){if(m.userData.lit)return m;m.userData.lit=true;const amb=m.userData.amb??={value:new T.Color(.12,.13,.15)},g=m.userData.glow={value:glow};
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,{uAmb:amb,uGlow:g});s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 uAmb;uniform float uGlow;')
    .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
      vec3 upV=normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz);float hk=.5+.5*dot(normal,upV);
      totalEmissiveRadiance+=diffuseColor.rgb*(uAmb*(.35+.75*hk)+uGlow);
      float rim=pow(1.-max(0.,dot(normal,normalize(vViewPosition))),3.);totalEmissiveRadiance+=uAmb*rim*hk*.12*(1.-roughnessFactor*.6);`)};
  m.customProgramCacheKey=()=>'lit';return m}

const loader=new GLTFLoader(),files=new Map();export const load=f=>{if(!files.has(f))files.set(f,loader.loadAsync(f));return files.get(f)};
// a flat picture you can draw on: screens, boards and signs
export function screen(w,h,px=512){const c=document.createElement('canvas');c.width=px;c.height=Math.round(px*h/w);const g=c.getContext('2d'),t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;
  const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,toneMapped:false,fog:false}));return{c,g,t,m,w:c.width,h:c.height,draw(f){f(g,c.width,c.height);t.needsUpdate=true}}}
const dot=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),r=g.createRadialGradient(32,32,0,32,32,32);r.addColorStop(0,'#fff');r.addColorStop(.25,'rgba(255,255,255,.42)');r.addColorStop(.6,'rgba(255,255,255,.1)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,64,64);return new T.CanvasTexture(c)})();
export const glowDot=(col,s,o=1)=>{const m=new T.Sprite(new T.SpriteMaterial({map:dot,color:col,transparent:true,opacity:o,blending:T.AdditiveBlending,depthWrite:false}));m.scale.setScalar(s);return m};
