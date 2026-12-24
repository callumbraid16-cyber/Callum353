// Parked cars for the sandbox: each shape is drawn many times over, and far cars use a simpler one.
export function makeCars({T,lite}){
  const W0={};
  const PAINT=[0x9aa0a6,0x0c0d10,0xe2e3e4,0x12305e,0x7d1015,0x3a3f45,0xb9bec3,0x1d2a24,0x5b6b78,0xe8e8e6],C=h=>new T.Color(h);
  const WHITE=C(0xffffff);
  // the shapes come from cars.glb, modelled in Blender (tools/fort/cars.py): kind 0 hatchback, 1 van, 2 SUV, 3 saloon; detail 2 near, 1 near on phones, 0 and _-1 far.
  // each point's colour carries how rough (alpha, half) and metallic (alpha, over .5) it is
  const shapes={};W0.shape=o=>{const g=o.geometry,p=g.attributes.color,c=new Float32Array(p.count*4);for(let i=0;i<p.count;i++){for(let k=0;k<3;k++)c[i*4+k]=p.getComponent(i,k)**2;c[i*4+3]=/glass/.test(o.name)?c[i*4]>.5?.13:.6:p.getW(i)}const q=g.clone();q.setAttribute('color',new T.BufferAttribute(c,4));shapes[o.name]=q};
  const shape=(v,low)=>['paint','trim','glass'].map(k=>shapes[`car_${v}_${2-low}_${k}`]).filter(Boolean);
  const surf=m=>{m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(vColor.a>.5?(vColor.a-.5)*2.:vColor.a*2.,.04,1.);').replace('#include <metalnessmap_fragment>','float metalnessFactor=vColor.a>.5?1.:0.;')};m.customProgramCacheKey=()=>'cartrim';return m};
  const root=new T.Group(),mP=new T.MeshPhysicalMaterial({color:0xffffff,vertexColors:true,roughness:.42,metalness:.35,clearcoat:lite?0:1,clearcoatRoughness:.04}),mT=surf(new T.MeshStandardMaterial({vertexColors:true})),mG=new T.MeshStandardMaterial({vertexColors:true,roughness:.03,metalness:0,transparent:true,depthWrite:false}),mats=[mP,mT,mG],sets=[],m4=new T.Matrix4(),q=new T.Quaternion(),UP=new T.Vector3(0,1,0),one=new T.Vector3(1,1,1),last=new T.Vector3(1e9,0,0);let cars=[];
  const W=Object.assign(W0,{root,mats});
  W.build=L=>{cars=L.map(([x,y,z,r,c,v],i)=>({p:new T.Vector3(x,y,z),m:new T.Matrix4().compose(new T.Vector3(x,y,z),q.setFromAxisAngle(UP,r),one).clone(),c:C(PAINT[c%PAINT.length]),v:v===0&&i*7%19<7?3:v,k:v===1?0:(x>0)+(z>0)*2}));
    for(const v of[0,1,2,3])for(const low of lite?[1,2,3]:[0,1,2,3])for(const k of v===1||low<2?[-1]:[0,1,2,3]){const n=cars.filter(c=>c.v===v&&(k<0||c.k===k)).length;if(!n)continue;const g=shape(v,low),a=new T.InstancedMesh(g[0],mP,n),b=new T.InstancedMesh(g[1],mT,n),w=g[2]&&new T.InstancedMesh(g[2],mG,n);a.setColorAt(0,WHITE);if(w)w.instanceMatrix=a.instanceMatrix;for(const o of[a,b,w]){if(!o)continue;o.castShadow=o!==w;o.receiveShadow=true;o.frustumCulled=k>=0;o.count=0;root.add(o)}sets.push({v,low,k,a,b,w})}W.tick(new T.Vector3(),true)};
  // which cars are near enough for the good shape; only looked at again after a few steps
  W.tick=(p,force)=>{if(!force&&last.distanceToSquared(p)<6)return;last.copy(p);const tier=d=>lite?(d<11?1:d<34?2:3):d<9?0:d<30?1:d<65?2:3;for(const s of sets){let n=0;for(const c of cars){if(c.v!==s.v||s.k>=0&&c.k!==s.k||tier(c.p.distanceTo(p))!==s.low)continue;s.a.setMatrixAt(n,c.m);s.b.setMatrixAt(n,c.m);s.a.setColorAt(n++,c.c)}s.a.count=s.b.count=n;s.a.visible=s.b.visible=n>0;if(s.w){s.w.count=n;s.w.visible=n>0}if(s.k>=0&&n){s.a.computeBoundingSphere();s.b.boundingSphere=s.a.boundingSphere}s.a.instanceMatrix.needsUpdate=s.b.instanceMatrix.needsUpdate=s.a.instanceColor.needsUpdate=true}};
  return W}
