const ww=ms=>new Promise(r=>setTimeout(r,ms));const P=Services.prefs;const o=[];
const box=q=>{const e=document.querySelector(q);if(!e)return q+' none';const r=e.getBoundingClientRect();return q+' '+[r.left,r.top,r.width,r.height].map(x=>Math.round(x*10)/10).join(',')};
P.setBoolPref('folio.toolbar.sidebar',false);const t=gBrowser.addTab('http://127.0.0.1:8958/',{triggeringPrincipal:Services.scriptSecurityManager.getSystemPrincipal()});gBrowser.selectedTab=t;await ww(3000);
for(const q of ['#nav-bar','#urlbar-container','#urlbar','#urlbar-background','#reload-button','#folio-side-downloads','#folio-side-downloads > :is(.folio-pulso,.toolbarbutton-icon)','#tabbrowser-tabbox'])o.push(box(q));
return o.join('\n')
