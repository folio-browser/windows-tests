// Undo after closing many tabs brings back every one, in order, in its folder and space (more than the browser's own 10).
// Needs http://localhost:8942/0.html .. 15.html
const w=ms=>new Promise(r=>setTimeout(r,ms)),P=Services.scriptSecurityManager.getSystemPrincipal(),S=FolioSidebar,out=[];let bad=0;
const say=(ok,m)=>{if(!ok)bad++;out.push((ok?"ok   ":"FAIL ")+m)};
const LIMIT=Services.prefs.getIntPref("browser.sessionstore.max_tabs_undo");
const U="http://localhost:8942/",add=n=>gBrowser.addTab(U+n+".html",{triggeringPrincipal:P});
const url=t=>t.linkedBrowser.currentURI.spec.replace(U,"").replace(".html","");
const names=()=>gBrowser.tabs.map(t=>url(t)+"/"+S.tabFolder(t)+"/"+S.tabSpace(t)).join(" ");
const undo=()=>document.querySelector("#folio-notice .folio-notice-btn")?.click();
const reset=async()=>{for(const x of [...gBrowser.tabs].slice(1))gBrowser.removeTab(x);S.setFolders([]);await w(300)};
for(const [n,island] of [[1,false],[3,false],[14,false],[4,true]]){
  const keep=add(15),t=Array.from({length:n},(_,i)=>add(i));await w(1500);
  const sp=S.currentSpaceId();S.setFolders([{id:"fa",name:"Before",spaceId:sp,open:true},{id:"fx",name:"Mine",spaceId:sp,open:true,island,color:"#f77ab8"}]);
  S.setTabFolder(keep,"fa");for(const x of t)S.setTabFolder(x,"fx");
  gBrowser.selectedTab=t[n>>1];S.renderTabs();await w(400);
  const a=names(),fo=JSON.stringify(S.folders()),sel=url(gBrowser.selectedTab);
  S.deleteFolder("fx",true);await w(700);
  say(gBrowser.tabs.length===2&&!S.folders().some(f=>f.id==="fx"),`folder of ${n}${island?" (island)":""} closes`);
  undo();await w(2500);
  say(names()===a,`folder of ${n} comes back with every tab in place`+(names()===a?"":"\n  "+a+"\n  "+names()));
  say(JSON.stringify(S.folders())===fo,"  folder itself is the same");say(url(gBrowser.selectedTab)===sel,"  same tab in front");
  await w(300);await reset();
}
{ const t=Array.from({length:14},(_,i)=>add(i));await w(1500);gBrowser.selectedTab=t[0];await w(200);const a=names();
  window.FolioActions.closeUnpinned();await w(700);say(gBrowser.tabs.length===1,"close unpinned leaves one tab");
  undo();await w(2500);say(names()===a,"close unpinned: all 15 back, no spare tab"+(names()===a?"":"\n  "+a+"\n  "+names()));await reset(); }
{ const id=S.currentSpaceId(),o=S.spaces();S.setSpaces([...o,{id:"zz",name:"Two"}]);const t=add(5);await w(900);gBrowser.moveTabTo?.(t,{tabIndex:0});S.setTabSpace(t,"zz");gBrowser.selectedTab=t;await w(300);const at=t.index;
  S.closeTabSafely(t);await w(500);const f=gBrowser.tabs.find(x=>S.tabSpace(x)==="zz")||gBrowser.selectedTab;say(S.tabSpace(f)==="zz"&&S.isNewTabPage(f)&&f.index===at,"closing a space's only tab puts a new tab in its place "+at+" "+f.index);
  gBrowser.selectedTab=gBrowser.tabs.find(x=>x!==f);S.setSpaces(o);await w(1800);await reset(); }
{ const t=Array.from({length:13},(_,i)=>add(i));await w(1500);const a=names();
  S.closeWithUndo(t,n=>n+" tabs closed!");await w(600);undo();await w(2500);say(names()===a,"close others: 13 back"+(names()===a?"":"\n  "+a+"\n  "+names()));
  await reset(); }
{ const t=add(3);await w(800);S.setFolders([{id:"fy",name:"K",spaceId:S.currentSpaceId(),open:true}]);S.setTabFolder(t,"fy");
  S.deleteFolder("fy",false);await w(400);say(gBrowser.tabs.includes(t)&&S.tabFolder(t)===""&&!S.folders().length,"delete folder, keep tabs"); }
await w(300);say(Services.prefs.getIntPref("browser.sessionstore.max_tabs_undo")===LIMIT,"limit is back to normal");
return out.join("\n")+"\n"+(bad?bad+" FAILED":"ALL PASSED")
