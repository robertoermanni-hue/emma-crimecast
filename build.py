"""Scarica i podcast elencati in shows.json e scrive data/. Gira ogni giorno su GitHub."""
import json, os, sys, time, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

IT = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Crimecast/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read()

def seconds(s):
    try:
        n = 0
        for p in (s or "").split(":"):
            n = n * 60 + int(float(p))
        return n
    except ValueError:
        return 0

def from_rss(url):
    eps = []
    for it in ET.fromstring(get(url)).iter("item"):
        enc = it.find("enclosure")
        if enc is None or not enc.get("url", "").startswith("http"):
            continue
        if not enc.get("type", "audio").startswith("audio"):
            continue
        try:
            d = parsedate_to_datetime(it.findtext("pubDate")).astimezone(timezone.utc).isoformat()
        except (TypeError, ValueError):
            d = ""
        eps.append({"t": (it.findtext("title") or "Senza titolo").strip(), "u": enc.get("url"),
                    "d": d[:19], "s": seconds(it.findtext(IT + "duration"))})
    return eps

def build(show):
    res = json.loads(get("https://itunes.apple.com/lookup?id=%d&country=IT&media=podcast&entity=podcastEpisode&limit=200" % show["id"]))["results"]
    info = next(r for r in res if r.get("kind") == "podcast")
    apple = [{"t": r["trackName"], "u": r["episodeUrl"], "d": r.get("releaseDate", "")[:19],
              "s": r.get("trackTimeMillis", 0) // 1000}
             for r in res if r.get("wrapperType") == "podcastEpisode"
             and r.get("episodeUrl") and r.get("episodeContentType", "audio") == "audio"]
    eps, src = apple, "apple"
    try:  # il feed dell'autore contiene anche le puntate oltre le 200 di Apple
        rss = from_rss(info["feedUrl"])
        if len(rss) >= len(apple):
            eps, src = rss, "rss"
    except Exception as e:
        print("  feed non letto:", show["nome"], type(e).__name__)
    seen, clean = set(), []
    for e in sorted(eps, key=lambda e: e["d"]):
        e["u"] = e["u"].replace("http://", "https://", 1)
        if e["u"] not in seen:
            seen.add(e["u"]); clean.append(e)
    meta = {"id": show["id"], "nome": info["collectionName"], "autore": info.get("artistName", ""),
            "img": info.get("artworkUrl600", ""), "n": len(clean), "ultima": clean[-1]["d"] if clean else ""}
    return meta, clean, src

os.makedirs("data", exist_ok=True)
index = []
for show in json.load(open("shows.json", encoding="utf-8")):
    try:
        meta, eps, src = build(show)
        if eps:
            json.dump(eps, open("data/%d.json" % show["id"], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
            index.append(meta)
            print(len(eps), src, meta["nome"])
    except Exception as e:
        print("SALTATO", show["nome"], type(e).__name__, e)
        old = "data/%d.json" % show["id"]
        if os.path.exists(old) and os.path.exists("data/index.json"):
            index += [m for m in json.load(open("data/index.json"))["shows"] if m["id"] == show["id"]]
    time.sleep(3.5)  # Apple chiede circa 20 richieste al minuto
if len(index) < 10:
    sys.exit("Troppo pochi podcast: non pubblico.")
json.dump({"aggiornato": datetime.now(timezone.utc).isoformat()[:19], "shows": index},
          open("data/index.json", "w", encoding="utf-8"), ensure_ascii=False)
