"""Collect metadata only; never publish automatically."""
import json, subprocess, re
from pathlib import Path
sources=[
 ("SK/CZ","https://www.youtube.com/channel/UCUGBmlamqWStrufT9HIe9HQ/videos"),
 ("HU","https://www.youtube.com/channel/UC7BjMORV-t4J0BNnwilqqHQ/videos"),
 ("CZ","https://www.youtube.com/channel/UCv0W5cceRN1yunMx4p44OgQ/videos"),
 ("CZ","https://www.youtube.com/channel/UCYaOg_rguYLsHrz2IjlvnGQ/videos"),
 ("CZ","https://www.youtube.com/@Filmovaklasika/videos"),
 ("SK","https://www.youtube.com/user/SlovakFilmInstitute/videos"),
 ("HU","https://www.youtube.com/@NemzetiFilmintezet/videos"),
 ("SK/CZ","https://www.youtube.com/channel/UCoemQ3xsaVdIYtnh2B7K3Eg/videos"),
]
rows=[]; seen=set()
for lang,channel in sources:
    try:
        data=json.loads(subprocess.check_output(["yt-dlp","--flat-playlist","--skip-download","--dump-single-json",channel],text=True,timeout=240))
    except Exception as e:
        print(channel, type(e).__name__); continue
    for item in data.get("entries") or []:
        if not item: continue
        vid=item.get("id",""); name=item.get("title") or ""; duration=item.get("duration") or 0
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}",vid) or vid in seen: continue
        seen.add(vid)
        promo=bool(re.search(r"trailer|teaser|upútavka|upoutávka|ukážka|ukázka|előzetes|interjú|rozhovor|making of",name,re.I))
        category="excluded_promo" if promo else "long_video" if duration>=2400 else "short_or_unknown"
        audioHint="dubbed" if re.search(r"český dabing|cz dabing|česky dabov|slovenský dabing|magyar szinkron|magyar szinkronnal",name,re.I) else "subtitles" if re.search(r"titulky|felirat",name,re.I) else "unknown"
        rows.append(dict(audioHint=audioHint,videoId=vid,name=name,duration=duration,url="https://www.youtube.com/watch?v="+vid,reviewed=False,source=channel,sourceLanguage=lang,category=category))
    print(lang, sum(x["sourceLanguage"]==lang for x in rows))
from collections import Counter
print("Candidate categories:", Counter((x["sourceLanguage"],x["category"]) for x in rows))
if not rows: raise RuntimeError("No candidates retrieved")
Path("catalog-candidates.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
print(len(rows),"candidates; manual rights, language and full-length review required")

existing=json.loads(Path("catalog.json").read_text(encoding="utf-8"))
known={x.get("videoId") for x in existing}
queue=[x for x in rows if x["category"]=="long_video" and x["videoId"] not in known]
Path("review-queue.json").write_text(json.dumps(queue,ensure_ascii=False,indent=2),encoding="utf-8")
print("New review candidates:",len(queue))
for x in queue:
    if x["audioHint"]=="dubbed": print("DUBBED",json.dumps(x,ensure_ascii=False))
    print("REVIEW",x["sourceLanguage"],x["videoId"],x["duration"],x["name"].replace("\\n"," ")[:180])
