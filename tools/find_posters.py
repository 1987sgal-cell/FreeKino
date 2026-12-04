import json, urllib.request, urllib.parse, time
from pathlib import Path
rows=json.loads(Path("catalog.json").read_text())
out=[]
for row in rows:
    year=row.get("description","")[:4]
    query='intitle:"'+row["name"].replace('"','')+'" filetype:bitmap '+(year if year.isdigit() else "")
    params={"action":"query","generator":"search","gsrsearch":query,"gsrnamespace":6,"gsrlimit":3,"prop":"imageinfo","iiprop":"url|extmetadata","format":"json"}
    try:
        req=urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(params),headers={"User-Agent":"FreeKinoPosterReview/1.0 (https://github.com/1987sgal-cell/FreeKino)"})
        with urllib.request.urlopen(req,timeout=15) as response:
            data=json.load(response)
        for page in data.get("query",{}).get("pages",{}).values():
            info=page.get("imageinfo",[{}])[0]
            if not (info.get("url") or "").lower().endswith((".jpg",".jpeg",".png",".webp")):
                continue
            meta=info.get("extmetadata",{})
            get=lambda k:meta.get(k,{}).get("value","")
            out.append({"id":row["id"],"film":row["name"],"file":page.get("title"),"url":info.get("url"),"source":info.get("descriptionurl"),"license":get("LicenseShortName"),"author":get("Artist"),"approved":False})
    except Exception as e:
        print(row["id"],type(e).__name__)
    time.sleep(0.5)
Path("poster-candidates.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
print("Candidates requiring human review:",len(out))
