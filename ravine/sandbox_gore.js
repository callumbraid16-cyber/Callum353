// The sandbox's monkeys: one mesh with fur, muscle, bones and organs inside (tools/build_body.mjs), wounds that open it up, limbs that come off, and bodies that fall
export function makeGore({T,scene,lite,on}){
  const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),cl=(x,a,b)=>Math.max(a,Math.min(b,x)),NW=lite?9:16,W={ready:false,NW},uGore={value:1},uSafe={value:0},uIn={value:.17};let G=null,X=null;
  const HEAD=`uniform vec4 uW[${NW}],uA[${NW}];uniform float uGone[11],uGore,uSafe,uN,uIn;uniform vec3 uFur,uShirt,uPants;varying vec3 vB;varying float vK;varying float vCloth;flat varying float vSeg;float wetK=0.;bool hole=false;
float bh(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float bn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(bh(i),bh(i+vec3(1,0,0)),f.x),mix(bh(i+vec3(0,1,0)),bh(i+vec3(1,1,0)),f.x),f.y),mix(mix(bh(i+vec3(0,0,1)),bh(i+vec3(1,0,1)),f.x),mix(bh(i+vec3(0,1,1)),bh(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
  const BODY=`if(uGone[int(vSeg+.5)]>.5)hole=true;diffuseColor.a=1.;
{vec3 c=vColor.rgb;float outer=step(.9,vK),n1=bn(vB*46.),n2=bn(vB*130.),m=9.,soak=0.;
 for(int i=0;i<${NW};i++){float k=step(float(i)+.5,uN);vec4 w=uW[i],a=uA[i];float R=max(w.w,.004);vec3 d=vB-w.xyz;float t=clamp(dot(d,a.xyz),-a.w,a.w);d-=a.xyz*t;float D=length(d);if(k<.5||D>R*6.)continue;float q=D/R+(n1-.5)*.42+(n2-.5)*.16;m=min(m,q);
  vec3 r=d;r.y=d.y>0.?d.y*1.5:d.y*.33;soak=max(soak,1.-smoothstep(.9,2.3,length(r)/R+(n1-.5)*1.1+(d.y<0.?(bn(vec3(vB.x*60.,2.,vB.z*60.))-.5)*1.4:0.)));}
 vec3 bl=mix(vec3(.13,.005,.004),vec3(.045,.002,.002),n2);
 if(outer>.5){
  if(vCloth>1.5)c*=uPants*(.88+.24*step(.5,fract((vB.x+vB.y+vB.z)*260.)));else if(vCloth>.5)c*=uShirt*(.93+.12*bn(vB*300.));else{float st=bn(vec3(vB.x*330.,vB.y*70.,vB.z*330.));c*=uFur*(.6+.8*st);}
  if(uGore>.5&&uSafe>.5){c=mix(c,bl,soak*.95);c=mix(c,mix(vec3(.42,.03,.02),vec3(.75,.62,.42),step(.62,n1)*step(m,.6)),1.-smoothstep(.85,1.1,m));wetK=max(soak,1.-smoothstep(.9,1.2,m));}
  else if(uGore>.5){if(m<1.)hole=true;if(!gl_FrontFacing){c=mix(vec3(.55,.36,.16),vec3(.34,.03,.025),n1);wetK=1.;}else{float rim=1.-smoothstep(1.,1.13,m);c=mix(c,bl,soak*.95);c=mix(c,mix(vec3(.50,.10,.07),vec3(.62,.42,.20),n2*.8),rim*.9);wetK=max(soak,rim);}}
  else c=mix(c,vec3(.06,.03,.05),(1.-smoothstep(.6,1.5,m))*.6);
 }else if(vK>.1){if(uGore<.5)hole=true;float raw=1.-smoothstep(.0,.35,m-.7);
  if(vK>.65){if(m<.72)hole=true;c*=.8+.5*n2;c=mix(c,bl,smoothstep(.42,.8,n1)*.75);if(!gl_FrontFacing)c=vec3(.10,.008,.007)*(.6+.8*n1);wetK=1.;}
  else if(vK>.4){if(m<.34)hole=true;float s=smoothstep(.38,.72,bn(vB*70.+4.));c=mix(c,vec3(.24,.02,.012),s*.75);if(!gl_FrontFacing)c*=vec3(.5,.12,.1);wetK=.75;}
  else{c=mix(c,bl*1.6,smoothstep(.52,.8,n1)*.7);wetK=1.;}
 }
 diffuseColor.rgb*=c;}`;
  function mat(){const u={uW:{value:Array.from({length:NW},()=>new T.Vector4(0,-9,0,.001))},uA:{value:Array.from({length:NW},()=>new T.Vector4(0,1,0,0))},uGone:{value:new Array(11).fill(0)},uGore,uSafe,uIn,uN:{value:0},uFur:{value:new T.Color()},uShirt:{value:new T.Color()},uPants:{value:new T.Color()}},m=new T.MeshStandardMaterial({vertexColors:true,roughness:.95,side:T.DoubleSide});m.userData.u=u;
    m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 _seg;varying vec3 vB;varying float vK;varying float vCloth;flat varying float vSeg;').replace('#include <begin_vertex>','#include <begin_vertex>\nvB=position;vK=color.a;vCloth=_seg.y;vSeg=_seg.x;');
      s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\n'+HEAD).replace('#include <color_fragment>',BODY).replace('#include <emissivemap_fragment>','if(vK>.1&&vK<.9)totalEmissiveRadiance+=diffuseColor.rgb*uIn;').replace('#include <roughnessmap_fragment>','float roughnessFactor=vK<.1?.12:mix(roughness,.2,clamp(wetK,0.,1.));')
       .replace('#include <normal_fragment_maps>','{float hh=(vK>.9&&vCloth<.5?bn(vec3(vB.x*330.,vB.y*70.,vB.z*330.))*.0022:bn(vB*150.)*.0016*wetK);vec3 pX=dFdx(-vViewPosition),pY=dFdy(-vViewPosition),r1=cross(pY,normal),r2=cross(normal,pX);float dt_=dot(pX,r1);vec3 gg=sign(dt_)*(dFdx(hh)*r1+dFdy(hh)*r2);if(abs(dt_)>1e-12)normal=normalize(abs(dt_)*normal-gg);}').replace('#include <opaque_fragment>','if(hole)discard;\n#include <opaque_fragment>')};m.customProgramCacheKey=()=>'sbody';
    // its shadow loses the same limbs
    const d=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking});d.onBeforeCompile=s=>{s.uniforms.uGone=u.uGone;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 _seg;flat varying float vSeg;').replace('#include <begin_vertex>','#include <begin_vertex>\nvSeg=_seg.x;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float uGone[11];flat varying float vSeg;').replace('void main() {','void main() {\nif(uGone[int(vSeg+.5)]>.5)discard;')};d.customProgramCacheKey=()=>'sbodyD';return{m,d,u}}
  const src=[],BS=new T.Sphere(V(0,.7,0),1.5);let SG=null;
  // [near or far][inside showing or not]: shared by every body, so the graphics chip holds each one once
  const shared=()=>SG??=[src.at(-1),src[0]].map(q=>[false,true].map(all=>{const g=new T.BufferGeometry();for(const k in q.m.geometry.attributes)g.setAttribute(k,q.m.geometry.attributes[k]);g.setIndex(q.m.geometry.index);g.boundingSphere=BS;if(!all)g.setDrawRange(0,q.outer);return g}));W.build=(...L)=>{for(const g of L){let m;g.scene.traverse(o=>{if(o.isSkinnedMesh)m=o});src.push({m,outer:g.scene.userData.outer})}G=src[0].m;X=L[0].scene.userData;W.X=X;W.ready=true};W.glow=v=>uIn.value=v;W.gore=v=>uGore.value=v?1:0;
  // a new body. bones move in the body's own space; root is where it stands
  W.make=()=>{const {m,d,u}=mat(),B=X.names.map((n,i)=>{const b=new T.Bone();b.name=n;return b});B.forEach((b,i)=>{const p=X.parents[i],j=X.joints[X.names[i]],q=p<0?[0,0,0]:X.joints[X.names[p]];b.position.set(j[0]-q[0],j[1]-q[1],j[2]-q[2]);if(p>=0)B[p].add(b)});
    const geos=shared(),pickG=()=>{mesh.geometry=geos[hi?1:0][ins?1:0]};let hi=false,ins=false;const mesh=new T.SkinnedMesh(geos[0][0],m);mesh.customDepthMaterial=d;mesh.castShadow=true;mesh.receiveShadow=!lite;mesh.boundingSphere=BS;const root=new T.Group();root.add(B[0],mesh);mesh.updateMatrixWorld(true);B[0].updateMatrixWorld(true);mesh.bind(new T.Skeleton(B,G.skeleton.boneInverses),G.bindMatrix);return{root,mesh,B,u,m,geos,inside(on){ins=on&&!uSafe.value;pickG()},near(on){hi=on;pickG()},drop(){m.dispose();d.dispose();mesh.skeleton.dispose();root.removeFromParent()},bone:Object.fromEntries(X.names.map((n,i)=>[n,B[i]]))}};
  // a wound in the body's own standing shape: p where, r how big, axis and half length for a slash
  W.wound=(b,p,r,ax,len=0)=>{const u=b.u,n=u.uN.value,i=n<NW?n:3+Math.floor(Math.random()*(NW-3));u.uW.value[i].set(p.x,p.y,p.z,r);u.uA.value[i].set(ax?.x||0,ax?ax.y:1,ax?.z||0,len);u.uN.value=Math.min(NW,n+1);if(uGore.value)b.inside(true)};
  /* some graphics chips lose the whole body once it has a wound. Draw a whole and a wounded one, very small, and count:
     if the wounded one is mostly missing, use painted wounds that never cut a hole */
  W.check=(renderer,force)=>{if(W.checked&&!force)return W.checked;const sc=new T.Scene(),cam=new T.OrthographicCamera(-.8,.8,1.5,-.1,.1,10),rt=new T.WebGLRenderTarget(64,64),px=new Uint8Array(64*64*4),was=renderer.getRenderTarget(),xr=renderer.xr.enabled,cc=renderer.getClearColor(new T.Color()),ca=renderer.getClearAlpha(),su=renderer.shadowMap.autoUpdate,b=W.make(),g=uGore.value;
    const count=()=>{renderer.setRenderTarget(rt);renderer.clear();renderer.render(sc,cam);renderer.readRenderTargetPixels(rt,0,0,64,64,px);let n=0;for(let i=3;i<px.length;i+=4)if(px[i]>100)n++;return n};
    try{cam.position.set(0,0,-4);cam.rotation.y=Math.PI;sc.add(b.root,new T.HemisphereLight(0xffffff,0xffffff,2));renderer.xr.enabled=false;renderer.shadowMap.autoUpdate=false;renderer.setClearColor(0,0);uGore.value=1;uSafe.value=0;const hits=()=>{W.wound(b,V(.05,.9,-.1),.07,V(.8,.6,0),.08);W.wound(b,V(-.04,.66,-.1),.07)},L=[];
      for(const hi of lite?[false]:[false,true]){W.clean(b);b.near(hi);const a=count();hits();L.push([a,count()])}W.checked={full:L,ok:L.every(([a,c])=>c>a*.75)};if(!W.checked.ok||force==='simple'){W.checked.ok=false;uSafe.value=1}}
    catch(x){console.error(x);W.checked={full:[],ok:false};uSafe.value=1}finally{b.drop();rt.dispose();renderer.setRenderTarget(was);renderer.xr.enabled=xr;renderer.setClearColor(cc,ca);renderer.shadowMap.autoUpdate=su;uGore.value=g}return W.checked};
  W.clean=b=>{b.u.uN.value=0;b.u.uGone.value.fill(0);b.inside(false)};
  return W}
