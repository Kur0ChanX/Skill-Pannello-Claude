const {chromium}=require('playwright');const fs=require('fs');
const [,,html,pref]=process.argv;(async()=>{const b=await chromium.launch();
const dati=fs.readFileSync('dati.json','utf8'),fin=fs.readFileSync('finto-db.js','utf8');
const T={viewport:{width:390,height:844},isMobile:true,hasTouch:true},P={viewport:{width:1440,height:900}};
const giri=[];for(const v of ['adesso','elenco','app','altro']){giri.push(['tel',T,v,'light']);if(v!=='elenco')giri.push(['pc',P,v,'light']);}
giri.push(['tel',T,'adesso','dark'],['pc',P,'adesso','dark']);
await Promise.all(giri.map(async([n,o,v,cs])=>{
 const c=await b.newContext({...o,colorScheme:cs,deviceScaleFactor:1,timezoneId:'Europe/Rome',locale:'it-IT'});const p=await c.newPage();
 p.on('pageerror',e=>console.log(n,v,'ERRORE',e.message.slice(0,200)));
 await p.addInitScript('window.__DATI='+dati+';'+fin);await p.goto('file://'+process.cwd()+'/'+html);await p.waitForSelector('#una li');
 if(v!=='adesso')await p.click(`#linguette [data-v=${v}]`);await p.waitForTimeout(500);
 await p.screenshot({path:`${pref}-${n}-${v}-${cs}.png`});
 console.log(n,v,cs,'altezza',await p.evaluate(()=>document.documentElement.scrollHeight),'fuori',await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth));
}));await b.close()})();
