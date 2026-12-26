// What every other file uses: the renderer, the sky, model building and small helpers.
import * as T from 'three';
import {mergeGeometries} from 'geo';
export {T,mergeGeometries};
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),cl=(v,a,b)=>Math.min(b,Math.max(a,v)),lerp=(a,b,k)=>a+(b-a)*k,rnd=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a),pick=a=>a[Math.floor(Math.random()*a.length)];
export const $=id=>document.getElementById(id),wrap=a=>((a+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI,ease=(k,dt)=>1-Math.exp(-k*dt);
export const seeded=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
export const quest=/OculusBrowser|Quest|Pico/i.test(navigator.userAgent),touch=matchMedia('(pointer:coarse)').matches&&!quest,lite=quest||touch;
export const UP=V(0,1,0);

export const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(devicePixelRatio,lite?1.5:2));
renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;
renderer.xr.enabled=true;renderer.xr.setReferenceSpaceType('local-floor');renderer.xr.setFoveation(1);
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.shadowMap.autoUpdate=false;   // the city never moves, so its shadow is drawn once
document.body.prepend(renderer.domElement);
export const HAZE=0xa9bdd6;
export const scene=new T.Scene();scene.fog=new T.FogExp2(HAZE,.00082);
export const camera=new T.PerspectiveCamera(78,1,.08,4000),rig=new T.Group(),body=new T.Group();rig.add(body);body.add(camera);   // body holds your size and your flips
scene.add(rig);
const resize=()=>{if(renderer.xr.isPresenting)return;renderer.setSize(innerWidth,innerHeight);camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix()};addEventListener('resize',resize);renderer.xr.addEventListener('sessionend',()=>setTimeout(resize,50));resize();
export const inVR=()=>renderer.xr.isPresenting;
export const time={value:0};

const loader=new T.TextureLoader();
export const pic=(f,{srgb=true,rep=true}={})=>{const t=loader.load('./tex/'+f+'.jpg');if(srgb)t.colorSpace=T.SRGBColorSpace;if(rep)t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=lite?4:8;return t};

/* the sky picture, and the light it gives: where the sun is in the picture is where the sunlight comes from */
export const SUN=V(.42,.74,.52).normalize();
let skyNow='',skyT=[];
export async function makeSky({name='sky',u=.592,el=.86,sun=0xfff0d8,power=3.4,env=1.5,bg=1.1,haze=HAZE,expo=1.05}={}){if(name===skyNow)return;skyNow=name;const[big,small]=await Promise.all([name,name+'_s'].map(f=>loader.loadAsync('./tex/'+f+'.jpg')));for(const t of skyT)t.dispose();
  for(const t of[big,small]){t.colorSpace=T.SRGBColorSpace;t.mapping=T.EquirectangularReflectionMapping}
  const pm=new T.PMREMGenerator(renderer);const rt=pm.fromEquirectangular(small);scene.environment=rt.texture;scene.environmentIntensity=env;scene.background=big;scene.backgroundIntensity=bg;pm.dispose();small.dispose();skyT=[big,rt];scene.fog.color.set(haze);renderer.toneMappingExposure=expo;
  const az=(u-.5)*2*Math.PI;SUN.set(Math.cos(az)*Math.cos(el),Math.sin(el),Math.sin(az)*Math.cos(el));
  if(sun_){sun_.color.set(sun);sun_.intensity=power;return}
  const s=new T.DirectionalLight(sun,power);s.position.copy(SUN).multiplyScalar(1100);scene.add(s,s.target);s.castShadow=true;const c=s.shadow.camera;c.left=c.bottom=-640;c.right=c.top=640;c.near=50;c.far=2400;s.shadow.mapSize.setScalar(4096);s.shadow.bias=-.0006;s.shadow.normalBias=.35;sun_=s}

// how much of the city gets shadows, in metres from the middle
export function sunSize(n){const s=sun_;if(!s)return;const c=s.shadow.camera;s.position.copy(SUN).multiplyScalar(n*1.72);c.left=c.bottom=-n;c.right=c.top=n;c.near=50;c.far=n*3.75;c.updateProjectionMatrix();s.shadow.bias=n>900?-.0004:-.0006;s.shadow.normalBias=n>900?.8:.35;renderer.shadowMap.needsUpdate=true}let sun_;

/* models are built from simple shapes, each with its own colour, melted into one mesh */
const _m=new T.Matrix4(),_q=new T.Quaternion(),_e=new T.Euler();
export function part(g,col,{p=[0,0,0],r=[0,0,0],s=[1,1,1],keep}={}){g=g.index?g.toNonIndexed():g.clone();for(const k of Object.keys(g.attributes))if(!['position','normal'].includes(k)&&!keep)g.deleteAttribute(k);
  g.applyMatrix4(_m.compose(V(...p),_q.setFromEuler(_e.set(...r)),V(...s)));const c=new T.Color(col),n=g.attributes.position.count,a=new Float32Array(n*3);for(let i=0;i<n;i++)a.set([c.r,c.g,c.b],i*3);g.setAttribute('color',new T.BufferAttribute(a,3));return g}
export function block(w,h,d,b=.08){b=Math.min(b,w/3,h/3,d/3);const s=new T.Shape(),x=w/2-b,y=h/2-b;s.moveTo(-x,-y);s.lineTo(x,-y);s.lineTo(x,y);s.lineTo(-x,y);s.closePath();
  const g=new T.ExtrudeGeometry(s,{depth:d-2*b,bevelThickness:b,bevelSize:b,bevelSegments:1,curveSegments:1});g.translate(0,0,-d/2+b);return g}
export const cyl=(a,b,h,n=14)=>new T.CylinderGeometry(a,b,h,n),ball=(r,a=16,b=12)=>new T.SphereGeometry(r,a,b),pill=(r,l,n=8)=>new T.CapsuleGeometry(r,l,3,n),hoop=(r,t,n=24)=>new T.TorusGeometry(r,t,8,n);
export const paintM=(o={})=>new T.MeshStandardMaterial({vertexColors:true,roughness:.42,metalness:.35,...o});
export const metal=paintM(),soft=paintM({roughness:.85,metalness:0});
export const melt=(parts,m=metal)=>new T.Mesh(mergeGeometries(parts),m);
export const glowM=(c,k=1)=>new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(k),toneMapped:false});

export const dot=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),r=g.createRadialGradient(32,32,0,32,32,32);r.addColorStop(0,'#fff');r.addColorStop(.25,'rgba(255,255,255,.5)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,64,64);return new T.CanvasTexture(c)})();
export function screen(w,h,px,o={}){const c=document.createElement('canvas');c.width=px;c.height=Math.round(px*h/w);const g=c.getContext('2d'),t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;
  const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,transparent:true,toneMapped:false,fog:false,...o}));return{c,g,t,m,w:c.width,h:c.height,draw(f){g.clearRect(0,0,c.width,c.height);f(g,c.width,c.height);t.needsUpdate=true}}}
