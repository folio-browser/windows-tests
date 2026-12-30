const ww=ms=>new Promise(r=>setTimeout(r,ms));
const t=gBrowser.addTab('http://127.0.0.1:8958/',{triggeringPrincipal:Services.scriptSecurityManager.getSystemPrincipal()});gBrowser.selectedTab=t;await ww(3000);
const ids=['wrap','plain','grad','menuish','section','drop','late','pop'];
const read=()=>SpecialPowers_(t);
async function SpecialPowers_(t){const a=t.linkedBrowser.browsingContext.currentWindowGlobal;const d=await new Promise(res=>{const mm=t.linkedBrowser.messageManager;const k='X'+Math.random();mm.addMessageListener(k,m=>res(m.data));mm.loadFrameScript('data:,'+encodeURIComponent('sendAsyncMessage('+JSON.stringify(k)+','+JSON.stringify(ids)+'.map(i=>{const e=content.document.getElementById(i);const c=content.getComputedStyle(e);return i+": "+(e.hasAttribute("data-folio-see")?"CLEARED ":"kept ")+c.backgroundColor+" img="+c.backgroundImage.slice(0,12)+" | style="+(e.getAttribute("style")||"")}).join("\\n"))'),false)});return d}
const o=[];const send=async v=>{Services.prefs.setBoolPref('folio.seethrough',v);await ww(3500)};
await send(false);o.push('--- start',await read());await send(true);o.push('--- see-through on active='+Services.prefs.getBoolPref('folio.seethrough.active',false),await read());await send(false);o.push('--- off again',await read());
o.unshift('active='+Services.prefs.getBoolPref('folio.seethrough.active',false)+' dark='+matchMedia('(prefers-color-scheme: dark)').matches+' url='+t.linkedBrowser.currentURI.spec);return o.join('\n')
