import json, datetime, urllib.request, email.utils, xml.etree.ElementTree as ET
FEEDS = {"F1": ("BBC Sport", "https://feeds.bbci.co.uk/sport/formula1/rss.xml"),
 "Gaming": ("Eurogamer", "https://www.eurogamer.net/feed"),
 "Tech": ("BBC News", "https://feeds.bbci.co.uk/news/technology/rss.xml"),
 "Entertainment": ("BBC News", "https://feeds.bbci.co.uk/news/entertainment_and_arts/rss.xml"),
 "Football": ("BBC Sport", "https://feeds.bbci.co.uk/sport/football/rss.xml")}
API = "https://api.jolpi.ca/ergast/f1/"
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "gridwatch/1.0"})
    return urllib.request.urlopen(req, timeout=30).read()
def feed(source, url):
    out = []
    for i in ET.fromstring(get(url)).iter("item"):
        date = i.findtext("pubDate")
        out.append({"title": (i.findtext("title") or "").strip(), "link": (i.findtext("link") or "").strip(), "source": source,
          "time": email.utils.parsedate_to_datetime(date).isoformat() if date else None})
    return out[:12]
def api(path):
    return json.loads(get(API + path))["MRData"]
data = {"updated": datetime.datetime.now(datetime.timezone.utc).isoformat(), "news": {}, "f1": {}}
for name, (source, url) in FEEDS.items():
    try: data["news"][name] = feed(source, url)
    except Exception as e: print(name, "failed:", e); data["news"][name] = []
def part(key, fn):
    try: data["f1"][key] = fn()
    except Exception as e: print(key, "failed:", e); data["f1"][key] = []
part("races", lambda: api("current.json")["RaceTable"]["Races"])
part("drivers", lambda: api("current/driverstandings.json")["StandingsTable"]["StandingsLists"][0]["DriverStandings"])
part("teams", lambda: api("current/constructorstandings.json")["StandingsTable"]["StandingsLists"][0]["ConstructorStandings"])
part("last", lambda: api("current/last/results.json")["RaceTable"]["Races"])
if not any(data["news"].values()): raise SystemExit("No news fetched; keeping the old site")
import os
html = open("index.html").read().replace("/*DATA*/null", json.dumps(data).replace("<", "\\u003c"))
os.makedirs("site", exist_ok=True)
open("site/index.html", "w").write(html)
