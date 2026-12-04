import json, urllib.request, urllib.parse, urllib.error, time
from pathlib import Path
rows=json.loads(Path("catalog.json").read_text())
out=[]
for row in rows:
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
    out.append(item)
    time.sleep(0.5)
Path("catalog-check.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
from collections import Counter
print(Counter(x["status"] for x in out))
print("HTTP status breakdown:", Counter(x.get("http") for x in out if "http" in x))
for x in out:
    if x["status"] != "metadata_available":
        print("REVIEW", x["videoId"], x.get("http", x.get("error")), x["name"])
print("Metadata availability does not establish regional playback, rights or full-film status.")
