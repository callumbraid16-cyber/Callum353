// How the sandbox maps look: daylight sky, sun, and the materials of the packed maps (tools/fort)
export const SUN_DAY=[-.52,.66,.54];
import{makeCars}from'./sandbox_cars.js';
export function makeLook({T,renderer,lite}){
  const W={day:1},uD={value:1},uE={value:0},uG={value:new T.Vector2(1,0)},uX={value:0},sunD=new T.Vector3(...SUN_DAY).normalize();
  /* sky: blue, haze near the ground, drifting clouds lit from the sun's side; at night dark blue with stars */
  const skyM=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{sun:{value:sunD},day:uD,eve:uE,time:{value:0},raw:{value:0}},vertexShader:'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position.z=gl_Position.w*.99999;}',
    fragmentShader:`uniform vec3 sun;uniform float day,eve,time,raw;varying vec3 d;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<${lite?4:6};i++){s+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
void main(){vec3 v=normalize(d);float y=max(v.y,0.),s=max(dot(v,sun),0.);
 vec3 c=mix(vec3(.60,.72,.84),vec3(.085,.24,.56),pow(y,.52));c=mix(c,vec3(.80,.85,.88),exp(-y*9.)*.75);c+=vec3(1.,.86,.62)*(pow(s,9.)*.13+pow(s,90.)*.35);
 if(v.y>.015){vec2 p=v.xz/(v.y+.16)*1.15+time*.004;float q=fb(p),k=smoothstep(.47,.74,q),l=fb(p+sun.xz*.22);vec3 cl=mix(vec3(1.02,1.,.97),vec3(.56,.62,.70),clamp((q-.45)*1.3+(l-q)*1.5+.25,0.,1.));cl+=vec3(1.,.9,.7)*pow(s,8.)*.35;c=mix(c,cl,k*smoothstep(.015,.17,v.y)*.94);}
 c+=vec3(1.,.95,.84)*smoothstep(.99955,.9998,dot(v,sun))*14.*step(.0,v.y);if(v.y<0.)c=mix(vec3(.62,.68,.70),vec3(.30,.31,.29),smoothstep(0.,-.18,v.y));
 vec3 nt=mix(vec3(.030,.040,.060),vec3(.004,.007,.018),pow(y,.45));vec2 g=v.xz/(abs(v.y)+.35)*95.;float st=step(.9965,h(floor(g)))*smoothstep(.5,.1,length(fract(g)-.5))*step(.06,v.y);nt+=st*vec3(.5,.55,.7)*h(floor(g)+3.);
 if(eve>0.){float w=pow(max(0.,dot(normalize(v.xz+1e-4),normalize(sun.xz)))*.5+.5,2.);vec3 q=mix(vec3(.34,.46,.62),vec3(.035,.10,.30),pow(y,.45));q=mix(q,vec3(1.05,.50,.22),exp(-y*7.)*w*.9);if(v.y>.015){vec2 p=v.xz/(v.y+.16)*1.15+time*.004;float k=smoothstep(.5,.78,fb(p));q=mix(q,mix(vec3(.10,.12,.20),vec3(.95,.42,.26),w*exp(-y*3.)),k*smoothstep(.015,.15,v.y)*.85);}if(v.y<0.)q=mix(vec3(.30,.30,.34),vec3(.08),smoothstep(0.,-.18,v.y));c=mix(c,q,eve);}
 gl_FragColor=vec4(mix(nt,c,day),1.);
 if(raw<.5){
#include <tonemapping_fragment>
#include <colorspace_fragment>
 }}`});
  const sky=new T.Mesh(new T.SphereGeometry(300,32,20),skyM);sky.frustumCulled=false;sky.renderOrder=-5;sky.visible=false;W.sky=sky;
  let envD=null;function env(day){const pm=new T.PMREMGenerator(renderer),s=new T.Scene(),m=new T.Mesh(sky.geometry,skyM);s.add(m);const a=uD.value;uD.value=day;skyM.uniforms.raw.value=1;const t=pm.fromScene(s,0,.1,500).texture;skyM.uniforms.raw.value=0;uD.value=a;pm.dispose();return t}
  const mats=[],glows=[],cars=makeCars({T,lite});W.cars=cars;
  // baked: colour with corner shadows, how much sky each point sees, light from the shop lamps (x) and the street lamps (y), roughness and metal
  function patch(m,plain){m.vertexColors=true;m.dithering=true;m.onBeforeCompile=s=>{Object.assign(s.uniforms,{uGl:uG,uDay:uD,uXt:uX});s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 _glow;varying vec4 vG;').replace('#include <begin_vertex>','#include <begin_vertex>\nvG=_glow;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec4 vG;uniform vec2 uGl;uniform float uDay,uXt;').replace('#include <color_fragment>','diffuseColor.rgb*=vColor.rgb*vColor.rgb;'+(m.alphaTest>0?'diffuseColor.a*=1.;':'diffuseColor.a=opacity;'))
     .replace('#include <lights_fragment_end>','#include <lights_fragment_end>\n\n#if NUM_HEMI_LIGHTS>0\nreflectedLight.indirectDiffuse=max(vec3(0.),reflectedLight.indirectDiffuse-uXt*getHemisphereLightIrradiance(hemisphereLights[0],normal)*BRDF_Lambert(material.diffuseColor));\n#endif\nfloat sk=vColor.a;reflectedLight.indirectDiffuse*=mix(.07,1.,sk);reflectedLight.indirectSpecular*=mix(.12,1.,smoothstep(.0,.55,sk));reflectedLight.indirectDiffuse+=diffuseColor.rgb*(vG.x*vG.x*vec3(1.,.93,.80)*uGl.x+vG.y*vG.y*vec3(1.,.80,.52)*uGl.y)'+(m.alphaTest>0?'*.22;':';'));
    if(plain)s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>','float roughnessFactor=max(.05,vG.z);').replace('#include <metalnessmap_fragment>','float metalnessFactor=vG.w;')};m.customProgramCacheKey=()=>'fort'+(plain?'P':'')+(m.alphaTest>0?'A':'');mats.push(m);return m}
  // names of the shops, drawn here: [ink, board, font, weight]
  const ST=[['#ffffff','#22262b','Barlow',600],['#f4f1ea','#17191c','Georgia',400],['#ffffff','#1b3a66','Barlow',700],['#f2efe6','#1c2a40','Georgia',700],['#ffffff','#2c7a55','Barlow',600],['#ffe07a','#a3231f','Barlow',700],['#1d1d1f','#f0e2bd','Barlow',600],['#2a2420','#d8d2c4','Georgia',700],['#ffffff','#c02620','Barlow',700],['#f6f2dc','#3d7f35','Georgia',700],['#f5f2e4','#1d2522','cursive',400],['#ff5a2a','','Barlow',700],['#ff4a3a','','Barlow',700],['#ffffff','','Barlow',700],['#ffffff','','Barlow',700],['#1c1c1e','#d8c9cc','Barlow',600],['#23314f','#e4e6e4','Georgia',700],['#ffffff','#18191b','Barlow',700]];
  function signs(names){const c=document.createElement('canvas');c.width=2048;c.height=2048;const x=c.getContext('2d');names.forEach((k,i)=>{const[n,s]=k.split('|'),[ink,bg,f,w]=ST[+s]||ST[0],X=i%4*512,Y=(i>>2)*128;if(bg){x.fillStyle=bg;x.fillRect(X,Y,512,128)}x.textAlign='center';x.textBaseline='middle';x.fillStyle=ink;x.font=`${w} ${+s===11?112:78}px ${f},sans-serif`;if(+s===14){x.font='700 66px Barlow,sans-serif';[...n].forEach((c,k)=>{x.save();x.translate(X+36+k*63,Y+64);x.rotate(-Math.PI/2);x.fillText(c,0,0);x.restore()})}else x.fillText(n,X+256,Y+68,474)});const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t.flipY=false;return t}
  W.apply=(g)=>{const root=g.scene,by={};envD??=envs.day=env(1);const gone=[];root.traverse(o=>{if(!o.isMesh)return;if(/^car_/.test(o.name)){cars.shape(o);o.visible=false;gone.push(o);return}const k=o.name.split('@')[0];(by[k]??=[]).push(o);o.castShadow=!/glow|signs|soft|canopy|glass|asphalt|grass|pave|redpath/.test(k);o.receiveShadow=true;o.updateMatrixWorld()});
    for(const o of gone)o.removeFromParent();
    for(const k in by){const o=by[k][0];let m=o.material;if(/^glow/.test(k)){m=new T.MeshBasicMaterial({color:k==='glow1'?0xffe2b0:k==='glow2'?0xb8c8ff:0xfff4e2,toneMapped:false});m.kind=k;glows.push(m)}
      else if(k==='signs'){m=new T.MeshStandardMaterial({map:signs(g.scene.userData.names),transparent:true,alphaTest:.3,roughness:.55,emissive:0xffffff,emissiveIntensity:.12});m.emissiveMap=m.map;W.signM=m}
      else if(k==='glass'||k==='canopy'){m=new T.MeshStandardMaterial({color:k==='glass'?0x1c2a30:0x9cc4cc,roughness:.04,metalness:0,transparent:true,opacity:k==='glass'?.24:.22,depthWrite:false,envMap:envD,envMapIntensity:k==='glass'?1.6:1,side:k==='glass'?T.FrontSide:T.DoubleSide});W.pane??=[];W.pane.push(m)}
      else{const pl=k==='big'||k==='small'||/^soft(line|text)/.test(k);m=m.clone();if(k==='leaves'){m.alphaTest=.42;m.side=T.DoubleSide;m.roughness=.9;m.color.setRGB(3,3.5,1.25);if(!lite)m.alphaToCoverage=true}patch(m,pl);if(/^(asphalt|pave|grass|redpath)$/.test(k)){m.map.anisotropy=8;m.roughness=.92}if(k==='zinc'){m.metalness=.35;m.roughness=.4;m.normalScale.setScalar(1)}if(k==='softline'||k==='softpath'){m.polygonOffset=true;m.polygonOffsetFactor=-2;m.polygonOffsetUnits=-4}m.envMap=envD;m.envMapIntensity=k==='leaves'?.9:.75}
      for(const q of by[k])q.material=m}
    if(by.carhit)for(const o of by.carhit)o.visible=o.castShadow=false;if(root.userData.cars){cars.build(root.userData.cars);for(const m of cars.mats){m.envMap=envD;mats.push(m)}root.add(cars.root)}
    W.by=by;W.small=(by.small||[]).map(o=>({o,c:(o.geometry.computeBoundingSphere(),o.geometry.boundingSphere.center.clone().applyMatrix4(o.matrixWorld)),r:28}));return by};
  // 'day', 'eve' or 'night'
  const envs={};W.time=k=>{W.now=k;uD.value=k==='night'?0:1;uE.value=k==='eve'?1:0;const e=envs[k]??=env(uD.value),n=k!=='day';for(const m of mats){m.envMap=e;m.envMapIntensity=k==='day'?.75:1.1}for(const m of W.pane||[])m.envMap=e;const g=k==='day'?[1.5,0,.35,.12]:k==='eve'?[2.6,3.6,2.4,.65]:[3.2,5.5,3,.9];uG.value.set(g[0],g[1]);for(const m of glows)m.color.set(m.kind==='glow1'?0xffe2b0:m.kind==='glow2'?0xb8c8ff:0xfff4e2).multiplyScalar(m.kind==='glow1'?g[2]:m.kind==='glow2'?1.3:1.55);if(W.signM)W.signM.emissiveIntensity=g[3]};
  W.env=()=>envs[W.now];
  // the map has its lamp light baked in; people, weapons and monsters get theirs from here: how bright the lamps are at a place
  W.lampsAt=(L,p)=>{let s=0;for(const[x,y,z,g,w]of L){const k=g?uG.value.y:uG.value.x;if(!k)continue;const d=(x-p.x)**2+(y-p.y)**2+(z-p.z)**2,R=g?700:150;if(d<R)s+=k*w/39.5/(d+4)*(1-d/R)}return s};
  W.extra=uX;
  W.tick=(p,t)=>{cars.tick(p);skyM.uniforms.time.value=t;sky.position.copy(p);const far=lite?30:86;for(const s of W.small||[])s.o.visible=s.c.distanceTo(p)<far+s.r};
  return W}
