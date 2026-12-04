import json, urllib.parse, urllib.request, time, re
from pathlib import Path
catalog=json.loads(Path("catalog.json").read_text())
if isinstance(catalog,dict): catalog=catalog.get("titles",catalog.get("films",[]))
results=[]
import unicodedata
def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD",s.casefold()) if c.isalnum() and not unicodedata.combining(c))
for t in catalog:
    lang={"SK":"sk","CZ":"cs","HU":"hu"}.get(t.get("lang"),"sk")
    params=dict(action="wbsearchentities",search=t["name"],language=lang,format="json",limit=5)
    try:
        req=urllib.request.Request("https://www.wikidata.org/w/api.php?"+urllib.parse.urlencode(params),headers={"User-Agent":"FreeKinoMetadata/1.0 (https://github.com/1987sgal-cell/FreeKino)"})
        with urllib.request.urlopen(req,timeout=15) as response: data=json.load(response)
        candidates=[{"id":x["id"],"label":x.get("label"),"description":x.get("description")} for x in data.get("search",[]) if re.fullmatch(r"Q\d+",x.get("id",""))]
        year=re.match(r"^(\d{4})",t.get("description",""))
        year=year.group(1) if year else None
        for c in candidates:
            desc=c.get("description") or ""
            c["film_hint"]=bool(re.search(r"\bfilm\b",desc,re.I))
            c["year_match"]=bool(year and re.search(r"\b"+year+r"\b",desc))
            c["title_match"]=norm(c.get("label") or "")==norm(t["name"])
            c["priority"]=c["film_hint"] and c["year_match"] and c["title_match"]
        candidates.sort(key=lambda c:(c["priority"],c["film_hint"],c["year_match"]),reverse=True)
        results.append({"film_id":t["id"],"name":t["name"],"catalog_year":year,"candidates":candidates,"reviewed":False})
    except Exception as e:
        print(t["name"],str(e))
    time.sleep(1)
Path("metadata-candidates.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
print("Processed:",len(results))
print("With candidates:",sum(bool(x["candidates"]) for x in results))
print("Unique priority matches:",sum(sum(c["priority"] for c in x["candidates"])==1 for x in results))
for row in results:
    print("CANDIDATE",json.dumps(row,ensure_ascii=False))
