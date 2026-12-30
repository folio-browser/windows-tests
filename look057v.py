# Part v: the AI assistant's keys arrive ONCE. No Marionette: Folio runs as a person runs it, an MCP client talks to its own server.
# Public 0.5.4b (letter s) must FAIL "one press = one key"; it sent keys twice to pages that do not cancel them.
import json,urllib.request
PAGE="""<!doctype html><title>keys</title><input id=a aria-label=Chat><input id=b aria-label=Quiet><p id=o></p><script>
let n={a:0,b:0,up:0,sent:0};const show=()=>o.textContent='a='+n.a+' b='+n.b+' up='+n.up+' sent='+n.sent;
a.onkeydown=e=>{if(e.key==='ArrowDown')n.a++;if(e.key==='Enter')n.sent++;show()};a.onkeyup=e=>{if(e.key==='ArrowDown')n.up++;show()};
b.onkeydown=e=>{if(e.key==='ArrowDown'){n.b++;e.preventDefault()}show()};show()</script>"""
def part_v():
    kill(); prof=r"C:\v1"; os.makedirs(prof,exist_ok=True); os.makedirs("vpage",exist_ok=True); open("vpage/index.html","w").write(PAGE)
    subprocess.Popen([sys.executable,"-m","http.server","8971","--bind","127.0.0.1"],cwd="vpage")
    open(prof+r"\user.js","w").write('user_pref("folio.welcome.completed", true);\nuser_pref("folio.ai.claude", true);\nuser_pref("folio.ai.token", "wintesttoken");\nuser_pref("browser.shell.checkDefaultBrowser", false);\nuser_pref("folio.updates.check", false);\nuser_pref("app.update.enabled", false);\n')
    subprocess.Popen([L.EXE,"-no-remote","-profile",prof]); time.sleep(22); i=[0]
    def tool(name,**a):
        i[0]+=1; b=json.dumps({"jsonrpc":"2.0","id":i[0],"method":"tools/call","params":{"name":name,"arguments":a}}).encode()
        r=json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:47821/mcp",b,{"Authorization":"Bearer wintesttoken","Content-Type":"application/json"}),timeout=60))
        return r["result"]["content"][0].get("text","") if "result" in r else "ERROR "+json.dumps(r)[:300]
    try:
        tab=json.loads(tool("tab_open",url="http://127.0.0.1:8971/",show=True))["tab"]; time.sleep(2); pg=tool("read_page",tab=tab)
        ref=lambda n:[l for l in pg.splitlines() if '"'+n+'"' in l][0].split("]")[0].split("[")[1]
        counts=lambda:dict((k,int(v)) for k,v in re.findall(r"(\w+)=(\d+)",tool("get_text",tab=tab)))
        ok=lambda n,c,x:rec(("PASS " if c else "FAIL ")+n,x)
        tool("click",tab=tab,ref=ref("Chat"))
        for k in range(3): tool("press_key",tab=tab,keys="ArrowDown"); time.sleep(.4)
        c=counts(); ok("3 presses = 3 keys on a page that lets them through",c.get("a")==3,c); ok("3 key releases",c.get("up")==3,c)
        tool("click",tab=tab,ref=ref("Quiet"))
        for k in range(3): tool("press_key",tab=tab,keys="ArrowDown"); time.sleep(.4)
        c=counts(); ok("3 presses = 3 keys on a page that stops them",c.get("b")==3,c)
        rec("typed",tool("type",tab=tab,ref=ref("Chat"),text="hello",submit=True)[:200]); time.sleep(.6)
        c=counts(); ok("type + Enter sends one message",c.get("sent")==1,c); shot("v-keys")
    except Exception as e: rec("FAIL agent keys",repr(e)[:400])
    kill()
