// Base finta: stessi dati letti dalla pagina vera, scritture solo in memoria.
window.__scritture=[];
(()=>{const B=window.__DATI;const asc=[];const doc=(c,x)=>({id:x.id,exists:true,data:()=>JSON.parse(JSON.stringify(x.data))});
const avvisa=c=>asc.filter(a=>a.c===c).forEach(a=>a.f());
const coll=c=>{const q={limit:()=>q,where:()=>q,orderBy:()=>q,doc:id=>D(c+'/'+id),
 get:async()=>({docs:(B[c]||[]).map(x=>doc(c,x)),metadata:{fromCache:false}}),
 onSnapshot:f=>{const g=()=>f({docs:(B[c]||[]).map(x=>doc(c,x)),metadata:{fromCache:false}});asc.push({c,f:g});setTimeout(g,20);return()=>{}},
 add:async d=>{(B[c]=B[c]||[]).push({id:'n'+Date.now(),data:d});window.__scritture.push([c,d]);avvisa(c)}};return q};
const D=p=>{const [c,id]=p.split('/');const tr=()=>(B[c]||[]).find(x=>x.id===id);return{
 get:async()=>{const x=tr();return x?doc(c,x):{exists:false,data:()=>undefined}},
 onSnapshot:f=>{const g=()=>{const x=tr();f(x?doc(c,x):{exists:false,data:()=>undefined})};asc.push({c,f:g});setTimeout(g,20);return()=>{}},
 set:async d=>{B[c]=(B[c]||[]).filter(x=>x.id!==id);B[c].push({id,data:d});window.__scritture.push([p,d]);avvisa(c)},
 update:async d=>{const x=tr();if(!x)throw Error('manca '+p);Object.assign(x.data,d);window.__scritture.push([p,d]);avvisa(c)}}};
window.claude={use:async n=>n==='db'?{collection:coll,doc:D}:null};})();
