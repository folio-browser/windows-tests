const w=ms=>new Promise(r=>setTimeout(r,ms));gBrowser.selectedTab=gBrowser.addTrustedTab("about:folio");await w(3000);
const d=gBrowser.selectedBrowser.contentDocument,W=d.defaultView;const vis=e=>!!e&&e.getClientRects().length>0&&W.getComputedStyle(e).visibility!="hidden";
const box=[...d.querySelectorAll("input")].find(e=>/search/i.test(e.id+e.type+e.placeholder)&&vis(e));if(!box)return "no box "+d.location;
const out={box:box.id||box.className,bad:[]};const type=async q=>{box.focus();box.value=q;box.dispatchEvent(new W.InputEvent("input",{bubbles:true,data:q}));await w(120);return vis(box)};
for(const q of [..."abcdefghijklmnopqrstuvwxyz","s","so","sound","dark","mods","agent","agents","claude","wallpaper","zzzz"]){if(!await type(q))out.bad.push(q)}
await type("mods");out.bodyCls=d.body.className;await type("");await w(200);out.after=vis(box);
out.pages={};for(const n of [...d.querySelectorAll("[data-page],[data-cat],nav button,nav a")].slice(0,40)){const k=n.dataset.page||n.dataset.cat||n.textContent.trim();if(!vis(n))continue;n.click();await w(250);out.pages[k]=vis(box);if(vis(box)){out.pages[k]+=await type("sound")?"+typed":"+GONE";await type("");}}
return JSON.stringify(out);
