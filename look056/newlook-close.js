const S=FolioSidebar,w=ms=>new Promise(r=>setTimeout(r,ms)),out=[];
const trace=async(name,tab)=>{const row=S.rowFor(tab),vis=[...document.querySelectorAll("#folio-sidebar-tabs :is(.folio-side-tab,.folio-folder-head)")].filter(n=>n.offsetHeight&&n!==row);
 const y0=row.getBoundingClientRect().top,nx=vis.filter(n=>n.getBoundingClientRect().top>y0).sort((a,b)=>a.getBoundingClientRect().top-b.getBoundingClientRect().top)[0];if(!nx){out.push(name+": no row below");return}
 const f=[],t0=performance.now();let go=true;const rec=()=>{f.push([Math.round(performance.now()-t0),+nx.getBoundingClientRect().top.toFixed(1),row.isConnected?+row.getBoundingClientRect().height.toFixed(1):-1]);if(go)requestAnimationFrame(rec)};
 rec();S.closeTabSafely(tab);await w(700);go=false;
 const st=f.slice(1).map((x,i)=>Math.abs(x[1]-f[i][1])),dt=f.slice(1).map((x,i)=>x[0]-f[i][0]),mv=st.filter(x=>x>.2).length,tot=Math.abs(f.at(-1)[1]-f[0][1]);
 const back=f.slice(1).some((x,i)=>x[1]>f[i][1]+.6);
 out.push(`${name}: moved ${tot}px in ${mv} steps, biggest step ${Math.max(...st).toFixed(1)}px, went backwards ${back}, longest frame ${Math.max(...dt)}ms, done at ${f[st.findLastIndex(x=>x>.2)+1]?.[0]}ms`)};
const live=()=>S.liveTabs(S.currentSpaceId()),plain=()=>live().filter(t=>!t.pinned&&!S.tabFolder(t)&&!t.selected);
for(const ic of [false,true]){Services.prefs.setBoolPref("folio.sidebar.icons",ic);await w(900);const p=ic?"icons ":"full ";
 await trace(p+"background",plain()[1]);
 {const t=plain()[1];gBrowser.selectedTab=t;await w(900);await trace(p+"open tab",t)}
 const pin=live().filter(t=>t.pinned);if(pin.length>1)await trace(p+(ic?"last pinned":"pinned"),ic?pin.at(-1):pin[0]);
 const inF=live().filter(t=>S.tabFolder(t)&&!t.selected);if(inF[0])await trace(p+"in folder",inF[0]);}
return out.join("\n");
