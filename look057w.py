"""Part w: the contributors' fixes ported on 2026-12-29 (toolbar, space form, engine menu, see-through), on real Windows."""
import functools
def part_w():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a): pass
    threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1",8958),functools.partial(Q,directory=os.path.abspath("look056/port"))).serve_forever,daemon=True).start()
    P=lambda n:open("look056/port/"+n,encoding="utf8").read()
    m=fresh("w1"); shot("w0-default")
    run("w toolbar sizes",m,P("ui1.js")); shot("w1-toolbar")
    run("w space form over icons",m,P("ui2.js")); shot("w2-space-form")
    run("w space form, engine menu",m,P("ui3.js")); shot("w3-engine-menu")
    m=fresh("w2"); run("w see-through styles",m,P("st1.js"))
    run("w see-through on",m,P("d1.js")); shot("w4-see-on"); run("w see-through off",m,P("d2.js")); shot("w5-see-off")
