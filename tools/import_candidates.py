"""Run with Python 3 and yt-dlp installed. Does not publish films."""
import json
import subprocess
from pathlib import Path
import re

CHANNEL = "https://www.youtube.com/@Filmovaklasika/videos"
raw = subprocess.check_output(["yt-dlp", "--flat-playlist", "--skip-download", "--dump-single-json", CHANNEL], text=True)
data = json.loads(raw)
rows = []
seen = set()
for item in data.get("entries") or []:
    if not item:
        continue
    vid = item.get("id", "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid) or vid in seen:
        continue
    seen.add(vid)
    rows.append({"videoId": vid, "name": item.get("title"), "duration": item.get("duration"), "url": "https://www.youtube.com/watch?v=" + vid, "reviewed": False, "source": CHANNEL})
out = Path(__file__).resolve().parents[1] / "catalog-candidates.json"
out.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"{len(rows)} candidates saved; review required before publication.")
