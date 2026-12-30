const S=FolioSidebar,w=ms=>new Promise(r=>setTimeout(r,ms)),sp=Services.scriptSecurityManager.getSystemPrincipal(),P=Services.prefs;
const H="http://localhost:8941/",ic=n=>H+"ic/"+n+"@2x.png";
P.setStringPref("folio.essentials.urls",JSON.stringify([["https://github.com/",[139,148,158],""],["https://www.youtube.com/",[255,0,51],ic("youtube-com")],["https://www.reddit.com/",[255,69,0],ic("reddit-com")],["https://www.wikipedia.org/",[150,150,150],ic("wikipedia-org")],["https://duckduckgo.com/",[222,88,51],H+"ic/duckduckgo-com@2x.svg"],["https://www.facebook.com/",[24,119,242],ic("facebook-com")]].map(([url,color,icon])=>icon?{url,color,icon}:{url,color})));
const add=(u,o={})=>gBrowser.addTab(u,{triggeringPrincipal:sp,...o});
const real=["folio/index.html","folio/benchmarks.html","folio/changelog.html","portfolio/index.html","folio/arc.html","folio/changelog-phone.html"].map(u=>add(H+u));
const page=(t,i)=>add(`data:text/html,<link rel=icon href="${i?ic(i):""}"><title>${t}</title><body style="font:40px sans-serif;margin:60px;background:%23fafafa"><h1>${t}</h1>`);
const more=[["Lecture notes","google-com"],["Saturn - Wikipedia","wikipedia-org"],["Best lens for portraits","reddit-com"],["Lofi mix for studying","youtube-com"],["Weather this week","bing-com"],["Used laptops near me","ebay"],["World news","bbc-uk"],["Desk lamp","amazon"],["Recipes for tonight","google-com"],["Flight search","google-com"],["Linux 7.3 discussion","reddit-com"],["Fourier transform explained","youtube-com"],["Alan Turing - Wikipedia","wikipedia-org"],["Handmade mugs","etsy"]].map(a=>page(...a));
await w(6000);
gBrowser.pinTab(more[0]);gBrowser.pinTab(real[3]);gBrowser.pinTab(more[4]);
S.newFolderFrom(more[1],more[12]);S.moveToFolder(more[11],S.tabFolder(more[1]));await w(80);S.newFolderFrom(more[7],more[5]);
const F=S.folders();["Study","Shopping"].forEach((n,i)=>F[i]&&(F[i].name=n));S.setFolders(F);
for(const t of [real[4],real[2],real[1],real[3],real[5],real[0]]){gBrowser.selectedTab=t;await w(900)}
S.renderTabs();await w(500);return JSON.stringify({tabs:gBrowser.tabs.length,folders:S.folders().map(f=>f.name)});
