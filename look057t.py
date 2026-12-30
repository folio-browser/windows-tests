# Part t: first-start tour, import from a made-up Brave profile, Back, import again. Nothing may arrive twice.
exec(open("look057p.py",encoding="utf8").read())
def bookmarks():
    de=os.path.join(os.environ["LOCALAPPDATA"],"BraveSoftware","Brave-Browser","User Data","Default")
    kids=[{"date_added":"13380000000000000","id":str(10+i),"name":f"Mark {i}","type":"url","url":f"https://mark{i}.example/"} for i in range(4)]
    f=lambda n,i,c:{"children":c,"date_added":"13380000000000000","id":str(i),"name":n,"type":"folder"}
    json.dump({"checksum":"","roots":{"bookmark_bar":f("Bookmarks bar",1,kids[:3]),"other":f("Other bookmarks",2,kids[3:]),"synced":f("Mobile bookmarks",3,[])},"version":1},open(os.path.join(de,"Bookmarks"),"w"))
TOUR=W+"""const t=w.gBrowser.addTab('chrome://browser/content/folio-welcome/index.html',{triggeringPrincipal:Services.scriptSecurityManager.getSystemPrincipal()});w.gBrowser.selectedTab=t;await wait(3000);
const d=()=>t.linkedBrowser.contentDocument,$=i=>d().getElementById(i),out={};
const until=async(f,ms=20000)=>{for(const e=Date.now()+ms;Date.now()<e;await wait(200)){try{const v=f();if(v)return v}catch(e){}}return null};
const title=()=>$('step-title').textContent, ready=()=>$('nav')&&$('nav').style.visibility!=='hidden'&&!$('next').disabled;
const count=async()=>{const n={};for(let i=0;i<4;i++){let k=0;await PlacesUtils.bookmarks.fetch({url:'https://mark'+i+'.example/'},()=>k++);n['mark'+i]=k}return {marks:n,logins:(await Services.logins.getAllLogins()).length}};
$('go').click();out.first=await until(()=>ready()&&title());
const pick=async()=>{const b=await until(()=>[...d().querySelectorAll('.tile')].find(x=>/Brave/.test(x.textContent)));if(!b)return 'no Brave tile: '+[...d().querySelectorAll('.tile')].map(x=>x.textContent);await wait(900);b.click();await wait(400);return [...d().querySelectorAll('.pill')].map(p=>p.textContent+':'+p.getAttribute('aria-pressed')).join()};
const go=async b=>{const was=title();await wait(700);$(b).click();return until(()=>title()&&title()!==was&&ready()&&title())};
out.pills=await pick();out.second=await go('next');out.once=await count();
out.back=await go('back');out.pillsAgain=await pick();out.again=await go('next');out.twice=await count();return JSON.stringify(out)"""
def part_t():
    fake([0,0],"brave"); bookmarks(); m=fresh("t1"); run("tour import",m,TOUR); shot("tour")
    try: o=json.loads(R["tour import"]); a,b=o["once"],o["twice"]; ok=a==b and set(a["marks"].values())=={1} and a["logins"]==2
    except Exception as e: ok=False; b=repr(e)
    rec("tour imports once",("ok   " if ok else "FAIL ")+str(b))
