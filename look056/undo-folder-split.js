// A folder (or "close others") with a split view in it: Undo brings back the tabs, the split with its layout, and leaves the same tab in front.
// Needs http://localhost:8942/0.html .. 15.html
const w=ms=>new Promise(r=>setTimeout(r,ms)),P=Services.scriptSecurityManager.getSystemPrincipal(),S=FolioSidebar,F=FolioSplit,out=[];let bad=0;
const say=(ok,m)=>{if(!ok)bad++;out.push((ok?"ok   ":"FAIL ")+m)};
const U="http://localhost:8942/",add=n=>gBrowser.addTab(U+n+".html",{triggeringPrincipal:P});
const url=t=>t.linkedBrowser.currentURI.spec.replace(U,"").replace(".html","");
const names=()=>[...gBrowser.tabs].map(t=>url(t)+"/"+S.tabFolder(t)+"/"+F.panesOf(t).map(url).join("+")).join(" ");
const undo=()=>document.querySelector("#folio-notice .folio-notice-btn")?.click();
const reset=async()=>{for(const x of [...gBrowser.tabs].slice(1))gBrowser.removeTab(x);S.setFolders([]);await w(400)};
for(const how of ["folder","others"])for(const [n,lay] of [[2,"columns"],[2,"rows"],[4,"grid"]])for(const front of ["split","folder tab","outside"]){
  if(how==="others"&&front!=="outside")continue;
  const keep=add(15),t=Array.from({length:n+2},(_,i)=>add(i));await w(1300);
  S.setFolders([{id:"fx",name:"Mine",spaceId:S.currentSpaceId(),open:true}]);if(how==="folder")for(const x of t)S.setTabFolder(x,"fx");
  await F.arrange(t.slice(1,1+n),lay,t[1]);await w(500);
  gBrowser.selectedTab=front==="split"?t[2]:front==="outside"?keep:t[0];await w(400);
  const a=names(),sel=url(gBrowser.selectedTab),id=`${how}, ${lay} of ${n}, in front: ${front}`;
  if(how==="folder")S.deleteFolder("fx",true);else S.closeWithUndo(t,c=>c+" tabs closed!");await w(800);
  undo();await w(2600);
  const b=names();say(a===b,id+": tabs and split back"+(a===b?"":"\n  "+a+"\n  "+b));
  say(url(gBrowser.selectedTab)===sel,"  same tab in front "+sel+" "+url(gBrowser.selectedTab));say(F.layout===lay,"  layout "+F.layout);
  await reset();
}
return out.join("\n")+"\n"+(bad?bad+" FAILED":"ALL PASSED")
