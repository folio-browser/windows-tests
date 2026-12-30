const S=FolioSidebar,P=Services.prefs,w=ms=>new Promise(r=>setTimeout(r,ms)),out=[],raf=()=>new Promise(requestAnimationFrame);
const key=new WeakMap();let kn=0;
const rows=()=>{const m=new Map();for(const e of document.querySelectorAll("#folio-sidebar .folio-side-tab,#folio-sidebar .folio-folder-head,#folio-sidebar .folio-ess-tile")){if(e.classList.contains("folio-closing")||e.closest(".folio-closing"))continue;const b=(FolioRowMotion.fly.get(e)?.c||e).getBoundingClientRect();if(b.height<2)continue;const id=S._rowTabs?.get(e)||e;if(!key.has(id))key.set(id,++kn);m.set((e.classList.contains("folio-ess-tile")?"":key.get(id)+" ")+(e.className.match(/folio-(side-tab|folder-head|ess-tile)/)||[])[1]+":"+(e.title||e.getAttribute("aria-label")||e.textContent.trim()).slice(0,14),[b.left,b.top])}return m};
const act=async(n,fn,ms=600)=>{await w(300);const fr=[[performance.now(),rows()]];let go=true;const p=(async()=>{while(go){await raf();fr.push([performance.now(),rows()])}})();let err="";try{await fn()}catch(e){err=" ERR "+e}await w(ms);go=false;await p;
 let worst=0,who="",tot=0,steps=0;const a=fr[0][1],z=fr.at(-1)[1];for(const [k,v] of z){if(!a.has(k))continue;const d=Math.hypot(v[0]-a.get(k)[0],v[1]-a.get(k)[1]);if(d<6)continue;let mx=0,st=0;for(let i=1;i<fr.length;i++){const x=fr[i-1][1].get(k),y=fr[i][1].get(k);if(!x||!y)continue;const q=Math.hypot(x[0]-y[0],x[1]-y[1]);if(q>.3)st++;mx=Math.max(mx,q)}if(mx/d>worst){worst=mx/d;who=k;tot=d;steps=st}}
 let gap=0;for(let i=1;i<fr.length;i++)gap=Math.max(gap,fr[i][0]-fr[i-1][0]);
 out.push(n+err+": "+(who?(worst>.7||steps<4?"JUMP ":"smooth ")+who+" "+Math.round(tot)+"px, "+steps+" steps, biggest "+Math.round(worst*100)+"%":"nothing had to move")+" (slowest frame "+Math.round(gap)+"ms)")};
const live=()=>S.liveTabs(S.currentSpaceId()),plain=()=>live().filter(t=>!t.pinned&&!S.tabFolder(t)&&!t.splitview&&!t.selected);let c=0;
const add=()=>gBrowser.addTab("data:text/html,<title>n"+(++c)+"</title>x",{triggeringPrincipal:Services.scriptSecurityManager.getSystemPrincipal(),tabIndex:gBrowser.tabs.indexOf(plain()[0])});
await act("open in the middle",()=>{add()});await act("close in the middle",()=>S.closeTabSafely(plain()[0]));
await act("pin",()=>gBrowser.pinTab(plain()[1]));await act("unpin",()=>gBrowser.unpinTab(live().find(t=>t.pinned)));
const h=()=>document.querySelector("#folio-sidebar .folio-folder-head");await act("folder close/open",()=>h().click());await act("folder open/close",()=>h().click());
const a=plain()[0],b=plain()[2];await act("make folder",()=>{S.newFolderFrom(a,b);S.renderTabs()});await act("delete folder",()=>S.deleteFolder(S.tabFolder(a),false));
let v;await act("split",()=>{v=gBrowser.addTabSplitView([plain()[0],plain()[1]])});await act("close split half",()=>S.closeTabSafely([...v.tabs][0]),800);
await act("reorder",()=>{const q=plain();gBrowser.moveTabAfter(q[0],q.at(-1))});
const E=S.essEntries();await act("Essential removed",()=>S.setEssEntries(E.slice(0,1).concat(E.slice(2))));await act("Essential back",()=>S.setEssEntries(E));
const sp=S.spaces();if(sp.length>1){const cur=S.currentSpaceId(),o=sp.find(s=>s.id!==cur).id;out.push("spaces "+sp.length)}
out.push("ghosts "+document.querySelectorAll("#folio-sidebar-tabs > .folio-ess-tile").length+", stuck rows "+[...document.querySelectorAll("#folio-sidebar .folio-side-tab")].filter(e=>e.style.visibility==="hidden").length+", closing left "+document.querySelectorAll("#folio-sidebar .folio-closing").length);
return out.join("\n");
