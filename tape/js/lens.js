// The last step before your eyes, on computers only: glow round bright things, grain in the dark, soft corners, and rain on your face.
// It draws what the game always drew and works on top of that. If the computer struggles it turns itself down.
import {T,scene,renderer,lite,U} from './core.js';
const FULL='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',cam=new T.OrthographicCamera(-1,1,1,-1,0,1),sc=new T.Scene(),quad=new T.Mesh(new T.PlaneGeometry(2,2));quad.frustumCulled=false;sc.add(quad);
const mk=(f,u)=>new T.ShaderMaterial({uniforms:u,vertexShader:FULL,fragmentShader:'varying vec2 u;'+f,depthTest:false,depthWrite:false,toneMapped:false});
let full=null,a=null,b=null,w=0,h=0;export const lens={on:!lite,wet:0,fear:0,slow:0,calm:false,ease(){},n:0,T:0};
const pick=mk('uniform sampler2D s;uniform vec2 px;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(i%2,i/2)*2.-1.;vec3 q=texture2D(s,u+o*px).rgb;float l=max(q.r,max(q.g,q.b));c+=q*smoothstep(.55,1.,l);}gl_FragColor=vec4(c*.25,1.);}',{s:{value:null},px:{value:new T.Vector2()}});
const blur=mk('uniform sampler2D s;uniform vec2 d;void main(){vec3 c=texture2D(s,u).rgb*.2;float g=.16,o=1.4;for(int i=0;i<5;i++){c+=(texture2D(s,u+d*o).rgb+texture2D(s,u-d*o).rgb)*g;g*=.72;o+=2.3;}gl_FragColor=vec4(c*.72,1.);}',{s:{value:null},d:{value:new T.Vector2()}});
const last=mk(`uniform sampler2D s,g;uniform float t,wet,fear,asp;
  float h(vec2 p){p=fract(p*vec2(.1031,.1137));p+=dot(p,p.yx+33.3);return fract((p.x+p.y)*p.x);}
  vec3 drop(vec2 p,float n){vec2 q=p*n,i=floor(q);float r=h(i+n),k=t*(.12+.1*r)+r*9.,a=fract(k);vec2 c=vec2(h(i+floor(k)),h(i+3.+floor(k)))*.5+.25;vec2 o=q-i-c;float z=.05+.13*r*r,l=length(o*vec2(1.,.8)),on=step(1.-wet*.3,h(i*1.7+floor(k)))*(1.-a)*smoothstep(0.,.03,a);return vec3(o/z,1.)*smoothstep(z,z*.75,l)*on;}
  void main(){vec2 v=u-.5;float r2=dot(v*vec2(1.,.86),v*vec2(1.,.86));vec2 q=u;if(wet>.02){vec2 p=vec2(u.x*asp,u.y);vec3 d=drop(p,5.)+drop(p+3.7,9.);q-=d.xy*d.z*.022;}
    vec2 e=v*r2*(.006+.02*fear);vec3 c=vec3(texture2D(s,q+e).r,texture2D(s,q).g,texture2D(s,q-e).b);
    c+=texture2D(g,q).rgb*.6;float l=dot(c,vec3(.3,.6,.1));c=mix(c,vec3(l)*vec3(.97,1.,1.02),.1+.45*fear);
    float n=h(gl_FragCoord.xy+fract(t*7.13)*vec2(311.,173.))-.5;c+=n*(.05-.035*smoothstep(0.,.5,l));
    c*=1.-smoothstep(.12,.62,r2)*(.42+.45*fear)-fear*.35*smoothstep(.03,.3,r2);gl_FragColor=vec4(c,1.);}`,{s:{value:null},g:{value:null},t:U.time,wet:{value:0},fear:{value:0},asp:{value:1}});
function size(){const v=renderer.getDrawingBufferSize(new T.Vector2());if(v.x===w&&v.y===h&&full)return;w=v.x;h=v.y;for(const t of[full,a,b])t?.dispose();
  full=new T.WebGLRenderTarget(w,h,{samples:4});full.isXRRenderTarget=true;full.texture.colorSpace=T.SRGBColorSpace;full.texture.internalFormat='RGBA8';          // finished colours go in, the same as on the screen
  const o={depthBuffer:false};a=new T.WebGLRenderTarget(Math.max(1,w>>2),Math.max(1,h>>2),o);b=a.clone()}
const pass=(m,to)=>{quad.material=m;renderer.setRenderTarget(to);renderer.render(sc,cam)};
export function draw(camera,dt){if(!lens.on||renderer.xr.isPresenting){renderer.render(scene,camera);return}size();
  const sh=renderer.shadowMap.autoUpdate;renderer.setRenderTarget(full);renderer.render(scene,camera);renderer.shadowMap.autoUpdate=false;
  pick.uniforms.s.value=full.texture;pick.uniforms.px.value.set(1/w,1/h);pass(pick,a);for(let i=0;i<2;i++){const k=i*1.6+1;blur.uniforms.s.value=a.texture;blur.uniforms.d.value.set(k/a.width,0);pass(blur,b);blur.uniforms.s.value=b.texture;blur.uniforms.d.value.set(0,k/a.height);pass(blur,a)}
  const L=last.uniforms;L.s.value=full.texture;L.g.value=a.texture;L.wet.value=lens.wet;L.fear.value+=(lens.fear-L.fear.value)*Math.min(1,dt*2);L.asp.value=w/h;pass(last,null);renderer.shadowMap.autoUpdate=sh}
/* keeps it quick: if two seconds in a row run slow, draw fewer dots, and after that drop the extras */
export function pace(ms){if(document.hidden||ms>400)return;lens.T+=ms;lens.n++;if(lens.T<2000)return;const f=lens.T/lens.n;lens.T=lens.n=0;const xr=renderer.xr.isPresenting;lens.slow=f>(xr?15.5:27)?lens.slow+1:0;if(lens.slow<2)return;lens.slow=0;if(!lens.calm&&(xr||lite)){lens.calm=true;lens.ease();return}if(xr)return;const p=renderer.getPixelRatio();if(p>1)renderer.setPixelRatio(Math.max(1,p*.8));else if(lens.on)lens.on=false;else if(p>.7)renderer.setPixelRatio(p*.85)}
