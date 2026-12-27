// Things that are saved on your own device, and how messages reach your friends (party.js fills send in).
export const mine={name:'APE'+(100+Math.random()*900|0),fur:'432',smooth:false,wins:0,...(()=>{try{return JSON.parse(localStorage.getItem('sublevel9')||'{}')}catch(e){return{}}})()};
export const save=()=>{try{localStorage.setItem('sublevel9',JSON.stringify(mine))}catch(e){}};
export const net={on:{},send(){},id:()=>'me',lead:()=>true};
export const both=d=>{net.send(d);net.on[d.t]?.(d,net.id())};      // tell everyone, me too
export const ui={say(){}};
