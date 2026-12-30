import {createRequire} from 'node:module';const [,,html,png,w,h]=process.argv;
const req=createRequire(process.env.GW_PLAYWRIGHT_DIR+'/package.json');
let pw;for(const n of ['playwright','@playwright/test','playwright-core']){try{pw=req(n);break}catch{}}
const b=await pw.chromium.launch();const p=await b.newPage({viewport:{width:+w,height:+h},deviceScaleFactor:2});
await p.goto('file://'+html);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:png});await b.close();
