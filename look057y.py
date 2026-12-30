# Part y: real sites with the full ad-block lists. No account, nothing typed. With "s" = public 0.5.4b, to compare (a site can also refuse GitHub's computers).
exec(open("look057g.py",encoding="utf8").read().split("def part_g")[0])
def see(m,k,js,name):
    try: here(m); rec(k,m.js(js,True))
    except Exception as e: rec(k,"SCRIPT ERROR "+str(e)[:200])
    shot(name)
def part_y():
    m=fresh("y1","Services.prefs.setIntPref('media.autoplay.default',0);"); time.sleep(8)
    go=lambda u,ms: m.js(HEAD+f"await open('{u}',{ms});return 1")
    go("https://www.youtube.com/watch?v=jNQXAC9IVRw",14000)
    see(m,"youtube",r"""const w=ms=>new Promise(r=>setTimeout(r,ms)),v=document.querySelector('video');if(!v)return 'FAIL no video | '+document.title+' | '+document.body.innerText.slice(0,200);v.muted=true;v.play().catch(()=>{});await w(3000);const a=v.currentTime;await w(4000);const b=v.currentTime;
const cc=document.querySelector('.ytp-subtitles-button');let cap='no captions button';if(cc){if(cc.getAttribute('aria-pressed')!=='true')cc.click();cap='';for(let i=0;i<24&&!cap;i++){await w(500);cap=document.querySelector('.ytp-caption-segment')?.textContent||''}}
const wall=/ad ?blockers? (are|is) not allowed|Sign in to confirm/i.exec(document.body.innerText)?.[0]||'';return (b>a+1&&!wall?'ok   ':'FAIL ')+'played '+a.toFixed(1)+' > '+b.toFixed(1)+' of '+v.duration+' | captions: '+(cap||'NONE SHOWN')+' | message: '+(wall||'none')""","y-youtube")
    go("https://web.whatsapp.com/",15000); see(m,"whatsapp","const c=document.querySelector('canvas');return (c?'ok   ':'FAIL ')+'QR '+(c?c.width+'x'+c.height:'missing')+' | '+document.body.innerText.slice(0,160)","y-whatsapp")
    go("https://accounts.google.com/",9000); see(m,"google sign-in","const i=document.querySelector('input[type=email]'),r=i?.getBoundingClientRect();return (r?.width>50?'ok   ':'FAIL ')+location.host+' | '+document.body.innerText.slice(0,160)","y-google")
    for u,sel in (("https://www.reddit.com/r/firefox/","shreddit-post,article"),("https://github.com/mozilla/gecko-dev","table,[role=grid]"),("https://www.bbc.com/news","h2"),("https://en.wikipedia.org/wiki/Firefox","#mw-content-text p")):
        go(u,8000); n=u.split("/")[2]; see(m,n,"const n=document.querySelectorAll('"+sel+"').length;return (n?'ok   ':'FAIL ')+n+' parts | '+document.title+' | scroll '+getComputedStyle(document.body).overflowY","y-"+n)
