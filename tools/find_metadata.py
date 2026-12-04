import json, urllib.parse, urllib.request, time, re
from pathlib import Path
catalog=json.loads(Path("catalog.json").read_text())
if isinstance(catalog,dict): catalog=catalog.get("titles",catalog.get("films",[]))
results=[]
for t in catalog[:30]:
    lang={"SK":"sk","CZ":"cs","HU":"hu"}.get(t.get("lang"),"sk")
    params=dict(action="wbsearchentities",search=t["name"],language=lang,format="json",limit=5)
    try:
        req=urllib.request.Request("https://www.wikidata.org/w/api.php?"+urllib.parse.urlencode(params),headers={"User-Agent":"FreeKinoMetadata/1.0 (https://github.com/1987sgal-cell/FreeKino)"})
        with urllib.request.urlopen(req,timeout=15) as response: data=json.load(response)
        candidates=[{"id":x["id"],"label":x.get("label"),"description":x.get("description")} for x in data.get("search",[]) if re.fullmatch(r"Q\d+",x.get("id",""))]
        results.append({"film_id":t["id"],"name":t["name"],"candidates":candidates,"reviewed":False})
    except Exception as e:
        print(t["name"],str(e))
    time.sleep(1)
Path("metadata-candidates.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
print("Processed:",len(results))
print("With candidates:",sum(bool(x["candidates"]) for x in results))
for row in results:
    print("CANDIDATE",json.dumps(row,ensure_ascii=False))
