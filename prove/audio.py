"""Controlla che l'audio vero risponda: tre puntate per ogni podcast, richiesta parziale come fa iPhone."""
import json, urllib.request, collections, concurrent.futures as cf
B = "https://robertoermanni-hue.github.io/emma-crimecast/data/"
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"
get = lambda u: json.load(urllib.request.urlopen(u, timeout=40))
def probe(x):
    nome, quale, url = x
    err = ""
    for _ in range(2):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA, "Range": "bytes=0-1"}), timeout=40)
            t = r.headers.get("content-type", "")
            ok = r.status == 206 and (t.startswith("audio") or "octet" in t) and r.geturl().startswith("https")
            return nome, quale, ok, "%s %s %s" % (r.status, t, r.geturl().split("/")[2])
        except Exception as e:
            err = "%s %s" % (type(e).__name__, getattr(e, "code", ""))
    return nome, quale, False, err
todo = []
for s in get(B + "index.json")["shows"]:
    e = get(B + "%d.json" % s["id"])
    todo += [(s["nome"], q, e[i]["u"]) for q, i in (("nuova", -1), ("media", len(e) // 2), ("prima", 0))]
with cf.ThreadPoolExecutor(6) as p:
    res = list(p.map(probe, todo))
print("AUDIO ok %d su %d" % (sum(r[2] for r in res), len(res)))
for r in res:
    if not r[2]:
        print("AUDIO NO |", r[0], "|", r[1], "|", r[3])
