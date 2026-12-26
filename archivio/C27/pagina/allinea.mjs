import { controllaAllineamenti } from '/home/user/Skill-Pannello-Claude/tools/allineamenti.mjs';
import { createRequire } from 'node:module'; import fs from 'node:fs';
const {chromium}=createRequire(import.meta.url)('playwright');
const dati=fs.readFileSync('dati.json','utf8'),fin=fs.readFileSync('finto-db.js','utf8');const b=await chromium.launch();
await Promise.all([['tel',390,844],['pc',1440,900]].flatMap(([n,w,h])=>['adesso','elenco','app','altro'].map(async v=>{if(n==='pc'&&v==='elenco')return;
 const p=await (await b.newContext({viewport:{width:w,height:h},locale:'it-IT',timezoneId:'Europe/Rome'})).newPage();await p.addInitScript('window.__DATI='+dati+';'+fin);await p.goto('file://'+process.cwd()+'/nuova.html');await p.waitForSelector('#una li');if(v!=='adesso')await p.click(`#linguette [data-v=${v}]`);await p.waitForTimeout(300);
 const r=await controllaAllineamenti(p,{});const u=[...new Set(r.map(x=>(typeof x==='string'?x:JSON.stringify(x)).slice(0,170)))];console.log(n,v,r.length);for(const x of u.slice(0,5))console.log('   ',x)})));await b.close();
