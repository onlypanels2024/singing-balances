const { chromium } = require('playwright'); const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.addInitScript(`window.REC=${fs.readFileSync(__dirname+'/rec.json','utf8')};`);
await p.goto('file://'+__dirname+'/'+(process.env.PAGE||'welcome.html'));await p.evaluate(()=>document.fonts.ready);
fs.mkdirSync('wst',{recursive:true});
for(const t of process.argv.slice(2).map(Number)){await p.evaluate(t=>render('welcome',t),t);
await p.evaluate(async()=>{await Promise.all([...document.images].map(i=>i.complete?0:new Promise(r=>{i.onload=i.onerror=r})))});await p.waitForTimeout(60);
await p.screenshot({path:`wst/${String(t).padStart(5,'0')}.jpg`,type:'jpeg',quality:70});}
await b.close();})();
