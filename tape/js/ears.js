// The tape's ear. Runs beside the game, so a slow picture never leaves holes in the sound: turns what it hears into 12,000 numbers a second.
registerProcessor('ears',class extends AudioWorkletProcessor{
  constructor(){super();this.on=false;this.k=sampleRate/12000;this.t=0;this.s=0;this.n=0;this.b=new Float32Array(512);this.i=0;this.port.onmessage=e=>{this.on=e.data}}
  process(inputs){const L=inputs[0];if(this.on)for(let j=0;j<128;j++){let v=0;for(const c of L)v+=c[j]/L.length;this.s+=v;this.n++;if(++this.t>=this.k){this.t-=this.k;this.b[this.i++]=this.s/this.n;this.s=this.n=0;if(this.i===512){this.port.postMessage(this.b,[this.b.buffer]);this.b=new Float32Array(512);this.i=0}}}return true}
});
