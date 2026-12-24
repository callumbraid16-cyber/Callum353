// What the crew has and where the night is up to. The first player in a room is the leader; the others follow the leader's copy.
import {V} from './core.js';
export const SAVE='dead-tape-1';
export const fresh=()=>({cash:60,day:1,week:1,quota:3500,banked:0,best:0,stock:{cam:1,flare:2,radio:2},lens:false,picks:false,tape:0});
export const mine={name:'',fur:0,hat:'',hats:{},seen:false,smooth:false,gore:true};     // only yours
export const G={stage:'hub',crew:fresh(),seed:1,t:0,limit:480,leaving:0,uploaded:0,reels:[],busy:true,playing:false,caught:0,over:false,watch:false};
export function save(){try{localStorage.setItem(SAVE,JSON.stringify({crew:lead()?G.crew:kept??G.crew,mine}))}catch(e){}}
let kept=null; // your own crew, put aside while you are in a friend's
export function restore(){try{const s=JSON.parse(localStorage.getItem(SAVE)||'null');if(s){G.crew={...fresh(),...s.crew};G.crew.stock.radio??=2;Object.assign(mine,s.mine)}}catch(e){}}
export const aside=()=>{kept??=structuredClone(G.crew)},back=()=>{if(kept){G.crew=kept;kept=null}};
/* messages: send() reaches friends (party.js fills it in), on[...] is what to do when one arrives */
export const net={on:{},send(){},id:()=>'me',lead:()=>true,mates:()=>[]};
export const lead=()=>net.lead(),both=(d)=>{net.send(d);net.on[d.t]?.(d,net.id())};
/* a line of text for the player. main.js draws it */
export const ui={say(){},hint(){}};
export const away=V(0,-500,0);
