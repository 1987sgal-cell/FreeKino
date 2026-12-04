import json, urllib.request, urllib.parse, urllib.error, time
from pathlib import Path
rows=json.loads(Path("catalog.json").read_text())
from concurrent.futures import ThreadPoolExecutor

def check(row):
    vid=row["videoId"]
    url="https://www.youtube.com/oembed?"+urllib.parse.urlencode({"url":"https://www.youtube.com/watch?v="+vid,"format":"json"})
    item={"id":row["id"],"videoId":vid,"name":row["name"]}
    try:
        with urllib.request.urlopen(url,timeout=10) as response:
            meta=json.load(response)
        item.update(status="metadata_available",title=meta.get("title"),author=meta.get("author_name"))
    except urllib.error.HTTPError as e:
        item.update(status="review_required",http=e.code)
    except Exception as e:
        item.update(status="unknown",error=type(e).__name__)
    item["dubbedLanguage"]=row.get("dubbedLanguage")
    if item["status"]=="metadata_available":
        import re, unicodedata
        def norm(s):
            return re.sub(r"[^a-z0-9]+"," ",unicodedata.normalize("NFKD",s or "").encode("ascii","ignore").decode().lower()).strip()
        item["title_match"]=bool(norm(row["name"]) and norm(row["name"]) in norm(item.get("title")))
    return item

with ThreadPoolExecutor(max_workers=5) as pool:
    out=list(pool.map(check,rows))
Path("catalog-check.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
from collections import Counter
print(Counter(x["status"] for x in out))
print("HTTP status breakdown:", Counter(x.get("http") for x in out if "http" in x))
for x in out:
    if x["status"] != "metadata_available":
        print("REVIEW", x["videoId"], x.get("http", x.get("error")), x["name"])
print("Metadata availability does not establish regional playback, rights or full-film status.")

for x in out:
    if x.get("dubbedLanguage") or x.get("title_match") is False:
        print("DETAIL",json.dumps(x,ensure_ascii=False))
print("Dubbing labels are catalog claims, not verified audio.")
