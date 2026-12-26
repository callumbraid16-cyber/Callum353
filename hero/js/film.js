// The cutscene's lens, for screens only (a headset would have to draw it twice): light that spills, a dark edge, a little grain.
import {T,scene,camera,renderer,inVR,lite,time} from './core.js';
let rt=null,L=[],W=0,H=0;const tri=new T.BufferGeometry();tri.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,3,-1,0,-1,3,0],3));tri.setAttribute('uv',new T.Float32BufferAttribute([0,0,2,0,0,2],2));
const quad=new T.Mesh(tri),cam=new T.OrthographicCamera(-1,1,1,-1,0,1),sc=new T.Scene();quad.frustumCulled=false;sc.add(quad);
const mat=(u,f,o={})=>new T.ShaderMaterial({uniforms:u,vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 u;'+f,depthTest:false,depthWrite:false,...o});
const down=mat({m:{value:null},p:{value:new T.Vector2()},first:{value:0}},'uniform sampler2D m;uniform vec2 p;uniform float first;void main(){vec3 c=texture2D(m,u).rgb*.5;for(int i=0;i<4;i++)c+=texture2D(m,u+p*vec2(i<2?-1.:1.,mod(float(i),2.)<.5?-1.:1.)).rgb*.125;if(first>.5){c=min(c,vec3(14.));float l=max(c.r,max(c.g,c.b));c*=smoothstep(.75,1.9,l);}gl_FragColor=vec4(c,1.);}',{toneMapped:false}),
  up=mat({m:{value:null},p:{value:new T.Vector2()},g:{value:1}},'uniform sampler2D m;uniform vec2 p;uniform float g;void main(){vec3 c=texture2D(m,u).rgb*4.;c+=(texture2D(m,u+vec2(p.x,0.)).rgb+texture2D(m,u-vec2(p.x,0.)).rgb+texture2D(m,u+vec2(0.,p.y)).rgb+texture2D(m,u-vec2(0.,p.y)).rgb)*2.;c+=texture2D(m,u+p).rgb+texture2D(m,u-p).rgb+texture2D(m,u+vec2(p.x,-p.y)).rgb+texture2D(m,u+vec2(-p.x,p.y)).rgb;gl_FragColor=vec4(c/16.*g,1.);}',{toneMapped:false,blending:T.AdditiveBlending,transparent:true}),
  last=mat({m:{value:null},b:{value:null},t:{value:0},asp:{value:1}},`uniform sampler2D m,b;uniform float t,asp;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}void main(){vec2 q=u-.5;float r=dot(q*vec2(1.,.8),q*vec2(1.,.8));vec2 o=q*r*.012;vec3 c=vec3(texture2D(m,u+o).r,texture2D(m,u).g,texture2D(m,u-o).b)+texture2D(b,u).rgb*.16;c*=1.-r*1.15;gl_FragColor=vec4(c,1.);
    #include <tonemapping_fragment>
    float l=dot(gl_FragColor.rgb,vec3(.3,.6,.1));gl_FragColor.rgb=mix(gl_FragColor.rgb,gl_FragColor.rgb*mix(vec3(.93,.98,1.07),vec3(1.05,1.,.93),l),.6);
    #include <colorspace_fragment>
    gl_FragColor.rgb+=(h(u*vec2(917.,613.)+fract(t)*31.)-.5)*.028;}`);
const pass=(m,to,clear)=>{quad.material=m;renderer.setRenderTarget(to);const a=renderer.autoClear;renderer.autoClear=clear;renderer.render(sc,cam);renderer.autoClear=a};
export function free(){if(!rt)return;rt.dispose();L.forEach(r=>r.dispose());rt=null;L=[]}
export function draw(on){if(!on||inVR()||lite){free();renderer.render(scene,camera);return}
  const s=renderer.getDrawingBufferSize(new T.Vector2());if(!rt||W!==s.x||H!==s.y){free();W=s.x;H=s.y;rt=new T.WebGLRenderTarget(W,H,{type:T.HalfFloatType,samples:4});for(let i=1;i<7;i++)L.push(new T.WebGLRenderTarget(Math.max(2,W>>i),Math.max(2,H>>i),{type:T.HalfFloatType,depthBuffer:false}))}
  renderer.setRenderTarget(rt);renderer.render(scene,camera);let src=rt;L.forEach((r,i)=>{down.uniforms.m.value=src.texture;down.uniforms.p.value.set(1/src.width,1/src.height);down.uniforms.first.value=i?0:1;pass(down,r,true);src=r});
  for(let i=L.length-1;i>0;i--){up.uniforms.m.value=L[i].texture;up.uniforms.p.value.set(1/L[i].width,1/L[i].height);pass(up,L[i-1],false)}
  last.uniforms.m.value=rt.texture;last.uniforms.b.value=L[0].texture;last.uniforms.t.value=time.value;pass(last,null,true)}
