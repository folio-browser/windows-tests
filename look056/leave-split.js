// Leaving a split must show the other tab at full size, coming back must show every pane, and undo must rebuild it.
// 0.5.4b failed this for every grid (the other tab was hidden). Serve any page as http://localhost:8931/plain.html.
const w=ms=>new Promise(r=>setTimeout(r,ms)),P=Services.scriptSecurityManager.getSystemPrincipal(),F=FolioSplit,out=[];let bad=0;
const U="http://localhost:8931/plain.html?",add=n=>gBrowser.addTab(U+n,{triggeringPrincipal:P});
const box=t=>{const r=gBrowser.getPanel(t.linkedBrowser).getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(Math.round)};
const full=()=>{const r=gBrowser.tabpanels.getBoundingClientRect();return r.width*r.height};
const say=(ok,m)=>{if(!ok)bad++;out.push((ok?"ok   ":"FAIL ")+m)};
const seen=t=>{const b=box(t);return b[2]*b[3]>full()*.9&&t.linkedBrowser.currentURI.spec.startsWith(U)};
const panes=ts=>{const b=ts.map(box),a=b.reduce((s,x)=>s+x[2]*x[3],0);return b.every(x=>x[2]>50&&x[3]>50)&&a>full()*.8&&a<=full()*1.01&&new Set(b.map(x=>x[0]+","+x[1])).size===ts.length};
for(const [lay,n] of [["columns",2],["columns",4],["rows",3],["grid",3],["grid-left",3],["grid-top",3],["grid",4]]){
  const other=add(9),t=Array.from({length:n},(_,i)=>add(i+1));await w(500);
  gBrowser.selectedTab=t[0];await F.arrange(t,lay,t[0]);await w(400);say(panes(t),lay+n+" panes");
  gBrowser.selectedTab=other;await w(450);say(seen(other),lay+n+" switch to another tab "+box(other));
  const nu=add(8);gBrowser.selectedTab=nu;await w(450);say(seen(nu),lay+n+" new tab");
  gBrowser.selectedTab=t[n-1];await w(450);say(panes(t),lay+n+" back to the split");
  gBrowser.removeTab(t[1]);await w(500);const back=SessionStore.undoCloseTab(window,0);await w(900);
  const cur=F.current();say(cur.length===n&&cur[1]===back&&panes(cur)&&cur.every(x=>x.linkedBrowser.currentURI.spec.startsWith(U)),lay+n+" close and undo");
  for(const x of [...gBrowser.tabs])if(x!==gBrowser.tabs[0])gBrowser.removeTab(x);await w(200);
}
return out.join("\n")+"\n"+(bad?bad+" FAILED":"ALL PASSED")
