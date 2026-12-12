# Created and owned by Shoukhin.
import json,re
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}",x):raise ValueError("invalid identifier")
    return x
def num(x,lo=0,hi=10**12):
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid integer")
    return x
def rows(x,limit=1000):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("invalid list")
    return x
def text(x,limit=2000):
    if not isinstance(x,str) or not x.strip() or len(x)>limit:raise ValueError("invalid text")
    return x
import html
def run(d):
    now=num(d["as_of"]);age=num(d["max_age"],1,86400*365);seen=set();out=[]
    for x in rows(d["services"],1000):
        i=ident(x["id"]);g=ident(x["group"]);t=x["at"];h=x["healthy"];note=x.get("note","")
        if i in seen or not isinstance(note,str) or len(note)>500 or any(ord(c)<32 for c in note):raise ValueError("invalid service")
        seen.add(i)
        if t is None:
            if h is not None:raise ValueError("unknown observation")
            state="unknown"
        else:
            num(t,0,now)
            if type(h) is not bool:raise ValueError("invalid health")
            state="stale" if now-t>age else "up" if h else "down"
        out.append({"id":i,"group":g,"state":state,"at":t,"note":note})
    out.sort(key=lambda x:(x["group"],x["id"]))
    counts={s:sum(x["state"]==s for x in out) for s in ("up","down","stale","unknown")}
    return {"as_of":now,"counts":counts,"services":out}
def render(d):
    r=run(d);esc=lambda x:html.escape(str(x),quote=True)
    cards="".join(f'<span class="card {s}">{esc(s.title())}: {n}</span>' for s,n in r["counts"].items())
    body="".join(f'<tr data-state="{x["state"]}"><td>{esc(x["group"])}</td><td>{esc(x["id"])}</td><td class="{x["state"]}">{esc(x["state"])}</td><td>{esc(x["at"] if x["at"] is not None else "Not observed")}</td><td>{esc(x["note"])}</td></tr>' for x in r["services"])
    return '<!doctype html><html lang="en"><meta charset="utf-8"><title>NetOps Command Center</title><style>body{font:16px system-ui;margin:24px;color:#173047}table{border-collapse:collapse;width:100%}td,th{padding:10px;border-bottom:1px solid #cbd5e1;text-align:left}.card{display:inline-block;padding:12px;border:1px solid #cbd5e1;margin:4px;border-radius:6px}.up{color:#167044}.down{color:#aa2222}.stale{color:#805500}.unknown{color:#596579}</style><h1>NetOps Command Center</h1><p>Supplied observation snapshot: '+str(r["as_of"])+'</p><section>'+cards+'</section><label>Status <select id="status"><option>all</option><option>up</option><option>down</option><option>stale</option><option>unknown</option></select></label><table><thead><tr><th>Group</th><th>Service</th><th>Status</th><th>Observed</th><th>Note</th></tr></thead><tbody>'+body+'</tbody></table><footer>Created and owned by Shoukhin.</footer><script>document.getElementById("status").addEventListener("change",e=>{for(const row of document.querySelectorAll("tbody tr"))row.hidden=e.target.value!=="all"&&row.dataset.state!==e.target.value});</script></html>'
