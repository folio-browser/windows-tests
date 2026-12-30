# Part k: clock sizes measured in the VISIBLE new tab (small < medium < large), and what a page's own script sees with Strict privacy on.
exec(open("look057g.py",encoding="utf8").read().split("def part_g")[0])
SIZE="const h=document.querySelector('.clock'),t=h.querySelector('.time').getBoundingClientRect(),r=h.getBoundingClientRect();return [h.dataset.face,h.dataset.size,document.visibilityState,t.width,t.height,r.x>=0&&r.y>=0&&r.right<=innerWidth&&r.bottom<=innerHeight]"
def part_k():
    m=fresh("k1"); m.js(HEAD+"await open('about:folio-newtab');return 1"); here(m); res=[]; bad=0
    for f in "thin stack wide serif dots flip dial words hollow".split():
        got=[]
        for z in "sml":
            m.js(f"Services.prefs.setStringPref('folio.newtab.clockFace','{f}');Services.prefs.setStringPref('folio.newtab.clockSize','{z}');return 1"); time.sleep(.9)
            v=m.js(SIZE,True); got.append(v)
            if z=="l": shot("large-"+f)
        w=[g[3] for g in got]; ok=all(g[0]==f and g[1]==z and g[2]=="visible" and g[5] for g,z in zip(got,"sml")) and w[0]*1.1<w[1] and w[1]*1.1<w[2]
        bad+=not ok; res.append(("ok   " if ok else "FAIL ")+f+" "+" / ".join(f"{g[3]:.0f}x{g[4]:.0f}" for g in got)+("" if ok else " "+str(got)))
    rec("clock sizes S/M/L",f"{bad} bad\n"+"\n".join(res))
    PG["/me"]="<title>wait</title><script>const s=()=>document.title=[Intl.DateTimeFormat().resolvedOptions().timeZone,new Date(2026,6,1).getTimezoneOffset(),innerWidth+'x'+innerHeight,screen.width+'x'+screen.height,matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'].join(' | ');setTimeout(s,1500)</script>me"
    see=HEAD+"const t=await open(U+'/me',3500);return t.linkedBrowser.contentTitle"
    subprocess.run(["tzutil","/s","Tokyo Standard Time"],capture_output=True)
    m=fresh("k2"); a=m.js(see); m.js(HEAD+"await open('about:folio#privacy',3500);return 1"); here(m)
    m.js("const b=[...document.querySelectorAll('[role=switch]')].find(b=>b.querySelector('.row-label')?.textContent==='Strict privacy');b.click();await new Promise(r=>setTimeout(r,800));return 1",True)
    b=m.js(see); rec("strict seen by the page itself",("ok   " if "Tokyo" in a and "Tokyo" not in b and "| -540 |" not in b else "FAIL ")+"off: "+a+"\non:  "+b)
    subprocess.run(["tzutil","/s","UTC"],capture_output=True)
